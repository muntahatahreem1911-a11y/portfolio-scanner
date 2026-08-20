import os
import uuid
import threading
from flask import Flask, request, jsonify, render_template, make_response
from flask_cors import CORS
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

# Import your existing tools from Agent.py
from Agent import score_portfolio, generate_project_description, recommend_projects, fetch_github_profile

app = Flask(__name__)

FRONTEND_ORIGIN = os.getenv("FRONTEND_ORIGIN", "*")
CORS(app, resources={r"/*": {"origins": FRONTEND_ORIGIN}}, supports_credentials=True)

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

# ---- per-visitor chat sessions ----
# Previously there was ONE global `chat` object shared by every visitor, so
# everyone's messages piled into the same conversation history — which both
# leaked context between users AND made every request slower over time,
# since each call resent the entire growing shared history to Gemini.
# Now each visitor gets their own chat, keyed by a cookie, so histories stay
# short (fast) and separate (private).
SESSION_COOKIE_NAME = "session_id"
_chats: dict[str, "genai.ChatSession"] = {}
_chats_lock = threading.Lock()

def get_chat_for(session_id: str):
    with _chats_lock:
        if session_id not in _chats:
            _chats[session_id] = model.start_chat(enable_automatic_function_calling=True)
        return _chats[session_id]

@app.route("/chat", methods=["POST"])
def chat_endpoint():
    data = request.get_json()
    user_input = data.get("message", "")
    if not user_input:
        return jsonify({"error": "No message provided"}), 400

    session_id = request.cookies.get(SESSION_COOKIE_NAME) or str(uuid.uuid4())
    chat = get_chat_for(session_id)

    try:
        response = chat.send_message(user_input)
        resp = make_response(jsonify({"reply": response.text}))
        resp.set_cookie(
            SESSION_COOKIE_NAME,
            session_id,
            httponly=True,
            samesite="None",
            secure=os.getenv("FLASK_ENV") == "production",
            max_age=60 * 60 * 24,
        )
        return resp
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    debug_mode = os.getenv("FLASK_ENV") != "production"
    app.run(port=port, debug=debug_mode)