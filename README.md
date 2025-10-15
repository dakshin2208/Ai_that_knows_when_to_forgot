# Sensitivity Detection Demo - AI Chatbot + Privacy

## Features

- AI chatbot with OpenAI API
- Sensitivity detection (PII, context, triggers, threshold, custom rules)
- Privacy mode: Ephemeral, encrypted, auto-wipe, no logs for sensitive data
- Standard mode: analytics, history, fine-tuning, caching
- Visual Trust Indicator, Explainable AI, Privacy Dashboard
- User settings: auto-detect, always private, always standard, trigger/threshold control
- Modern chat UI

## Quick Start

```bash
pip install -r requirements.txt
python app.py
```

Visit: http://localhost:8000

## To enable OpenAI API:

- Set your OpenAI API key as the environment variable `OPENAI_API_KEY`
  - Or replace `"YOUR_OPENAI_API_KEY"` in `app.py` with your actual key.

## Try Inputs

- **Sensitive:** `Patient John Doe, SSN 123-45-6789, diagnosed with diabetes`
- **Safe:** `What are common symptoms of diabetes?`