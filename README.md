# Portfolio Scanner 🧭

**AI Career Assistant** — an AI-powered agent that helps developers build, review, and improve their portfolios.

🔗 **Live demo:** https://portfolio-scanner.onrender.com

---

## What it does

Portfolio Scanner is a Gemini-powered assistant that helps developers, especially students and early-career devs, put together a portfolio that actually gets them hired. It can:

- **Score your portfolio project** out of 100 based on things like live demo, GitHub link, description, tech stack, screenshots, and metrics — and gives concrete tips to improve it
- **Write resume bullet points** using strong action verbs and measurable results
- **Suggest project ideas** tailored to your field (frontend, backend, fullstack, data science, ML, DevOps) and experience level
- **Write About Me / bio sections** for your portfolio or LinkedIn
- **Review GitHub profiles** by pulling real public repo data

Unlike a generic chatbot, the agent uses real function-calling tools to generate actual content — real scores, real bullets, real bios — not just advice.

## Tech stack

- **Backend:** Python, Flask, Flask-CORS
- **AI:** Google Gemini API (`google-generativeai`)
- **Frontend:** HTML, CSS, vanilla JavaScript
- **Deployment:** Render (both backend API and static frontend)

## How it works

- `Agent.py` defines the core tools (`score_portfolio`, `generate_project_description`, `recommend_projects`, `fetch_github_profile`) and can also run as a standalone terminal chatbot.
- `server.py` wraps those same tools in a Flask API with a `/chat` endpoint, so the web frontend can talk to the agent.
- `templates/portfolio-scanner.html` is the chat interface — it sends user messages to the live backend and renders the AI's replies.

## Running it locally

```bash
# 1. Clone the repo
git clone https://github.com/muntahatahreem1911-a11y/portfolio-scanner.git
cd portfolio-scanner

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your own Google API key
# Create a .env file in the project root:
GOOGLE_API_KEY=your_api_key_here

# 4. Run the terminal chatbot
python Agent.py

# OR run the web server
python server.py
```

Get a free Gemini API key from [Google AI Studio](https://aistudio.google.com/).

## Features at a glance

| Feature | Description |
|---|---|
| Portfolio scoring | 0–100 score with a letter grade and specific improvement tips |
| Resume bullets | Action-verb bullets with measurable impact |
| Project ideas | Recommendations by field, experience level, and career goal |
| Bio writing | About Me / LinkedIn-style summaries |
| GitHub review | Pulls and summarizes a user's public repos |

## Notes

- The free-tier backend on Render may take up to ~50 seconds to respond on the first request after a period of inactivity (cold start).
- `.env` is excluded from version control — never commit real API keys.

