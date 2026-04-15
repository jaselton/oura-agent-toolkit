# Contributing to Oura Agent Toolkit

Thanks for considering contributing! This project aims to make it easy to build AI health agents that use real biometric data.

## Ways to Contribute

### 1. Example Agents
Add new example scripts to `examples/`:
- Habit tracking (sleep regularity, training consistency)
- Performance prediction (when will I PR?)
- Recovery optimization (when to deload?)
- Sleep coach (bedtime recommendations, environment optimization)

### 2. Integration Adapters
Add adapters for other AI agent frameworks:
- LangChain tool adapter
- LlamaIndex tool adapter
- AutoGen tool adapter
- CrewAI tool adapter

### 3. Wearable Integrations
Add support for other wearables:
- Garmin API
- Whoop API
- Apple Health export parser
- Fitbit API

### 4. Analysis Algorithms
Improve trend analysis and recommendations:
- HRV trend analysis (7-day rolling average)
- Training load modeling (acute:chronic workload ratio)
- Sleep debt calculation
- Circadian rhythm analysis

### 5. Documentation
- Tutorial videos
- Blog posts showing use cases
- API reference improvements
- Translation to other languages

## Development Setup

1. **Fork the repo**
   ```bash
   git clone https://github.com/yourusername/oura-agent-toolkit.git
   cd oura-agent-toolkit
   ```

2. **Set up virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set your Oura API token**
   ```bash
   export OURA_API_TOKEN="your_token_here"
   ```

4. **Test connection**
   ```bash
   python test_connection.py
   ```

## Contribution Guidelines

### Code Style
- Follow PEP 8
- Use type hints
- Add docstrings for public functions
- Keep functions focused and small

### Example Format
All example scripts should:
- Include a docstring explaining what it does
- Have a `main()` function for CLI use
- Return structured data (dict) for programmatic use
- Handle missing data gracefully
- Include error handling

### Pull Request Process
1. Create a branch: `git checkout -b feature/your-feature-name`
2. Make your changes
3. Test your changes
4. Commit with clear message: `git commit -m "Add: sleep debt calculator"`
5. Push: `git push origin feature/your-feature-name`
6. Open PR with description of changes

### Testing
Before submitting PR:
- Test with your own Oura data
- Verify example scripts run without errors
- Check that imports work correctly
- Update README if adding new features

## Ideas for Contributors

### High Priority
- [ ] LangChain tool adapter
- [ ] Garmin Connect integration
- [ ] Training load calculator (acute:chronic ratio)
- [ ] Sleep debt tracking
- [ ] Automated test suite

### Medium Priority
- [ ] Whoop integration
- [ ] Apple Health export parser
- [ ] HRV trend analysis
- [ ] Circadian rhythm analysis
- [ ] Web dashboard (Flask/Streamlit)

### Nice to Have
- [ ] Fitbit integration
- [ ] Eight Sleep integration
- [ ] Strava integration for training load
- [ ] GPT-powered insights
- [ ] Mobile app (React Native)

## Questions?

Open an issue or reach out:
- Email: john@warfightergenetics.com
- GitHub: [@jaselton](https://github.com/jaselton)

---

**Thanks for contributing!**
