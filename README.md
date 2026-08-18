# Hybrid Rule-Based + Gemini Chatbot

A chatbot with two layers: fixed intent rules for common queries, and Google Gemini as a fallback for anything outside those rules. Built with Streamlit for the web UI.

## How it works

1. User input is checked against a fixed set of intents (greetings, jokes, "how are you", etc).
2. If no rule matches, the message is sent to Gemini (`gemini-3.5-flash-lite`) for a generated response.
3. Runs as a Streamlit web app with chat history in-session.

## Screenshot

![Chatbot screenshot](screenshot.JPG)

## Tech stack

- Python
- Streamlit
- Google Gemini API (`google-genai`)

## Setup

```bash
pip install -r requirements.txt
```

Set your Gemini API key as an environment variable (never hardcode it in the file):

```bash
# Windows PowerShell
$env:GEMINI_API_KEY='your_key_here'

# Mac/Linux
export GEMINI_API_KEY='your_key_here'
```

Get a free key at [Google AI Studio](https://aistudio.google.com/apikey).

## Run

```bash
streamlit run chatbot_app.py
```

Opens at `localhost:8501`.

## Notes

- If `GEMINI_API_KEY` isn't set, the app still runs on rule-based replies only.
- The free Gemini tier is rate-limited and Google may use free-tier prompts to improve its products, don't send sensitive data through it.
