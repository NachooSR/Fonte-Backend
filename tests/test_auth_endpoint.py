import os
import unittest
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.core.security import decode_access_token, hash_password
from app.dependencies.database import get_db
from app.main import app


class FakeLoginSession:
    def __init__(self):
        self.user = SimpleNamespace(
            id_user=7,
            hashed_password=hash_password("correct-password"),
        )

    def scalar(self, statement):
        return self.user


class LoginEndpointTests(unittest.TestCase):
    def setUp(self):
        self.previous_secret = os.environ.get("JWT_SECRET_KEY")
        os.environ["JWT_SECRET_KEY"] = "test-secret-key-that-is-long-enough-for-hs256"
        app.dependency_overrides[get_db] = FakeLoginSession

    def tearDown(self):
        app.dependency_overrides.clear()
        if self.previous_secret is None:
            os.environ.pop("JWT_SECRET_KEY", None)
        else:
            os.environ["JWT_SECRET_KEY"] = self.previous_secret

    def test_valid_credentials_return_a_token_for_the_user(self):
        with TestClient(app) as client:
            response = client.post(
                "/auth/login",
                json={"email": "owner@example.com", "password": "correct-password"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["token_type"], "bearer")
        self.assertEqual(decode_access_token(response.json()["access_token"]), 7)

    def test_wrong_password_returns_generic_unauthorized_error(self):
        with TestClient(app) as client:
            response = client.post(
                "/auth/login",
                json={"email": "owner@example.com", "password": "wrong-password"},
            )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "Incorrect email or password")


if __name__ == "__main__":
    unittest.main()
