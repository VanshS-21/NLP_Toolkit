# Flask Study Lab

A beginner-friendly Flask mini-project that combines local user accounts with a Gemini-powered text assistant. It is designed as a learning project rather than a production service.

## What it teaches

- Flask routes, templates, static files, forms, redirects, flash messages, and sessions.
- Password hashing with Werkzeug.
- JSON file storage and defensive file handling.
- Calling an external AI service and showing friendly errors.
- Basic automated testing with Python's built-in `unittest`.

## Features

- Registration, login, logout, and session-protected assistant page.
- Password hashes instead of plain-text passwords.
- Validation for required registration fields, usernames, email addresses, duplicate users, and password length/matching.
- Six task-aware AI modes: general, NER, sentiment, summarization, translation, and classification.
- Session-backed history of the ten newest requests, plus a clear-history button.
- Responsive shared templates and a dedicated stylesheet.

## Run it locally

1. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

3. Set the Gemini environment variable for your current PowerShell window:

   ```powershell
   $env:GOOGLE_API_KEY = "your-key-here"
   ```

4. Optionally set a long random session secret:

   ```powershell
   $env:FLASK_SECRET_KEY = "replace-this-with-a-long-random-value"
   ```

5. Start the app:

   ```powershell
   .\.venv\Scripts\python.exe App.py
   ```

Open `http://127.0.0.1:5000` in a browser. Set `$env:FLASK_DEBUG = "1"` only while learning/debugging.

## Run tests

```powershell
.\.venv\Scripts\python.exe -m unittest tests.test_app -v
```

The test suite never calls Gemini; it injects a local fake response instead.

## Project layout

```text
App.py                 Flask application, routes, storage, validation, AI helpers
templates/base.html    Shared layout, navigation, and flash messages
templates/*.html       Login, registration, and assistant pages
static/style.css       Responsive application styling
users.json             Local learning-project user store
tests/test_app.py      Route and behavior tests
```

## Good next learning steps

1. Replace `users.json` with SQLite and SQLAlchemy.
2. Add CSRF protection with Flask-WTF.
3. Add rate limiting for login and AI requests.
4. Use Flask Blueprints to split authentication and assistant routes.
5. Deploy with a production WSGI server and HTTPS.
