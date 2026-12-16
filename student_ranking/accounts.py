"""User account storage and isolated per-user student data paths."""
import json
import re
import shutil
import uuid
from pathlib import Path

from werkzeug.security import check_password_hash, generate_password_hash


class AccountStore:
    def __init__(self, data_dir=None):
        self.data_dir = Path(data_dir) if data_dir else Path(__file__).resolve().parent.parent / "data"
        self.accounts_file = self.data_dir / "users.json"
        self.users_dir = self.data_dir / "users"
        self.legacy_students_file = self.data_dir / "students.json"
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.users_dir.mkdir(parents=True, exist_ok=True)
        if not self.accounts_file.exists():
            self._write_accounts([])
        # Recreate missing per-account folders/files without exposing the
        # legacy shared dataset to an account whose ownership is unknown.
        self._ensure_user_data_files()

    def _ensure_user_data_files(self):
        self.users_dir.mkdir(parents=True, exist_ok=True)
        for account in self._read_accounts():
            user_dir = self.users_dir / account["user_id"]
            user_dir.mkdir(parents=True, exist_ok=True)
            student_file = user_dir / "students.json"
            if not student_file.exists():
                student_file.write_text("[]", encoding="utf-8")

    def _read_accounts(self):
        self.data_dir.mkdir(parents=True, exist_ok=True)
        if not self.accounts_file.exists():
            self._write_accounts([])
            return []
        try:
            accounts = json.loads(self.accounts_file.read_text(encoding="utf-8"))
            if not isinstance(accounts, list):
                raise ValueError("Account data must be a JSON list.")
            for account in accounts:
                if not isinstance(account, dict) or not all(
                    key in account for key in ("user_id", "username", "password_hash")
                ):
                    raise ValueError("Account data contains an invalid account record.")
            return accounts
        except (json.JSONDecodeError, TypeError) as exc:
            raise ValueError(
                f"Could not read account data in {self.accounts_file}. "
                "The file is invalid; it was not overwritten."
            ) from exc

    def _write_accounts(self, accounts):
        self.data_dir.mkdir(parents=True, exist_ok=True)
        temporary = self.accounts_file.with_name(self.accounts_file.name + ".tmp")
        temporary.write_text(json.dumps(accounts, indent=2, ensure_ascii=False), encoding="utf-8")
        temporary.replace(self.accounts_file)

    @staticmethod
    def validate_username(username):
        username = username.strip()
        if not re.fullmatch(r"[A-Za-z0-9_.-]{3,24}", username):
            raise ValueError("Username must be 3–24 characters and use only letters, numbers, dots, underscores or hyphens.")
        return username

    def register(self, username, password):
        username = self.validate_username(username)
        if len(password) < 8:
            raise ValueError("Password must contain at least 8 characters.")

        accounts = self._read_accounts()
        if any(item["username"].casefold() == username.casefold() for item in accounts):
            raise ValueError("That username is already registered.")

        user_id = uuid.uuid4().hex
        user_dir = self.users_dir / user_id
        user_dir.mkdir(parents=True, exist_ok=False)
        student_file = user_dir / "students.json"

        # Move the legacy shared dataset to the first registered account only.
        if not accounts and self.legacy_students_file.exists():
            shutil.copy2(self.legacy_students_file, student_file)
        else:
            student_file.write_text("[]", encoding="utf-8")

        account = {
            "user_id": user_id,
            "username": username,
            "password_hash": generate_password_hash(password),
        }
        accounts.append(account)
        try:
            self._write_accounts(accounts)
        except Exception:
            shutil.rmtree(user_dir, ignore_errors=True)
            raise
        return {"user_id": user_id, "username": username}

    def authenticate(self, username, password):
        username = username.strip()
        for account in self._read_accounts():
            if account["username"].casefold() == username.casefold():
                if check_password_hash(account["password_hash"], password):
                    return {"user_id": account["user_id"], "username": account["username"]}
                break
        return None

    def get_user(self, user_id):
        if not user_id:
            return None
        for account in self._read_accounts():
            if account["user_id"] == user_id:
                return {"user_id": account["user_id"], "username": account["username"]}
        return None

    def student_data_path(self, user_id):
        if not self.get_user(user_id):
            raise ValueError("Unknown user account.")
        self.users_dir.mkdir(parents=True, exist_ok=True)
        user_dir = self.users_dir / user_id
        user_dir.mkdir(parents=True, exist_ok=True)
        student_file = user_dir / "students.json"
        if not student_file.exists():
            student_file.write_text("[]", encoding="utf-8")
        return student_file
