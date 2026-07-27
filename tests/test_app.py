import json
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import check_password_hash

import App


class AppTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.users_file = Path(self.temp_dir.name) / "users.json"
        self.app = App.create_app(
            {
                "TESTING": True,
                "SECRET_KEY": "test-secret",
                "USERS_FILE": str(self.users_file),
                "GEMINI_ASKER": lambda prompt: "unused",
            }
        )
        self.client = self.app.test_client()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_anonymous_visitors_are_redirected_from_ai_agent(self):
        create_app = getattr(App, "create_app", None)
        self.assertTrue(
            callable(create_app),
            "App.py should expose create_app for configuration and tests",
        )

        response = self.client.get("/aiAgent")

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers["Location"].endswith("/login"))

    def test_registration_hashes_password_and_logs_in_user(self):
        response = self.client.post(
            "/register",
            data={
                "fullname": "Ada Lovelace",
                "email": "ada@example.com",
                "username": "ada",
                "password": "secret123",
                "confirm_password": "secret123",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers["Location"].endswith("/aiAgent"))
        users = json.loads(self.users_file.read_text(encoding="utf-8"))
        self.assertIn("ada", users)
        self.assertTrue(check_password_hash(users["ada"]["password_hash"], "secret123"))
        with self.client.session_transaction() as flask_session:
            self.assertEqual(flask_session["username"], "ada")

    def test_logout_clears_the_login_session(self):
        with self.client.session_transaction() as flask_session:
            flask_session["username"] = "ada"

        response = self.client.get("/logout")

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers["Location"].endswith("/login"))
        with self.client.session_transaction() as flask_session:
            self.assertNotIn("username", flask_session)

    def test_registration_rejects_password_mismatch_with_a_page_message(self):
        response = self.client.post(
            "/register",
            data={
                "fullname": "Ada Lovelace",
                "email": "ada@example.com",
                "username": "ada",
                "password": "secret123",
                "confirm_password": "different123",
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Passwords do not match.", response.data)

    def test_task_prompt_includes_the_selected_task_instruction(self):
        build_task_prompt = getattr(App, "build_task_prompt", None)
        self.assertTrue(callable(build_task_prompt))

        prompt = build_task_prompt("sentiment", "This app is wonderful.")

        self.assertIn("sentiment", prompt.lower())
        self.assertIn("This app is wonderful.", prompt)

    def test_free_form_mode_sends_only_the_users_prompt(self):
        prompt = App.build_task_prompt("free_form", "  Write a haiku about Flask.  ")

        self.assertEqual(prompt, "Write a haiku about Flask.")

    def test_ai_submission_displays_result_and_saves_chat_history(self):
        self.app.config["GEMINI_ASKER"] = lambda prompt: "The sentiment is positive."
        with self.client.session_transaction() as flask_session:
            flask_session["username"] = "ada"

        response = self.client.post(
            "/aiAgent",
            data={"task": "sentiment", "prompt": "I enjoy learning Flask."},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"The sentiment is positive.", response.data)
        with self.client.session_transaction() as flask_session:
            history = flask_session["chat_history"]
        self.assertEqual(history[0]["task"], "sentiment")
        self.assertEqual(history[0]["prompt"], "I enjoy learning Flask.")

    def test_clear_history_removes_saved_chat_messages(self):
        with self.client.session_transaction() as flask_session:
            flask_session["username"] = "ada"
            flask_session["chat_history"] = [{"task": "general", "prompt": "Hi", "result": "Hello"}]

        response = self.client.post("/clear-history")

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.headers["Location"].endswith("/aiAgent"))
        with self.client.session_transaction() as flask_session:
            self.assertEqual(flask_session["chat_history"], [])

    def test_ai_errors_are_shown_as_friendly_messages(self):
        def unavailable_ai(_prompt):
            raise RuntimeError("network unavailable")

        self.app.config["GEMINI_ASKER"] = unavailable_ai
        with self.client.session_transaction() as flask_session:
            flask_session["username"] = "ada"

        response = self.client.post(
            "/aiAgent",
            data={"task": "general", "prompt": "Hello"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"The AI request could not be completed.", response.data)
