"""Command line tools for Oura Agent Toolkit."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
from pathlib import Path
from typing import Any

from .oauth import DEFAULT_ENDPOINTS, OuraOAuthConnection


def _print_json(data: Any) -> None:
    print(json.dumps(data, indent=2, sort_keys=True))


def configure_client(args: argparse.Namespace) -> int:
    conn = OuraOAuthConnection(
        config_dir=args.config_dir,
        client_id=args.client_id or os.getenv("OURA_CLIENT_ID"),
        client_secret=args.client_secret or os.getenv("OURA_CLIENT_SECRET"),
        redirect_uri=args.redirect_uri or os.getenv("OURA_REDIRECT_URI"),
    )
    path = conn.save_client()
    print(f"Saved Oura OAuth client config to {path}")
    return 0


def auth_url(args: argparse.Namespace) -> int:
    conn = OuraOAuthConnection(config_dir=args.config_dir, redirect_uri=args.redirect_uri)
    print(conn.authorization_url(scopes=args.scope, state=args.state, redirect_uri=args.redirect_uri))
    return 0


def exchange_code(args: argparse.Namespace) -> int:
    conn = OuraOAuthConnection(config_dir=args.config_dir, redirect_uri=args.redirect_uri)
    conn.exchange_code(args.code, redirect_uri=args.redirect_uri)
    print("Saved Oura OAuth user token.")
    return 0


def status(args: argparse.Namespace) -> int:
    conn = OuraOAuthConnection(config_dir=args.config_dir)
    _print_json(conn.status())
    return 0


def pull(args: argparse.Namespace) -> int:
    conn = OuraOAuthConnection(config_dir=args.config_dir)
    end = args.end or dt.date.today().isoformat()
    start = args.start or (dt.date.fromisoformat(end) - dt.timedelta(days=14)).isoformat()
    endpoints = args.endpoint or list(DEFAULT_ENDPOINTS)
    payload = conn.pull(start, end, endpoints=endpoints)

    if args.output:
        out = Path(args.output).expanduser()
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w") as f:
            json.dump(payload, f, indent=2)
            f.write("\n")
        print(f"Saved Oura API pull to {out}")
    else:
        _print_json(payload)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="oura-connect", description="Oura OAuth connection tool")
    parser.add_argument("--config-dir", help="Private config directory for OAuth client/token JSON")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("configure-client", help="Save OAuth app credentials privately")
    p.add_argument("--client-id")
    p.add_argument("--client-secret")
    p.add_argument("--redirect-uri")
    p.set_defaults(func=configure_client)

    p = sub.add_parser("auth-url", help="Print browser URL for one-time user consent")
    p.add_argument("--redirect-uri")
    p.add_argument("--scope", action="append", help="OAuth scope; repeat for multiple scopes")
    p.add_argument("--state", default="oura-agent-toolkit")
    p.set_defaults(func=auth_url)

    p = sub.add_parser("exchange-code", help="Exchange authorization code for durable tokens")
    p.add_argument("--code", required=True)
    p.add_argument("--redirect-uri")
    p.set_defaults(func=exchange_code)

    p = sub.add_parser("pull", help="Pull Oura API data with saved OAuth tokens")
    p.add_argument("--start")
    p.add_argument("--end")
    p.add_argument("--endpoint", action="append", choices=DEFAULT_ENDPOINTS)
    p.add_argument("--output")
    p.set_defaults(func=pull)

    p = sub.add_parser("status", help="Show connection status without secrets")
    p.set_defaults(func=status)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return int(args.func(args) or 0)


if __name__ == "__main__":
    raise SystemExit(main())
