"""Tests for wallet endpoints: /api/wallet."""
from decimal import Decimal

from tests.conftest import (
    USERS, PASSWORD, basic_auth_header, MockQuery,
)
from app.models.user import User


def _enduser_headers():
    return basic_auth_header("user1", PASSWORD)


def _dealer_headers():
    return basic_auth_header("dealer1", PASSWORD)


class _FakeRow:
    """Mimics a raw SQL result row accessed by index."""

    def __init__(self, data):
        self._data = data

    def __getitem__(self, idx):
        return self._data[idx]


class TestGetWallet:
    """GET /api/wallet"""

    def test_get_balance(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])
        mock_db._execute_results = []  # no transactions

        resp = client.get("/api/wallet", headers=_enduser_headers())

        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True
        assert "balance" in body["data"]

    def test_wallet_requires_enduser(self, client, mock_db):
        mock_db.register_query(User, [USERS["dealer1"]])

        resp = client.get("/api/wallet", headers=_dealer_headers())

        assert resp.status_code == 403

    def test_wallet_no_auth(self, client, mock_db):
        resp = client.get("/api/wallet")
        assert resp.status_code == 401


class TestWalletRecharge:
    """POST /api/wallet/recharge"""

    def test_recharge_success(self, client, mock_db):
        user = USERS["user1"]
        original_balance = user.WalletBalance
        mock_db.register_query(User, [user])

        resp = client.post("/api/wallet/recharge",
                           headers=_enduser_headers(),
                           json={"amount": 500})

        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True
        assert body["data"]["amountAdded"] == 500

        user.WalletBalance = original_balance  # restore

    def test_recharge_below_minimum(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])

        resp = client.post("/api/wallet/recharge",
                           headers=_enduser_headers(),
                           json={"amount": 50})

        assert resp.status_code == 400
        assert "minimum" in resp.get_json()["message"].lower()

    def test_recharge_above_maximum(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])

        resp = client.post("/api/wallet/recharge",
                           headers=_enduser_headers(),
                           json={"amount": 60000})

        assert resp.status_code == 400
        assert "maximum" in resp.get_json()["message"].lower()

    def test_recharge_missing_body(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])

        resp = client.post("/api/wallet/recharge",
                           headers=_enduser_headers(),
                           data="",
                           content_type="application/json")

        assert resp.status_code == 400

    def test_recharge_no_auth(self, client, mock_db):
        resp = client.post("/api/wallet/recharge", json={"amount": 500})
        assert resp.status_code == 401
