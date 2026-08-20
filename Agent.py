import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


# ── REAL TOOLS ────────────────────────────────────────────────────────────────

def score_portfolio(
    has_live_demo: bool = False,
    has_github_link: bool = False,
    has_description: bool = False,
    has_tech_stack_listed: bool = False,
    has_screenshots: bool = False,
    has_metrics_or_impact: bool = False,
    has_readme: bool = False,
) -> dict:
    """Scores a portfolio project out of 100 and returns improvement tips."""

    weights = {
        "has_live_demo": 20,
        "has_github_link": 15,
        "has_description": 15,
        "has_tech_stack_listed": 15,
        "has_screenshots": 15,
        "has_metrics_or_impact": 15,
        "has_readme": 5,
    }
    flags = {
        "has_live_demo": has_live_demo,
        "has_github_link": has_github_link,
        "has_description": has_description,
        "has_tech_stack_listed": has_tech_stack_listed,
        "has_screenshots": has_screenshots,
        "has_metrics_or_impact": has_metrics_or_impact,
        "has_readme": has_readme,
    }
    tip_map = {
        "has_live_demo": "Deploy your project free on Vercel, Netlify, or Render.",
        "has_github_link": "Add a public GitHub link so employers can review your code.",
        "has_description": "Write 2-3 sentences: what it does, why you built it, who it's for.",
        "has_tech_stack_listed": "List every technology used (e.g. React, FastAPI, PostgreSQL).",
        "has_screenshots": "Add a screenshot or GIF showing the UI or output.",
        "has_metrics_or_impact": "Add numbers: '50% faster', '200 users', '3 min saved per task'.",
        "has_readme": "Add a README with setup instructions and project overview.",
    }

    score = sum(weights[k] for k, v in flags.items() if v)
    tips = [tip_map[k] for k, v in flags.items() if not v]

    if score >= 90:
        grade = "A"
    elif score >= 75:
        grade = "B"
    elif score >= 60:
        grade = "C"
    elif score >= 40:
        grade = "D"
    else:
        grade = "F"

    return {"score": score, "grade": grade, "tips": tips}


def generate_project_description(
    project_name: str,
    tech_stack: str,
    problem_solved: str,
    your_role: str,
    outcome_or_metric: str,
) -> dict:
    """Generates a resume bullet point and portfolio blurb for a project."""

    metric_part = f", achieving {outcome_or_metric}" if outcome_or_metric else ""
    resume_bullet = (
        f"Built {project_name} using {tech_stack} to {problem_solved.lower().rstrip('.')}; "
        f"{your_role.lower().rstrip('.')}{metric_part}."
    )
    portfolio_blurb = (
        f"{project_name} is a project built with {tech_stack}. "
        f"It was created to {problem_solved.lower().rstrip('.')}. "
        f"My role involved {your_role.lower().rstrip('.')}."
        + (f" Result: {outcome_or_metric}." if outcome_or_metric else "")
    )
    return {
        "resume_bullet": resume_bullet,
        "portfolio_blurb": portfolio_blurb,
    }


def recommend_projects(
    field: str,
    experience_level: str,
    career_goal: str,
) -> dict:
    """Recommends portfolio project ideas based on field, level, and goal."""

    idea_bank = {
        "frontend": [
            ("Personal Portfolio Site", "Shows design sense and UI skills. Every employer visits this."),
            ("Weather Dashboard", "Demonstrates API integration and data visualization."),
            ("E-commerce Product Page", "Common real-world pattern, great for job readiness."),
            ("Markdown Blog", "Shows routing, state, and content management skills."),
            ("Accessibility Audit Tool", "Differentiates you by showing inclusive design awareness."),
        ],
        "backend": [
            ("REST API with Auth", "Core backend pattern every company uses."),
            ("URL Shortener", "Small scope, showcases DB design, caching, and rate limiting."),
            ("Job Board with Search", "Demonstrates CRUD, filtering, pagination, and SQL."),
            ("Webhook Event Logger", "Shows async processing and real-world integrations."),
            ("CLI Automation Tool", "Demonstrates scripting and systems thinking."),
        ],
        "fullstack": [
            ("Task Manager App", "Classic CRUD — shows frontend + backend + auth."),
            ("Real-time Chat App", "Demonstrates WebSockets and state sync."),
            ("SaaS Dashboard", "Multi-page app with auth and data visualization."),
            ("Recipe Sharing Platform", "User-generated content with search and profiles."),
            ("Budget Tracker", "Relatable and feature-rich personal finance app."),
        ],
        "data science": [
            ("EDA Notebook with Storytelling", "Shows data cleaning, visualization, and narrative."),
            ("Predictive Model Dashboard", "End-to-end ML pipeline employers love."),
            ("Web Scraper + Analysis", "Demonstrates data collection and analysis."),
            ("Sports or Finance Analytics", "Domain expertise combined with data skills."),
            ("A/B Test Simulation", "Shows statistical thinking."),
        ],
        "ml": [
            ("Image Classifier Web App", "Classic CV project with a deployed demo."),
            ("Sentiment Analysis Tool", "NLP fundamentals, easy to make interactive."),
            ("Recommendation Engine", "High-value business skill."),
            ("Fine-tuned LLM Chatbot", "Extremely relevant to the current job market."),
            ("Anomaly Detection System", "Shows practical applied ML thinking."),
        ],
        "devops": [
            ("CI/CD Pipeline Demo", "Show a GitHub Actions workflow end-to-end."),
            ("Dockerized Multi-service App", "Container orchestration fundamentals."),
            ("Infrastructure as Code", "Terraform or Pulumi project on AWS or GCP."),
            ("Monitoring Dashboard", "Prometheus + Grafana setup with writeup."),
            ("Self-hosted Kubernetes Cluster", "Advanced differentiator project."),
        ],
    }

    key = field.lower().replace(" ", "").replace("-", "")
    if any(x in key for x in ["ml", "machine", "ai"]):
        key = "ml"
    elif "data" in key:
        key = "data science"
    elif "front" in key:
        key = "frontend"
    elif "back" in key:
        key = "backend"
    elif "devops" in key or "cloud" in key:
        key = "devops"
    else:
        key = "fullstack"

    ideas = idea_bank.get(key, idea_bank["fullstack"])
    count = {"student": 3, "junior": 3, "mid": 4, "senior": 5}.get(experience_level.lower(), 3)

    return {
        "field": field,
        "career_goal": career_goal,
        "recommendations": [
            {"title": t, "rationale": r} for t, r in ideas[:count]
        ],
    }


def fetch_github_profile(username: str) -> dict:
    """Fetches public GitHub profile info for a user."""
    import urllib.request
    import json
    from concurrent.futures import ThreadPoolExecutor

    def _fetch(url):
        req = urllib.request.Request(url, headers={"User-Agent": "portfolio-scanner"})
        with urllib.request.urlopen(req, timeout=5) as res:
            return json.loads(res.read())

    try:
        profile_url = f"https://api.github.com/users/{username}"
        repos_url = f"https://api.github.com/users/{username}/repos?sort=updated&per_page=5"

        # These two calls don't depend on each other, so run them at the same
        # time instead of one after another — cuts worst-case latency from
        # ~10s (5s + 5s sequential) down to ~5s (both in parallel).
        with ThreadPoolExecutor(max_workers=2) as executor:
            profile_future = executor.submit(_fetch, profile_url)
            repos_future = executor.submit(_fetch, repos_url)
            data = profile_future.result()
            repos = repos_future.result()

        top_repos = [
            {
                "name": r["name"],
                "description": r["description"] or "No description",
                "stars": r["stargazers_count"],
                "language": r["language"] or "Unknown",
                "url": r["html_url"],
            }
            for r in repos if not r["fork"]
        ][:5]

        return {
            "username": data.get("login"),
            "name": data.get("name"),
            "bio": data.get("bio"),
            "public_repos": data.get("public_repos"),
            "followers": data.get("followers"),
            "top_repos": top_repos,
        }

    except Exception as e:
        return {"error": str(e)}


# ── REGISTER TOOLS ────────────────────────────────────────────────────────────

tools = [score_portfolio, generate_project_description, recommend_projects, fetch_github_profile]

# ── AGENT ─────────────────────────────────────────────────────────────────────

model = genai.GenerativeModel(
    model_name="gemini-flash-latest",
    tools=tools,
    system_instruction="""
You are a professional portfolio assistant for developers.

You have 4 real tools — USE THEM whenever relevant:

1. score_portfolio → call this when user describes a project to review
2. generate_project_description → call this to write resume bullets or portfolio blurbs
3. recommend_projects → call this to suggest what projects to build
4. fetch_github_profile → call this when user gives their GitHub username

Workflow:
- Greet and ask for name, field, experience level, career goal
- Ask if they have projects to review or a GitHub username
- Use tools to give real results, not just advice
- Always produce actual content: bullets, bios, scores — not instructions

Be encouraging, specific, and beginner-friendly.
""",
)

chat = model.start_chat(enable_automatic_function_calling=True)

# ── RUN ───────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 50)
    print("   Portfolio Scanner Agent")
    print("   Powered by Gemini + Real Tools")
    print("   Type 'quit' to exit")
    print("=" * 50)
    print()

    while True:
        user_input = input("You: ").strip()
        if not user_input:
            continue
        if user_input.lower() in ["quit", "exit", "q"]:
            print("Goodbye! Good luck with your portfolio!")
            break

        response = chat.send_message(user_input)
        print(f"\nAgent: {response.text}\n")
        print("-" * 50)