# Learning Flask App Design

## Goal

Turn the current mini-project into a dependable learning application with account registration, session-based access to an AI assistant, task-aware prompts, chat history, and a maintainable Flask structure.

## Scope

- Preserve the existing Flask and Gemini approach.
- Keep JSON storage for now, but make it safe for an empty/new file.
- Use Werkzeug password hashes and Flask sessions.
- Keep all application code in `App.py` so the project stays approachable for a first Flask app.
- Split shared page markup and CSS into reusable template/static files.
- Add `unittest` coverage for the main user journeys.

## Architecture

`create_app()` builds the Flask application, making test configuration possible. It owns routes, JSON helpers, form validation, authentication helpers, task prompt construction, and the Gemini call. The JSON user file contains a mapping of usernames to objects with `password_hash`, `fullname`, and `email`.

The browser keeps only a username and a short chat history in its signed Flask session. The Gemini client is configured lazily from the application configuration so tests do not call an external service.

## User Flows

1. A visitor can register with validated details; the password is hashed and the new user is logged in.
2. A visitor can log in, log out, and is redirected to login when opening the AI page without a session.
3. A logged-in user selects an AI task, submits a prompt, sees a formatted response, and can clear the current chat history.
4. Gemini/API exceptions render a friendly message and do not remove earlier chat history.

## Error Handling

- An empty, absent, or malformed user file behaves as an empty user store.
- Form failures use Flask flash messages and retain the relevant page.
- Gemini exceptions are caught and rendered as a flash message.

## Verification

- `unittest` covers registration, logout, protected routes, task-aware prompt construction, chat history, clearing history, and Gemini errors.
- The README documents setup, running, tests, project layout, and future learning steps.
