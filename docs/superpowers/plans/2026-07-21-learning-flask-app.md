# Learning Flask App Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a testable Flask mini-project with safer local authentication and a polished Gemini assistant workflow.

**Architecture:** `App.py` exposes an application factory and focused helpers for storage, validation, session protection, prompt construction, and Gemini requests. Jinja base/template inheritance and one CSS file provide the UI; pytest exercises routes through Flask's test client.

**Tech Stack:** Python, Flask, Werkzeug, google-genai, unittest, JSON, HTML/CSS.

## Global Constraints

- Retain JSON as the learning-project datastore; SQLite is documented as the next learning step.
- Never make Gemini network calls from pytest.
- Keep the default Gemini model configurable through `GEMINI_MODEL`.
- Do not use a database ORM or frontend framework.

---

### Task 1: Add tests and application configuration

**Files:**
- Create: `tests/conftest.py`
- Create: `tests/test_app.py`
- Modify: `App.py`

**Interfaces:**
- Produces `create_app(test_config=None) -> Flask` for tests and local running.

- [ ] Write tests that create a temporary JSON store and assert anonymous users are redirected from `/aiAgent`.
- [ ] Run `python -m unittest tests.test_app -v` and verify the tests fail because the application factory/protection does not exist.
- [ ] Add the minimum factory configuration and login-required helper.
- [ ] Run `python -m unittest tests.test_app -v` and verify the tests pass.

### Task 2: Implement reliable registration and authentication

**Files:**
- Modify: `App.py`
- Modify: `templates/login.html`
- Modify: `templates/register.html`
- Test: `tests/test_app.py`

**Interfaces:**
- Produces `load_users() -> dict`, `save_users(users: dict) -> None`, `validate_registration(...) -> str | None`.

- [ ] Write route tests for malformed user data, registration, duplicate users, password mismatch, login, and logout.
- [ ] Run the focused unittest cases and verify they fail for the missing behavior.
- [ ] Add hashed-password JSON storage, validation, flash messages, and routes.
- [ ] Run `python -m unittest tests.test_app -v` and verify the suite passes.

### Task 3: Implement the protected AI workflow

**Files:**
- Modify: `App.py`
- Modify: `templates/aiAgent.html`
- Test: `tests/test_app.py`

**Interfaces:**
- Produces `build_task_prompt(task: str, prompt: str) -> str` and `ask_gemini(prompt: str) -> str`.

- [ ] Write tests for a task-specific prompt, chat history, clearing history, and a Gemini exception.
- [ ] Run focused unittest cases and verify they fail before the helpers/routes are added.
- [ ] Add the helpers and session-backed AI routes, injecting a fake callable in tests.
- [ ] Run `python -m unittest tests.test_app -v` and verify the suite passes.

### Task 4: Polish the frontend and documentation

**Files:**
- Create: `templates/base.html`
- Create: `static/style.css`
- Modify: all templates
- Create: `README.md`
- Create: `requirements.txt`
- Create: `.gitignore`
- Modify: `users.json`

**Interfaces:**
- Templates use `base.html`, `url_for`, flashed messages, and the `history` context variable.

- [ ] Move shared markup/CSS into base/static files and retain responsive forms.
- [ ] Add setup and test instructions plus project layout to README.
- [ ] Initialise `users.json` as `{}` and ignore Python/local environment files.
- [ ] Run `python -m unittest tests.test_app -v` and a manual Flask startup smoke test.
