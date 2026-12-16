"""Authentication and per-account student-data isolation tests."""
import shutil
import json
import tempfile
import unittest
from pathlib import Path

import app as web_app
from student_ranking.accounts import AccountStore


class AuthenticationWebTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.temp_dir.name)
        # Seed the legacy sample data to verify that the first account receives it.
        legacy = self.data_dir / "students.json"
        legacy.write_text(json.dumps([
            {"student_id": "STU001", "full_name": "Legacy Student", "score": 88}
        ]), encoding="utf-8")
        self.original_accounts = web_app.accounts
        web_app.accounts = AccountStore(self.data_dir)
        web_app.app.config.update(TESTING=True)
        self.client = web_app.app.test_client()

    def tearDown(self):
        web_app.accounts = self.original_accounts
        self.temp_dir.cleanup()

    def test_first_account_keeps_existing_records_and_second_account_is_empty(self):
        response = self.client.post("/register", data={
            "username": "first_user", "password": "password123",
            "confirm_password": "password123"
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Legacy Student", response.data)

        self.client.post("/logout", follow_redirects=True)
        response = self.client.post("/register", data={
            "username": "second_user", "password": "password456",
            "confirm_password": "password456"
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        empty_students_page = self.client.get("/students")
        self.assertIn(b"0 records shown", empty_students_page.data)
        self.assertNotIn(b"Legacy Student", empty_students_page.data)

    def test_student_records_are_isolated_between_accounts(self):
        self.client.post("/register", data={
            "username": "first_user", "password": "password123",
            "confirm_password": "password123"
        }, follow_redirects=True)
        self.client.post("/students/add", data={
            "student_id": "30000001", "full_name": "First Account Student", "score": "90"
        })

        self.client.post("/logout", follow_redirects=True)
        self.client.post("/register", data={
            "username": "second_user", "password": "password456",
            "confirm_password": "password456"
        }, follow_redirects=True)
        self.assertNotIn(b"First Account Student", self.client.get("/students").data)

        self.client.post("/students/add", data={
            "student_id": "30000002", "full_name": "Second Account Student", "score": "75"
        })
        self.client.post("/logout", follow_redirects=True)
        self.client.post("/login", data={
            "username": "first_user", "password": "password123"
        }, follow_redirects=True)
        first_page = self.client.get("/students")
        self.assertIn(b"First Account Student", first_page.data)
        self.assertNotIn(b"Second Account Student", first_page.data)

    def test_each_account_has_a_separate_persistent_file(self):
        self.client.post("/register", data={
            "username": "first_user", "password": "password123",
            "confirm_password": "password123"
        })
        first_id = web_app.accounts.authenticate("first_user", "password123")["user_id"]
        first_path = web_app.accounts.student_data_path(first_id)
        self.client.post("/students/add", data={
            "student_id": "30000001", "full_name": "Persistent Student", "score": "91"
        })
        self.assertTrue(first_path.exists())

        self.client.post("/logout")
        self.client.post("/register", data={
            "username": "second_user", "password": "password456",
            "confirm_password": "password456"
        })
        second_id = web_app.accounts.authenticate("second_user", "password456")["user_id"]
        second_path = web_app.accounts.student_data_path(second_id)
        self.assertNotEqual(first_path, second_path)
        self.assertEqual(json.loads(second_path.read_text(encoding="utf-8")), [])

        # A fresh controller reads the saved file after a simulated restart.
        from student_ranking.controller import ApplicationController
        from student_ranking.storage import StudentStorage
        reloaded = ApplicationController(StudentStorage(first_path))
        self.assertEqual(reloaded.search_student("30000001").full_name, "Persistent Student")

    def test_missing_user_folder_and_student_file_are_recreated(self):
        self.client.post("/register", data={
            "username": "first_user", "password": "password123",
            "confirm_password": "password123"
        })
        user_id = web_app.accounts.authenticate("first_user", "password123")["user_id"]
        user_dir = self.data_dir / "users" / user_id
        shutil.rmtree(user_dir)
        path = web_app.accounts.student_data_path(user_id)
        self.assertTrue(path.exists())
        self.assertEqual(json.loads(path.read_text(encoding="utf-8")), [])

    def test_private_pages_require_login_and_logout_clears_session(self):
        response = self.client.get("/", follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])

        self.client.post("/register", data={
            "username": "first_user", "password": "password123",
            "confirm_password": "password123"
        })
        self.client.post("/logout")
        response = self.client.get("/ranking", follow_redirects=False)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/login", response.headers["Location"])


if __name__ == "__main__":
    unittest.main()
