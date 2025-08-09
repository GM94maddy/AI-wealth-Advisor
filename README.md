# AI Wealth Advisor — Ultra-Minimal Demo

Fastest way to get a live AI wealth-planning demo for your PM portfolio.

## One-time setup
1) Create an OpenAI API key.
2) If deploying on Streamlit Cloud: add **OPENAI_API_KEY** in *Settings → Secrets*.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy to Streamlit Cloud
- Upload this folder as a GitHub repo.
- In Streamlit Cloud, create a new app from the repo.
- Set secret **OPENAI_API_KEY**.
- Click **Deploy**.
