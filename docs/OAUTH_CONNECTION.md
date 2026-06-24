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
