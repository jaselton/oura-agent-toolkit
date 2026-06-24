# Quick Start Guide

Get up and running with Oura Agent Toolkit in 5 minutes.

## Prerequisites

- Python 3.10 or higher
- Oura Ring (Gen 2 or Gen 3)
- Active Oura subscription ($5.99/month)
- Oura OAuth application from Oura Cloud

---

## Step 1: Create an Oura OAuth Application

1. Go to [Oura Cloud Applications](https://cloud.ouraring.com/oauth/applications)
2. Sign in with your Oura account
3. Create an API application
4. Copy the client ID and client secret
5. Configure one redirect URI, such as `http://localhost:8787/callback`

Personal access tokens were deprecated by Oura in December 2025. Use OAuth for new integrations.

---

## Step 2: Install the Toolkit

```bash
git clone https://github.com/jaselton/oura-agent-toolkit.git
cd oura-agent-toolkit
pip install -r requirements.txt
```

---

## Step 3: Connect Your Oura Account

```bash
export OURA_CLIENT_ID="your_client_id"
export OURA_CLIENT_SECRET="your_client_secret"

oura-connect configure-client \
  --client-id "$OURA_CLIENT_ID" \
  --client-secret "$OURA_CLIENT_SECRET" \
  --redirect-uri "http://localhost:8787/callback"

oura-connect auth-url --scope daily
```

Open the printed URL, approve access, then copy the `code=` value from the redirected URL:

```bash
oura-connect exchange-code --code "CODE_FROM_REDIRECT_URL"
oura-connect status
```

If your developer app has exactly one redirect URI configured, you can omit `--redirect-uri`.
If code exchange fails with `invalid_request`, first verify that the
authorization request and exchange use the exact same redirect URI. A trailing
slash changes the URI. If every redirect form fails, re-check that the saved
client secret belongs to the same Oura application as the client ID.

### Legacy Bearer Token Support

If you already have a bearer token from an older deployment, you can still pass it directly:

```python
from oura_client import OuraClient
client = OuraClient(api_token="your_bearer_token")
```

For short-term debugging, Oura's browser token flow can also return a temporary
bearer token using `response_type=token`. This does not return a refresh token
and should not be treated as durable agent auth.

---

## Step 4: Test Connection

```bash
python test_connection.py
```

You should see:
```
==================================================
OURA API CONNECTION TEST
==================================================
✅ OAuth connection loaded

Fetching data for 2026-04-13...
✅ Readiness: 83/100
   HRV Balance: 76/100
✅ Sleep: 7.2 hours (87% efficiency)

==================================================
CONNECTION SUCCESSFUL
==================================================
```

---

## Step 5: Try Examples

### Check Today's Training Readiness
```bash
python examples/hrv_readiness.py
```

### Analyze Sleep Quality
```bash
python examples/sleep_analysis.py --days 7
```

### Get Training Recommendation
```bash
python examples/training_recommendations.py
```

---

## Step 6: Build Your Own Agent

```python
from oura_client import OuraClient
from datetime import date, timedelta

# Initialize client
client = OuraClient.from_oauth()

# Get last 7 days of sleep
end = date.today()
start = end - timedelta(days=7)
sleep_data = client.get_sleep(start_date=start, end_date=end)

# Calculate average sleep duration
avg_sleep = sum(s.total_sleep_duration for s in sleep_data if s.total_sleep_duration)
avg_sleep_hours = avg_sleep / len(sleep_data) / 3600

print(f"7-day average sleep: {avg_sleep_hours:.1f} hours")

# Get today's readiness
readiness = client.get_readiness(start_date=end, end_date=end)[0]
print(f"Today's readiness: {readiness.score}/100")

# Make training decision
if readiness.score >= 75:
    print("✅ Ready for high-intensity training")
else:
    print("⚠️ Recovery day recommended")
```

---

## Common Issues

### "No module named 'oura_client'"
Make sure you're in the `oura-agent-toolkit` directory and have installed requirements:
```bash
cd oura-agent-toolkit
pip install -r requirements.txt
```

### "No saved Oura user token"
Run the OAuth setup:
```bash
oura-connect auth-url --scope daily
oura-connect exchange-code --code "CODE_FROM_REDIRECT_URL"
```

### "invalid_request" during code exchange
Use a fresh code and match the redirect URI exactly between `auth-url` and
`exchange-code`. If that still fails, the Oura app secret is likely stale or
mismatched; recreate the secret or create a new Oura app.

### "No data available"
Make sure:
1. Your Oura subscription is active
2. Your ring has synced recently (open Oura app)
3. You're querying dates that have data

---

## Next Steps

- **Read the full API reference** → `docs/API_REFERENCE.md`
- **Explore examples** → `examples/`
- **Build your own agent** → See README for use cases
- **Contribute** → See `CONTRIBUTING.md`

---

## Need Help?

- [Open an issue](https://github.com/jaselton/oura-agent-toolkit/issues)
- Email: john@warfightergenetics.com
- Check [Oura API docs](https://cloud.ouraring.com/docs/)
