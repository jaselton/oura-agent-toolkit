# Quick Start Guide

Get up and running with Oura Agent Toolkit in 5 minutes.

## Prerequisites

- Python 3.8 or higher
- Oura Ring (Gen 2 or Gen 3)
- Active Oura subscription ($5.99/month)
- Personal Access Token from Oura Cloud

---

## Step 1: Get Your Oura API Token

1. Go to [Oura Cloud](https://cloud.ouraring.com/personal-access-tokens)
2. Sign in with your Oura account
3. Click "Create Personal Access Token"
4. Give it a name (e.g., "My Health Agent")
5. Copy the token (you'll only see this once)

---

## Step 2: Install the Toolkit

```bash
git clone https://github.com/jaselton/oura-agent-toolkit.git
cd oura-agent-toolkit
pip install -r requirements.txt
```

---

## Step 3: Set Your API Token

### Option A: Environment Variable (Recommended)
```bash
export OURA_API_TOKEN="your_token_here"
```

To make it permanent, add to your `~/.bashrc` or `~/.zshrc`:
```bash
echo 'export OURA_API_TOKEN="your_token_here"' >> ~/.zshrc
source ~/.zshrc
```

### Option B: Pass Directly in Code
```python
from oura_client import OuraClient
client = OuraClient(api_token="your_token_here")
```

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
✅ API token loaded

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
client = OuraClient()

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

### "API token required"
Set the `OURA_API_TOKEN` environment variable:
```bash
export OURA_API_TOKEN="your_token_here"
```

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
