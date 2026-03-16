"""Tests for authentication endpoints: /api/auth/login and /api/auth/me."""
from unittest.mock import patch

from tests.conftest import (
    USERS, PASSWORD, basic_auth_header, MockQuery,
)
from app.models.user import User


class TestLogin:
    """POST /api/auth/login"""

    def test_login_success(self, client, mock_db):
        mock_db.register_query(User, [USERS["admin"]])

        resp = client.post("/api/auth/login", json={
            "username": "admin",
            "password": PASSWORD,
        })

        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True
        assert "token" in body["data"]
        assert body["data"]["user"]["username"] == "admin"

    def test_login_wrong_password(self, client, mock_db):
        mock_db.register_query(User, [USERS["admin"]])

        resp = client.post("/api/auth/login", json={
            "username": "admin",
            "password": "WrongPassword",
        })

        assert resp.status_code == 401
        assert resp.get_json()["success"] is False

    def test_login_unknown_user(self, client, mock_db):
        mock_db.register_query(User, [])  # no match

        resp = client.post("/api/auth/login", json={
            "username": "nobody",
            "password": PASSWORD,
        })

        assert resp.status_code == 401

    def test_login_missing_body(self, client, mock_db):
        resp = client.post("/api/auth/login",
                           data="",
                           content_type="application/json")
        assert resp.status_code == 400

    def test_login_empty_credentials(self, client, mock_db):
        resp = client.post("/api/auth/login", json={
            "username": "",
            "password": "",
        })
        assert resp.status_code == 400

    def test_login_inactive_user(self, client, mock_db):
        inactive = USERS["user1"]
        inactive.IsActive = False
        mock_db.register_query(User, [inactive])

        resp = client.post("/api/auth/login", json={
            "username": "user1",
            "password": PASSWORD,
        })

        assert resp.status_code == 401
        assert "deactivated" in resp.get_json()["message"].lower()


class TestMe:
    """GET /api/auth/me"""

    def test_me_success(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])

        resp = client.get("/api/auth/me",
                          headers=basic_auth_header("user1", PASSWORD))

        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True
        assert body["data"]["username"] == "user1"

    def test_me_no_auth_header(self, client, mock_db):
        resp = client.get("/api/auth/me")
        assert resp.status_code == 401

    def test_me_invalid_auth_format(self, client, mock_db):
        resp = client.get("/api/auth/me",
                          headers={"Authorization": "Bearer fake-token"})
        assert resp.status_code == 401
