import json
import os
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
from google import genai
from werkzeug.security import check_password_hash, generate_password_hash


DEFAULT_MODEL = "gemini-3.5-flash"
TASK_INSTRUCTIONS = {
    "general": "Answer helpfully and clearly.",
    "ner": "Extract named entities and group them by type.",
    "sentiment": "Analyse the sentiment and briefly explain the reasoning.",
    "summarization": "Summarise the text concisely, retaining the key points.",
    "translation": "Translate the text and state the target language if it is specified.",
    "classification": "Classify the text and explain the selected category.",
}


def build_task_prompt(task, prompt):
    if task == "free_form":
        return prompt.strip()
    instruction = TASK_INSTRUCTIONS.get(task, TASK_INSTRUCTIONS["general"])
    return f"Task instruction: {instruction}\n\nUser prompt: {prompt.strip()}"


def ask_gemini(app, task_prompt):
    test_asker = app.config.get("GEMINI_ASKER")
    if callable(test_asker):
        return test_asker(task_prompt)

    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Gemini is not configured on this computer.")
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=app.config["GEMINI_MODEL"],
        contents=task_prompt,
    )
    return response.text or "Gemini returned an empty response."


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY", "change-this-for-a-real-app"),
        USERS_FILE=os.path.join(app.root_path, "users.json"),
        GEMINI_MODEL=DEFAULT_MODEL,
        GEMINI_ASKER=None,
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
    )
    if test_config:
        app.config.update(test_config)

    def load_users():
        users_file = app.config["USERS_FILE"]
        if not os.path.exists(users_file):
            return {}
        try:
            with open(users_file, "r", encoding="utf-8") as file:
                return json.load(file) or {}
        except (json.JSONDecodeError, OSError):
            return {}

    def save_users(users):
        with open(app.config["USERS_FILE"], "w", encoding="utf-8") as file:
            json.dump(users, file, indent=2)

    def validate_registration(fullname, email, username, password, confirm_password, users):
        if not all([fullname, email, username, password, confirm_password]):
            return "Please complete every field."
        if len(username) < 3:
            return "Username must be at least 3 characters long."
        if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            return "Enter a valid email address."
        if len(password) < 8:
            return "Password must be at least 8 characters long."
        if password != confirm_password:
            return "Passwords do not match."
        if username in users:
            return "That username is already in use."
        if any(user.get("email") == email for user in users.values() if isinstance(user, dict)):
            return "That email address is already registered."
        return None

    def login_required(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            if "username" not in session:
                flash("Please log in to use the AI assistant.", "error")
                return redirect(url_for("login"))
            return view(*args, **kwargs)

        return wrapped_view

    @app.route("/")
    def index():
        return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form["username"]
            password = request.form["password"]
            users = load_users()
            user = users.get(username)
            if user and check_password_hash(user["password_hash"], password):
                session["username"] = username
                return redirect(url_for("ai_agent"))
            flash("Invalid username or password.", "error")
        return render_template("login.html")

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            fullname = request.form.get("fullname", "").strip()
            email = request.form.get("email", "").strip().lower()
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            confirm_password = request.form.get("confirm_password", "")
            users = load_users()
            error = validate_registration(
                fullname, email, username, password, confirm_password, users
            )
            if error:
                flash(error, "error")
                return render_template("register.html")

            users[username] = {
                "password_hash": generate_password_hash(password),
                "fullname": fullname,
                "email": email,
            }
            save_users(users)
            session["username"] = username
            flash("Account created. Welcome!", "success")
            return redirect(url_for("ai_agent"))
        return render_template("register.html")

    @app.route("/logout")
    def logout():
        session.clear()
        flash("You have been logged out.", "success")
        return redirect(url_for("login"))

    @app.route("/clear-history", methods=["POST"])
    @login_required
    def clear_history():
        session["chat_history"] = []
        flash("Your chat history has been cleared.", "success")
        return redirect(url_for("ai_agent"))

    @app.route("/aiAgent", methods=["GET", "POST"])
    @login_required
    def ai_agent():
        history = session.get("chat_history", [])
        result = None
        if request.method == "POST":
            prompt = request.form.get("prompt", "").strip()
            task = request.form.get("task", "general")
            if not prompt:
                flash("Enter a prompt before running a task.", "error")
            else:
                try:
                    result = ask_gemini(app, build_task_prompt(task, prompt))
                except Exception:
                    flash("The AI request could not be completed. Please try again.", "error")
                else:
                    history.append({"task": task, "prompt": prompt, "result": result})
                    session["chat_history"] = history[-10:]
                    session.modified = True
        return render_template(
            "aiAgent.html",
            result=result,
            history=history,
            username=session["username"],
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
