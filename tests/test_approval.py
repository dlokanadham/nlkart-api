"""Tests for reviewer/approval endpoints: /api/reviewer."""
from tests.conftest import (
    USERS, PRODUCTS, PASSWORD, basic_auth_header, MockQuery,
)
from app.models.product import Product
from app.models.user import User


def _reviewer_headers():
    return basic_auth_header("reviewer1", PASSWORD)


def _enduser_headers():
    return basic_auth_header("user1", PASSWORD)


class TestPendingProducts:
    """GET /api/reviewer/pending"""

    def test_list_pending(self, client, mock_db):
        pending = [p for p in PRODUCTS if p.ApprovalStatus == "Pending"]
        mock_db.register_query(User, [USERS["reviewer1"]])
        mock_db.register_query(Product, pending)

        resp = client.get("/api/reviewer/pending", headers=_reviewer_headers())

        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True

    def test_enduser_cannot_view_pending(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])

        resp = client.get("/api/reviewer/pending", headers=_enduser_headers())

        assert resp.status_code == 403


class TestApproveProduct:
    """POST /api/reviewer/approve/<id>"""

    def test_approve_success(self, client, mock_db):
        pending_product = PRODUCTS[2]  # Mouse, status=Pending
        mock_db.register_query(User, [USERS["reviewer1"]])
        mock_db.register_query(Product, [pending_product])

        resp = client.post(f"/api/reviewer/approve/{pending_product.ProductId}",
                           headers=_reviewer_headers(),
                           json={"notes": "Looks good"})

        assert resp.status_code == 200
        assert resp.get_json()["success"] is True

    def test_approve_not_found(self, client, mock_db):
        mock_db.register_query(User, [USERS["reviewer1"]])
        mock_db.register_query(Product, [])

        resp = client.post("/api/reviewer/approve/999",
                           headers=_reviewer_headers(),
                           json={})

        assert resp.status_code == 404


class TestRejectProduct:
    """POST /api/reviewer/reject/<id>"""

    def test_reject_success(self, client, mock_db):
        pending_product = PRODUCTS[2]
        mock_db.register_query(User, [USERS["reviewer1"]])
        mock_db.register_query(Product, [pending_product])

        resp = client.post(f"/api/reviewer/reject/{pending_product.ProductId}",
                           headers=_reviewer_headers(),
                           json={"notes": "Low quality images"})

        assert resp.status_code == 200
        assert resp.get_json()["success"] is True
        assert "rejected" in resp.get_json()["message"].lower()

    def test_reject_not_found(self, client, mock_db):
        mock_db.register_query(User, [USERS["reviewer1"]])
        mock_db.register_query(Product, [])

        resp = client.post("/api/reviewer/reject/999",
                           headers=_reviewer_headers(),
                           json={"notes": "N/A"})

        assert resp.status_code == 404

    def test_reject_no_auth(self, client, mock_db):
        resp = client.post("/api/reviewer/reject/1", json={})
        assert resp.status_code == 401
