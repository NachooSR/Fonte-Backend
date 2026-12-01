import unittest
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.main import app
from app.models.role import Role


VALID_USER_BODY = {
    "id_role": 2,
    "id_store": None,
    "name": "Ana",
    "last_name": "Gomez",
    "email": "ana@example.com",
    "phone_number": "+5491112345678",
    "password": "correct-password",
}


class FakeScalarResult:
    def __init__(self, values):
        self.values = values

    def all(self):
        return self.values


class FakeSession:
    def __init__(self, target_role_name, managed_store_ids=None):
        self.target_role = SimpleNamespace(id_role=2, name=target_role_name)
        self.managed_store_ids = managed_store_ids or []

    def get(self, model, object_id):
        if model is Role:
            return self.target_role
        return None

    def scalar(self, statement):
        return None

    def scalars(self, statement):
        return FakeScalarResult(self.managed_store_ids)

    def add(self, user):
        self.created_user = user

    def commit(self):
        pass

    def rollback(self):
        pass

    def refresh(self, user):
        user.id_user = 100


def actor(role_name, user_id=1):
    return SimpleNamespace(
        id_user=user_id,
        role=SimpleNamespace(name=role_name),
    )


class UserCreationEndpointTests(unittest.TestCase):
    def tearDown(self):
        app.dependency_overrides.clear()

    def test_unauthenticated_request_is_rejected(self):
        app.dependency_overrides[get_db] = lambda: FakeSession("manager")

        with TestClient(app) as client:
            response = client.post("/users/", json=VALID_USER_BODY)

        self.assertEqual(response.status_code, 401)

    def test_employee_cannot_create_users(self):
        app.dependency_overrides[get_db] = lambda: FakeSession("manager")
        app.dependency_overrides[get_current_user] = lambda: actor("employee")

        with TestClient(app) as client:
            response = client.post("/users/", json=VALID_USER_BODY)

        self.assertEqual(response.status_code, 403)

    def test_owner_can_create_manager_without_store(self):
        app.dependency_overrides[get_db] = lambda: FakeSession("manager")
        app.dependency_overrides[get_current_user] = lambda: actor("owner")

        with TestClient(app) as client:
            response = client.post("/users/", json=VALID_USER_BODY)

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["id_role"], 2)
        self.assertNotIn("hashed_password", response.json())

    def test_manager_cannot_assign_employee_to_unmanaged_store(self):
        request_body = {**VALID_USER_BODY, "id_role": 3, "id_store": 9}
        app.dependency_overrides[get_db] = lambda: FakeSession(
            "employee",
            managed_store_ids=[1, 2],
        )
        app.dependency_overrides[get_current_user] = lambda: actor("manager")

        with TestClient(app) as client:
            response = client.post("/users/", json=request_body)

        self.assertEqual(response.status_code, 403)


if __name__ == "__main__":
    unittest.main()
