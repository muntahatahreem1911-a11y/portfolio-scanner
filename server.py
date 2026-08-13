import os
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Import your existing tools from Agent.py
from Agent import score_portfolio, generate_project_description, recommend_projects, fetch_github_profile

app = Flask(__name__)
CORS(app)  # allows your HTML page to call this server
@app.route("/")
def home():
    return render_template("portfolio-scanner.html")

tools = [score_portfolio, generate_project_description, recommend_projects, fetch_github_profile]

model = genai.GenerativeModel(
    model_name="gemini-flash-latest",
    tools=tools,
    system_instruction="""You are a professional portfolio assistant for developers.
    Use your tools whenever relevant. Always produce actual content, not instructions.
    Be encouraging, specific, and beginner-friendly."""
)

# One chat session per server run (simple version)
chat = model.start_chat(enable_automatic_function_calling=True)

@app.route("/chat", methods=["POST"])
def chat_endpoint():
    data = request.get_json()
    user_input = data.get("message", "")
    if not user_input:
        return jsonify({"error": "No message provided"}), 400
    try:
        response = chat.send_message(user_input)
        return jsonify({"reply": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(port=5000, debug=True)