# Oura Agent Toolkit

**Build AI health agents that use Oura Ring data**

A Python library and OpenClaw tool for integrating Oura Ring v2 API into AI agents. Designed for personal health coaching, training optimization, and recovery management.

[![MIT License](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)

---

## Features

- **Clean Oura API wrapper** — Simple Python client for Oura Ring v2 API
- **OAuth connection tool** — Durable access/refresh-token flow for Oura's current API auth
- **OpenClaw tool integration** — Drop-in tool for OpenClaw agents
- **Example health agents** — Sleep coach, HRV readiness, training recommendations
- **Full documentation** — Setup guide, API reference, examples

---

## Quick Start

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Create an Oura OAuth Application

1. Go to [Oura Cloud Applications](https://cloud.ouraring.com/oauth/applications)
2. Create an API application
3. Copy the client ID and client secret
4. Configure exactly one redirect URI, or pass the redirect URI explicitly in the commands below

Personal access tokens were deprecated by Oura in December 2025. Use OAuth for new integrations.

### 3. Connect Your Oura Account

```bash
oura-connect configure-client \
  --client-id "$OURA_CLIENT_ID" \
  --client-secret "$OURA_CLIENT_SECRET" \
  --redirect-uri "http://localhost:8787/callback"

oura-connect auth-url --scope daily
```

Open the printed URL, approve access, then exchange the returned `code=` value:

```bash
oura-connect exchange-code --code "CODE_FROM_REDIRECT_URL"
oura-connect status
```

### 4. Run Example

```python
from oura_client import OuraClient

client = OuraClient.from_oauth()
sleep = client.get_sleep(start_date="2026-04-01", end_date="2026-04-14")
print(f"Average sleep: {sum(s.total_sleep_duration for s in sleep) / len(sleep) / 3600:.1f} hours")
```

---

## Use Cases

### Personal Health Agent
```python
from examples.hrv_readiness import should_train_hard

readiness = should_train_hard()
if readiness['ready']:
    print(f"✅ Ready for intensity. HRV: {readiness['hrv']}ms")
else:
    print(f"⚠️ Recovery day. HRV: {readiness['hrv']}ms (threshold: 55ms)")
```

### Sleep Coach
```python
from examples.sleep_analysis import analyze_sleep_quality

analysis = analyze_sleep_quality(days=7)
print(f"Sleep efficiency: {analysis['avg_efficiency']}%")
print(f"Recommendation: {analysis['recommendation']}")
```

### Training Readiness
```python
from examples.training_recommendations import get_training_recommendation

rec = get_training_recommendation()
print(f"Today's recommendation: {rec['recommendation']}")
print(f"Reason: {rec['reason']}")
```

---

## OpenClaw Integration

### Add to OpenClaw Agent

```bash
# Copy tool definition to OpenClaw tools directory
cp openclaw_tool/tool_definition.json ~/.openclaw/tools/oura.json
```

### Use in Agent Prompt

```
You are a personal health coach. You have access to the user's Oura Ring data via the `oura` tool.

Check their HRV, sleep quality, and readiness score daily. Give training recommendations based on recovery status.
```

### Example Agent Session

```
User: Should I do a hard workout today?

Agent: Let me check your Oura data.

[calls oura tool with action="readiness", days=1]

Your readiness score is 68 with HRV at 42ms. That's below your threshold of 55ms. 

Recommendation: Zone 2 cardio only today. Your body is still recovering from yesterday's session.
```

---

## API Reference

### OuraClient

```python
from oura_client import OuraClient

client = OuraClient.from_oauth()  # Uses saved OAuth connection

# Get sleep data
sleep = client.get_sleep(start_date="2026-04-01", end_date="2026-04-14")

# Get readiness data
readiness = client.get_readiness(start_date="2026-04-01", end_date="2026-04-14")

# Get activity data
activity = client.get_activity(start_date="2026-04-01", end_date="2026-04-14")

# Get daily stress data
stress = client.get_stress(start_date="2026-04-01", end_date="2026-04-14")
```

### Data Models

```python
# Sleep
sleep.total_sleep_duration  # seconds
sleep.efficiency            # percentage (0-100)
sleep.average_hrv           # milliseconds
sleep.average_heart_rate    # bpm
sleep.deep_sleep_duration   # seconds
sleep.rem_sleep_duration    # seconds

# Readiness
readiness.score                    # 0-100
readiness.contributors.hrv_balance # 0-100
readiness.contributors.resting_heart_rate  # 0-100
readiness.contributors.previous_night      # 0-100

# Activity
activity.steps              # count
activity.total_calories     # kcal
activity.active_calories    # kcal
activity.met_min_high       # minutes
```

---

## Examples

### Check Training Readiness

```python
from oura_client import OuraClient
from datetime import date, timedelta

client = OuraClient.from_oauth()
today = date.today()
readiness = client.get_readiness(start_date=today, end_date=today)[0]

hrv = readiness.contributors.hrv_balance
score = readiness.score

if hrv > 70 and score > 80:
    print("✅ Ready for high intensity")
elif hrv > 50 and score > 65:
    print("⚠️ Moderate intensity OK")
else:
    print("🛑 Recovery day — Zone 2 only")
```

### Sleep Quality Analysis

```python
from oura_client import OuraClient
from datetime import date, timedelta

client = OuraClient.from_oauth()
end = date.today()
start = end - timedelta(days=7)

sleep_data = client.get_sleep(start_date=start, end_date=end)

avg_duration = sum(s.total_sleep_duration for s in sleep_data) / len(sleep_data) / 3600
avg_efficiency = sum(s.efficiency for s in sleep_data) / len(sleep_data)

print(f"7-day average sleep: {avg_duration:.1f} hours")
print(f"7-day average efficiency: {avg_efficiency:.0f}%")

if avg_efficiency < 85:
    print("⚠️ Sleep quality is low. Consider earlier bedtime or sleep environment optimization.")
```

### COMT Val/Val Override (Genetic Fatigue Masking)

```python
from oura_client import OuraClient
from datetime import date

client = OuraClient.from_oauth()
today = date.today()

readiness = client.get_readiness(start_date=today, end_date=today)[0]
hrv = readiness.contributors.hrv_balance

# COMT Val/Val genotype masks fatigue — trust HRV, not perceived energy
HRV_THRESHOLD = 55  # User-specific threshold

if readiness.score > 80 and hrv < HRV_THRESHOLD:
    print("🚨 COMT OVERRIDE: Readiness is high but HRV is low.")
    print(f"Your genotype masks fatigue. Trust HRV ({hrv}ms), not perceived energy.")
    print("Recommendation: Recovery day.")
```

---

## Why This Exists

Most health agents don't use real biometric data — they give generic advice.

This toolkit lets you build agents that:
- Know when you're actually recovered (HRV, not guessing)
- Give genetic-informed recommendations (COMT, IL-6, BMAL1)
- Track trends over time (sleep regularity, training load)
- Escalate to clinical providers when appropriate

**Use case:** Personal health coaching, athletic training optimization, chronic illness management, sleep disorder tracking.

---

## Contributing

Pull requests welcome. For major changes, open an issue first.

**Ideas for contributions:**
- Garmin integration
- Whoop integration
- Trend analysis algorithms
- LangChain tool adapter
- Additional example agents

---

## License

[MIT](LICENSE)

---

## Security

**Never commit your Oura API token.** Use environment variables or secret management.

**Data privacy:** This tool runs locally. No data is sent to third parties (only to Oura's official API).

---

## Built By

[John Aselton](https://github.com/jaselton) — Founder, [Warfighter Genetics](https://warfightergenetics.com)

**Background:** Ironman All World Athlete, FINA Masters Swimming World Qualifier, former Naval Officer. Built this toolkit to optimize recovery and training using genetic + biometric data.

---

## Related Projects

- [Warfighter Genetics](https://warfightergenetics.com) — Precision genomics for military performance
- [OpenClaw](https://openclaw.ai) — AI agent framework
- [Oura Ring](https://ouraring.com) — Sleep & recovery tracker

---

**Questions? Open an issue or reach out: john@warfightergenetics.com**
