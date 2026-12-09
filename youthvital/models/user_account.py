"""
/****************************************************************
 Class UserAccount   (ADDED - the group's diagram has no login class)
 Implemented by: Sabrynna Lintau Anak Hendry (112212)
 Purpose : Sign up (unlimited users) and log in. Passwords are stored
           as SHA-256 hashes with a random salt, never in plain text.
           Accounts are stored in data/accounts.json through
           JSONDatabase.read/write("accounts", username).
 AI Usage: Generated with Claude (Anthropic); reviewed by the group.
****************************************************************/
"""
import hashlib
import re
import secrets
from datetime import datetime

from youthvital.utils import trace

USERNAME_RULE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{2,19}$")


class UserAccount:
    def __init__(self, username, full_name, password_hash, salt, created_at=None):
        self.__username = username.lower()
        self.__full_name = full_name
        self.__password_hash = password_hash
        self.__salt = salt
        self.__created_at = created_at or datetime.now().strftime("%Y-%m-%d %H:%M")

    # ------------------------------------------------------------ properties
    @property
    def username(self):
        return self.__username

    @property
    def full_name(self):
        return self.__full_name

    @property
    def first_name(self):
        return self.__full_name.split()[0] if self.__full_name.strip() else self.__username

    @property
    def created_at(self):
        return self.__created_at

    # ------------------------------------------------------------ password
    @staticmethod
    def hash_password(password, salt):
        return hashlib.sha256((salt + password).encode("utf-8")).hexdigest()

    def check_password(self, password):
        return self.hash_password(password, self.__salt) == self.__password_hash

    # ------------------------------------------------------------ JSON
    def to_dict(self):
        return {"username": self.__username, "full_name": self.__full_name,
                "password_hash": self.__password_hash, "salt": self.__salt, "created_at": self.__created_at}

    @classmethod
    def from_dict(cls, raw):
        return cls(raw["username"], raw["full_name"], raw["password_hash"], raw["salt"], raw.get("created_at"))

    # ------------------------------------------------------------ validation
    @staticmethod
    def validate_username(username):
        username = (username or "").strip()
        if not username:
            return "Wrong user input: username is empty."
        if not username[0].isalpha():
            return "Wrong user input: username must start with a letter."
        if not USERNAME_RULE.match(username):
            return "Wrong user input: username must be 3-20 letters, numbers or _ (no spaces)."
        return ""

    @staticmethod
    def validate_password(password, confirm=None):
        if not password:
            return "Wrong user input: password is empty."
        if len(password) < 6:
            return "Wrong user input: password needs at least 6 characters."
        if not any(c.isdigit() for c in password) or not any(c.isalpha() for c in password):
            return "Wrong user input: password must contain letters and numbers."
        if confirm is not None and password != confirm:
            return "Wrong user input: passwords do not match."
        return ""

    # ------------------------------------------------------------ sign up / login
    @classmethod
    def register(cls, accounts_db, username, full_name, password, confirm):
        """Returns (UserAccount or None, message)."""
        error = cls.validate_username(username)
        if not error and not str(full_name).strip():
            error = "Wrong user input: please enter your full name."
        error = error or cls.validate_password(password, confirm)
        if error:
            return None, error
        key = username.strip().lower()
        if accounts_db.read("accounts", key) is not None:
            return None, "Username already taken - please choose another one."
        salt = secrets.token_hex(8)
        account = cls(key, str(full_name).strip(), cls.hash_password(password, salt), salt)
        accounts_db.write("accounts", key, account.to_dict())
        trace("UserAccount", "register", key)
        return account, f"Account '{key}' created. You can log in now."

    @classmethod
    def login(cls, accounts_db, username, password):
        """Returns (UserAccount or None, message)."""
        username = (username or "").strip()
        if not username or not password:
            return None, "Wrong user input: please fill in both username and password."
        error = cls.validate_username(username)
        if error:
            return None, error
        raw = accounts_db.read("accounts", username.lower())
        if raw is None or not cls.from_dict(raw).check_password(password):
            trace("UserAccount", "login", f"FAILED for '{username}'")
            return None, "Wrong user input: incorrect username or password."
        trace("UserAccount", "login", f"success: {username.lower()}")
        return cls.from_dict(raw), "OK"
