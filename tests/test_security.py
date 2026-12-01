import os
import unittest

from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.services.user_permissions import can_create_role, manager_can_assign_store


class PasswordSecurityTests(unittest.TestCase):
    def test_password_hash_can_be_verified(self):
        encoded_password = hash_password("correct-password")

        self.assertTrue(verify_password("correct-password", encoded_password))
        self.assertFalse(verify_password("wrong-password", encoded_password))

    def test_malformed_hash_is_rejected(self):
        self.assertFalse(verify_password("password", "not-a-valid-hash"))


class TokenSecurityTests(unittest.TestCase):
    def setUp(self):
        self.previous_secret = os.environ.get("JWT_SECRET_KEY")
        os.environ["JWT_SECRET_KEY"] = "test-secret-key-that-is-long-enough-for-hs256"

    def tearDown(self):
        if self.previous_secret is None:
            os.environ.pop("JWT_SECRET_KEY", None)
        else:
            os.environ["JWT_SECRET_KEY"] = self.previous_secret

    def test_token_preserves_authenticated_user_id(self):
        token = create_access_token(42)

        self.assertEqual(decode_access_token(token), 42)


class UserCreationPermissionTests(unittest.TestCase):
    def test_only_owner_to_manager_and_manager_to_employee_are_allowed(self):
        roles = ("owner", "manager", "employee")
        expected_allowed = {("owner", "manager"), ("manager", "employee")}

        for actor_role in roles:
            for target_role in roles:
                with self.subTest(actor=actor_role, target=target_role):
                    self.assertEqual(
                        can_create_role(actor_role, target_role),
                        (actor_role, target_role) in expected_allowed,
                    )

    def test_manager_can_only_assign_a_managed_store(self):
        managed_store_ids = {1, 3}

        self.assertTrue(manager_can_assign_store(1, managed_store_ids))
        self.assertFalse(manager_can_assign_store(2, managed_store_ids))
        self.assertFalse(manager_can_assign_store(None, managed_store_ids))


if __name__ == "__main__":
    unittest.main()
