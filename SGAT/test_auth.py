import tempfile
import unittest
from pathlib import Path

from auth import ROLE_ADMIN, ROLE_USER, UserStore


class UserStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temporary_directory.name) / "users.sqlite3"
        self.store = UserStore(self.database_path)

    def tearDown(self) -> None:
        self.store.close()
        self.temporary_directory.cleanup()

    def test_password_authentication_and_persistence(self) -> None:
        user = self.store.create_user("gerente", "senha-segura-123", ROLE_ADMIN)
        self.assertEqual(self.store.authenticate("GERENTE", "senha-segura-123"), user)
        self.assertIsNone(self.store.authenticate("gerente", "senha-incorreta"))

        self.store.close()
        self.store = UserStore(self.database_path)
        self.assertEqual(self.store.get_user(user.id), user)

    def test_username_is_unique_without_case_sensitivity(self) -> None:
        self.store.create_user("oficina", "senha-segura-123", ROLE_USER)
        with self.assertRaisesRegex(ValueError, "já está em uso"):
            self.store.create_user("OFICINA", "outra-senha-123", ROLE_USER)

    def test_administrator_presence_can_be_checked(self) -> None:
        self.store.create_user("tecnico", "senha-segura-123", ROLE_USER)
        self.assertFalse(self.store.has_administrator())

        administrador = self.store.create_user(
            "suporte",
            "senha-segura-123",
            ROLE_ADMIN,
        )
        self.assertTrue(self.store.has_administrator())
        self.store.delete_user(administrador.id)
        self.assertFalse(self.store.has_administrator())

    def test_user_can_be_updated_and_removed(self) -> None:
        user = self.store.create_user("tecnico", "senha-segura-123", ROLE_USER)
        updated = self.store.update_user(
            user.id,
            "tecnico-novo",
            ROLE_ADMIN,
            "nova-senha-segura-456",
        )

        self.assertEqual(updated.username, "tecnico-novo")
        self.assertEqual(updated.role, ROLE_ADMIN)
        self.assertIsNone(self.store.authenticate("tecnico", "senha-segura-123"))
        self.assertEqual(
            self.store.authenticate("tecnico-novo", "nova-senha-segura-456"),
            updated,
        )

        self.store.delete_user(user.id)
        self.assertEqual(self.store.user_count(), 0)


if __name__ == "__main__":
    unittest.main()
