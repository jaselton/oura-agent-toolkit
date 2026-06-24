"""OAuth connection management for Oura API v2.

Personal access tokens were deprecated by Oura in December 2025. This module
implements the server-side OAuth flow, including durable refresh-token storage,
without hard-coding secrets into the repository.
"""

from __future__ import annotations

import datetime as dt
import json
import os
import stat
import urllib.parse
from pathlib import Path
from typing import Any, Dict, Iterable, Optional

import requests


AUTH_URL = "https://cloud.ouraring.com/oauth/authorize"
TOKEN_URL = "https://api.ouraring.com/oauth/token"
API_BASE = "https://api.ouraring.com/v2/usercollection"

DEFAULT_SCOPES = ("daily",)
DEFAULT_ENDPOINTS = ("daily_readiness", "daily_sleep", "sleep", "daily_activity", "daily_stress")


def default_config_dir(app_name: str = "oura-agent-toolkit") -> Path:
    """Return a user-private config directory for saved OAuth state."""
    override = os.getenv("OURA_CONFIG_DIR")
    if override:
        return Path(override).expanduser()

    xdg = os.getenv("XDG_CONFIG_HOME")
    if xdg:
        return Path(xdg).expanduser() / app_name

    return Path.home() / ".config" / app_name


def _chmod_private(path: Path) -> None:
    try:
        os.chmod(path, stat.S_IRUSR | stat.S_IWUSR)
    except OSError:
        pass


def _ensure_private_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(path, stat.S_IRWXU)
    except OSError:
        pass


def _read_json(path: Path) -> Dict[str, Any]:
    if not path.exists():
        return {}
    with path.open() as f:
        return json.load(f)


def _write_json(path: Path, data: Dict[str, Any]) -> None:
    _ensure_private_dir(path.parent)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("w") as f:
        json.dump(data, f, indent=2, sort_keys=True)
        f.write("\n")
    _chmod_private(tmp)
    tmp.replace(path)
    _chmod_private(path)


def _join_scopes(scopes: Iterable[str] | str | None) -> str:
    if scopes is None:
        scopes = DEFAULT_SCOPES
    if isinstance(scopes, str):
        return scopes
    return " ".join(scopes)


class OuraOAuthConnection:
    """Manage Oura OAuth client credentials and user tokens.

    Args:
        config_dir: Directory for private OAuth files. Defaults to
            ``$OURA_CONFIG_DIR`` or ``~/.config/oura-agent-toolkit``.
        client_id: Optional OAuth app client ID. Falls back to saved config or
            ``OURA_CLIENT_ID``.
        client_secret: Optional OAuth app client secret. Falls back to saved
            config or ``OURA_CLIENT_SECRET``.
        redirect_uri: Optional callback URI. If omitted during authorization,
            Oura will use the app's default redirect only when exactly one is
            configured in the developer app.
    """

    def __init__(
        self,
        config_dir: Optional[str | Path] = None,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        redirect_uri: Optional[str] = None,
    ) -> None:
        self.config_dir = Path(config_dir).expanduser() if config_dir else default_config_dir()
        self.client_path = self.config_dir / "client.json"
        self.token_path = self.config_dir / "token.json"

        saved = _read_json(self.client_path)
        self.client_id = client_id or os.getenv("OURA_CLIENT_ID") or saved.get("client_id")
        self.client_secret = client_secret or os.getenv("OURA_CLIENT_SECRET") or saved.get("client_secret")
        self.redirect_uri = redirect_uri or os.getenv("OURA_REDIRECT_URI") or saved.get("redirect_uri")

    def save_client(
        self,
        client_id: Optional[str] = None,
        client_secret: Optional[str] = None,
        redirect_uri: Optional[str] = None,
    ) -> Path:
        """Persist OAuth app credentials to a private config file."""
        self.client_id = client_id or self.client_id
        self.client_secret = client_secret or self.client_secret
        self.redirect_uri = redirect_uri or self.redirect_uri
        if not self.client_id or not self.client_secret:
            raise ValueError("client_id and client_secret are required")

        data = {"client_id": self.client_id, "client_secret": self.client_secret}
        if self.redirect_uri:
            data["redirect_uri"] = self.redirect_uri
        _write_json(self.client_path, data)
        return self.client_path

    def authorization_url(
        self,
        scopes: Iterable[str] | str | None = None,
        state: str = "oura-agent-toolkit",
        redirect_uri: Optional[str] = None,
    ) -> str:
        """Build the browser URL for one-time user consent."""
        if not self.client_id:
            raise ValueError("client_id is required")

        callback = redirect_uri or self.redirect_uri
        params = {
            "response_type": "code",
            "client_id": self.client_id,
            "scope": _join_scopes(scopes),
            "state": state,
        }
        if callback:
            params["redirect_uri"] = callback
        return AUTH_URL + "?" + urllib.parse.urlencode(params)

    def exchange_code(self, code: str, redirect_uri: Optional[str] = None) -> Dict[str, Any]:
        """Exchange an authorization code for saved access/refresh tokens."""
        payload = {"grant_type": "authorization_code", "code": code}
        callback = redirect_uri or self.redirect_uri
        if callback:
            payload["redirect_uri"] = callback
        return self._post_token(payload)

    def access_token(self) -> str:
        """Return a valid access token, refreshing it when needed."""
        token = _read_json(self.token_path)
        if not token.get("access_token"):
            raise ValueError("No saved Oura user token. Run OAuth authorization first.")
        if self._token_expired(token):
            refresh_token = token.get("refresh_token")
            if not refresh_token:
                raise ValueError("Saved Oura access token expired and no refresh_token exists.")
            token = self._post_token({"grant_type": "refresh_token", "refresh_token": refresh_token})
        return str(token["access_token"])

    def request(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Call an Oura usercollection endpoint with a refreshed bearer token."""
        resp = requests.get(
            f"{API_BASE}/{endpoint}",
            headers={"Authorization": f"Bearer {self.access_token()}"},
            params=params or {},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()

    def pull(
        self,
        start_date: str | dt.date,
        end_date: str | dt.date,
        endpoints: Iterable[str] = DEFAULT_ENDPOINTS,
    ) -> Dict[str, Any]:
        """Pull multiple Oura endpoints into one serializable payload."""
        if isinstance(start_date, dt.date):
            start_date = start_date.isoformat()
        if isinstance(end_date, dt.date):
            end_date = end_date.isoformat()

        params = {"start_date": start_date, "end_date": end_date}
        return {
            "source": "oura_api_oauth",
            "pulled_at": dt.datetime.now(dt.timezone.utc).isoformat(),
            "start": start_date,
            "end": end_date,
            "data": {endpoint: self.request(endpoint, params=params) for endpoint in endpoints},
        }

    def status(self) -> Dict[str, Any]:
        """Return saved connection status without exposing secrets."""
        token = _read_json(self.token_path)
        return {
            "config_dir": str(self.config_dir),
            "client_config_saved": bool(self.client_id and self.client_secret and self.client_path.exists()),
            "redirect_uri_saved": bool(self.redirect_uri),
            "user_token_saved": bool(token.get("access_token")),
            "refresh_token_saved": bool(token.get("refresh_token")),
            "token_expired_or_missing": self._token_expired(token),
        }

    def _post_token(self, payload: Dict[str, str]) -> Dict[str, Any]:
        if not self.client_id or not self.client_secret:
            raise ValueError("client_id and client_secret are required")
        resp = requests.post(
            TOKEN_URL,
            data={
                **payload,
                "client_id": self.client_id,
                "client_secret": self.client_secret,
            },
            timeout=30,
        )
        resp.raise_for_status()
        token = resp.json()
        expires_in = int(token.get("expires_in") or 0)
        if expires_in:
            token["expires_at"] = dt.datetime.now(dt.timezone.utc).timestamp() + expires_in
        _write_json(self.token_path, token)
        return token

    @staticmethod
    def _token_expired(token: Dict[str, Any], skew_seconds: int = 120) -> bool:
        expires_at = token.get("expires_at")
        if not expires_at:
            return True
        return dt.datetime.now(dt.timezone.utc).timestamp() >= float(expires_at) - skew_seconds
