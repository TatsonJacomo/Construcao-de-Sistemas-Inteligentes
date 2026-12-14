import hashlib
import hmac
import os
import sqlite3
from dataclasses import dataclass
from pathlib import Path


ROLE_ADMIN = "Administrador"
ROLE_USER = "Usuário"
VALID_ROLES = (ROLE_ADMIN, ROLE_USER)
PASSWORD_ITERATIONS = 600_000
MIN_PASSWORD_LENGTH = 8


@dataclass(frozen=True)
class User:
    id: int
    username: str
    role: str


def default_database_path() -> Path:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if local_app_data:
        data_directory = Path(local_app_data) / "HelpYouOut"
    else:
        data_directory = Path.home() / ".local" / "share" / "HelpYouOut"
    data_directory.mkdir(parents=True, exist_ok=True)
    return data_directory / "users.sqlite3"


class UserStore:
    def __init__(self, database_path: str | Path | None = None) -> None:
        self.database_path = Path(database_path) if database_path else default_database_path()
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(self.database_path)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                password_hash TEXT NOT NULL,
                salt BLOB NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('Administrador', 'Usuário'))
            )
            """
        )
        self.connection.commit()

    @staticmethod
    def _normalize_username(username: str) -> str:
        normalized = username.strip()
        if not normalized:
            raise ValueError("Informe um nome de usuário.")
        if len(normalized) > 50:
            raise ValueError("O nome de usuário deve ter até 50 caracteres.")
        return normalized

    @staticmethod
    def _validate_password(password: str) -> None:
        if len(password) < MIN_PASSWORD_LENGTH:
            raise ValueError(
                f"A senha deve ter pelo menos {MIN_PASSWORD_LENGTH} caracteres."
            )

    @staticmethod
    def _validate_role(role: str) -> None:
        if role not in VALID_ROLES:
            raise ValueError("Selecione um tipo de usuário válido.")

    @staticmethod
    def _hash_password(password: str, salt: bytes) -> str:
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            salt,
            PASSWORD_ITERATIONS,
        ).hex()

    @staticmethod
    def _user_from_row(row: sqlite3.Row | None) -> User | None:
        if row is None:
            return None
        return User(id=row["id"], username=row["username"], role=row["role"])

    def user_count(self) -> int:
        row = self.connection.execute("SELECT COUNT(*) FROM users").fetchone()
        return int(row[0])

    def has_administrator(self) -> bool:
        row = self.connection.execute(
            "SELECT EXISTS(SELECT 1 FROM users WHERE role = ?)",
            (ROLE_ADMIN,),
        ).fetchone()
        return bool(row[0])

    def list_users(self) -> list[User]:
        rows = self.connection.execute(
            "SELECT id, username, role FROM users ORDER BY username COLLATE NOCASE"
        ).fetchall()
        return [User(id=row["id"], username=row["username"], role=row["role"]) for row in rows]

    def get_user(self, user_id: int) -> User | None:
        row = self.connection.execute(
            "SELECT id, username, role FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        return self._user_from_row(row)

    def get_user_by_username(self, username: str) -> User | None:
        normalized = username.strip()
        row = self.connection.execute(
            "SELECT id, username, role FROM users WHERE username = ?",
            (normalized,),
        ).fetchone()
        return self._user_from_row(row)

    def authenticate(self, username: str, password: str) -> User | None:
        normalized = username.strip()
        row = self.connection.execute(
            "SELECT id, username, role, password_hash, salt FROM users WHERE username = ?",
            (normalized,),
        ).fetchone()
        if row is None:
            return None
        candidate = self._hash_password(password, row["salt"])
        if not hmac.compare_digest(candidate, row["password_hash"]):
            return None
        return User(id=row["id"], username=row["username"], role=row["role"])

    def create_user(self, username: str, password: str, role: str) -> User:
        normalized = self._normalize_username(username)
        self._validate_password(password)
        self._validate_role(role)
        salt = os.urandom(16)
        password_hash = self._hash_password(password, salt)
        try:
            with self.connection:
                cursor = self.connection.execute(
                    """
                    INSERT INTO users (username, password_hash, salt, role)
                    VALUES (?, ?, ?, ?)
                    """,
                    (normalized, password_hash, salt, role),
                )
        except sqlite3.IntegrityError as error:
            if self.get_user_by_username(normalized) is not None:
                raise ValueError("Esse nome de usuário já está em uso.") from error
            raise
        user = self.get_user(cursor.lastrowid)
        if user is None:
            raise RuntimeError("Não foi possível carregar o usuário recém-criado.")
        return user

    def update_user(
        self,
        user_id: int,
        username: str,
        role: str,
        password: str | None = None,
    ) -> User:
        normalized = self._normalize_username(username)
        self._validate_role(role)
        current_user = self.get_user(user_id)
        if current_user is None:
            raise ValueError("O usuário não foi encontrado.")
        existing_user = self.get_user_by_username(normalized)
        if existing_user is not None and existing_user.id != user_id:
            raise ValueError("Esse nome de usuário já está em uso.")

        if password is None:
            with self.connection:
                self.connection.execute(
                    "UPDATE users SET username = ?, role = ? WHERE id = ?",
                    (normalized, role, user_id),
                )
        else:
            self._validate_password(password)
            salt = os.urandom(16)
            password_hash = self._hash_password(password, salt)
            with self.connection:
                self.connection.execute(
                    """
                    UPDATE users
                    SET username = ?, role = ?, password_hash = ?, salt = ?
                    WHERE id = ?
                    """,
                    (normalized, role, password_hash, salt, user_id),
                )

        updated_user = self.get_user(user_id)
        if updated_user is None:
            raise RuntimeError("Não foi possível carregar o usuário atualizado.")
        return updated_user

    def delete_user(self, user_id: int) -> None:
        with self.connection:
            cursor = self.connection.execute("DELETE FROM users WHERE id = ?", (user_id,))
        if cursor.rowcount == 0:
            raise ValueError("O usuário não foi encontrado.")

    def close(self) -> None:
        self.connection.close()
