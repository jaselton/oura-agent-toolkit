# Oura OAuth Connection

Oura API v2 requires OAuth2 consent for user data access. Personal access tokens
were deprecated in December 2025.

## Configure Client Credentials

Create an Oura API application at <https://cloud.ouraring.com/oauth/applications>,
then save the client credentials locally:

```bash
export OURA_CLIENT_ID="your_client_id"
export OURA_CLIENT_SECRET="your_client_secret"

oura-connect configure-client \
  --client-id "$OURA_CLIENT_ID" \
  --client-secret "$OURA_CLIENT_SECRET" \
  --redirect-uri "http://localhost:8787/callback"
```

Client credentials are saved under `~/.config/oura-agent-toolkit/client.json`
with private file permissions. Set `OURA_CONFIG_DIR` to use another directory.

## Authorize a User

Print the browser authorization URL:

```bash
oura-connect auth-url --scope daily
```

Open the URL, approve access, then copy the `code=` value from the redirected
URL.

Exchange that code for durable access and refresh tokens:

```bash
oura-connect exchange-code --code "CODE_FROM_REDIRECT_URL"
```

Tokens are saved under `~/.config/oura-agent-toolkit/token.json` with private
file permissions.

## Pull Data

```bash
oura-connect pull --start 2026-06-10 --end 2026-06-24 --output data/oura_june.json
```

By default the tool pulls:

- `daily_readiness`
- `daily_sleep`
- `sleep`
- `daily_activity`
- `daily_stress`

Use repeated `--endpoint` flags to pull a subset.

## Use in Python

```python
from oura_client import OuraClient

client = OuraClient.from_oauth()
readiness = client.get_readiness("2026-06-10", "2026-06-24")
```

## Redirect URI Notes

Oura requires `redirect_uri` to match the developer application whitelist
exactly. If the app has exactly one redirect URI configured, Oura also supports
omitting `redirect_uri` in the authorization request.

For local/manual use, `http://localhost:8787/callback` works as a callback
target even when no local server is running: the browser may show a connection
error, but the address bar still contains the `code=` value after approval.

## Troubleshooting Code Exchange

If `exchange-code` returns `invalid_request`, check these in order:

1. Use a fresh `code=` value. Authorization codes are short-lived and one-time
   use.
2. Pass the same `redirect_uri` to `exchange-code` that was used in
   `auth-url`. A trailing slash matters: `https://example.com` and
   `https://example.com/` are different redirect URIs.
3. If `auth-url` omitted `redirect_uri`, omit it from `exchange-code` too.
4. Verify the saved `client_secret` belongs to the same Oura application as the
   saved `client_id`. A valid `client_id` can still produce authorization codes
   while a mismatched or stale `client_secret` prevents token exchange.
5. If both body parameters and HTTP Basic auth fail against
   `https://api.ouraring.com/oauth/token`, recreate the Oura application secret
   or create a new Oura application.

The redirected URL may include an issuer parameter such as
`iss=https%3A%2F%2Fmoi.ouraring.com%2Foauth%2Fv2%2Fext%2Foauth-anonymous`.
That does not change the documented server-side token endpoint for API access:
use `https://api.ouraring.com/oauth/token`.

## Temporary Browser Token Fallback

For manual recovery or debugging, Oura's client-side flow can provide a
temporary bearer token without using the client secret:

```text
https://cloud.ouraring.com/oauth/authorize?response_type=token&client_id=CLIENT_ID&scope=daily&state=debug&redirect_uri=REDIRECT_URI
```

After approval, the browser redirects to a URL fragment containing
`#access_token=...`. That bearer token can be passed directly to
`OuraClient(api_token="...")` or used as an `Authorization: Bearer ...` header.

This fallback is not durable:

- It does not return a refresh token.
- It expires, currently after about 30 days.
- It should be stored only in a private secret store and removed from chat logs,
  shell history, and screenshots.

Use the server-side `code` flow with a working client secret for long-lived
agent integrations.
