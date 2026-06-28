import unittest

from fastapi.testclient import TestClient

from src.app import app


class AuthTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_signup_requires_authentication(self):
        response = self.client.post(
            "/activities/Chess Club/signup?email=student@example.com"
        )

        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["detail"], "Authentication required")

    def test_register_login_and_signup_flow(self):
        register_response = self.client.post(
            "/auth/register",
            json={
                "email": "student2@example.com",
                "password": "secret123",
                "role": "student",
            },
        )

        self.assertEqual(register_response.status_code, 200)
        payload = register_response.json()
        self.assertIn("access_token", payload)
        self.assertEqual(payload["user"]["email"], "student2@example.com")

        login_response = self.client.post(
            "/auth/login",
            json={"email": "student2@example.com", "password": "secret123"},
        )

        self.assertEqual(login_response.status_code, 200)
        token = login_response.json()["access_token"]

        signup_response = self.client.post(
            "/activities/Chess Club/signup?email=student2@example.com",
            headers={"Authorization": f"Bearer {token}"},
        )

        self.assertEqual(signup_response.status_code, 200)
        self.assertIn("student2@example.com", signup_response.json()["message"])


if __name__ == "__main__":
    unittest.main()
