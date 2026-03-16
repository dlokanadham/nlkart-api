"""Tests for cart endpoints: /api/cart."""
from decimal import Decimal
from unittest.mock import patch

from tests.conftest import (
    USERS, PRODUCTS, PASSWORD, basic_auth_header,
    _make_cart_item, MockQuery,
)
from app.models.cart import CartItem
from app.models.product import Product
from app.models.user import User


def _enduser_headers():
    return basic_auth_header("user1", PASSWORD)


def _dealer_headers():
    return basic_auth_header("dealer1", PASSWORD)


class TestGetCart:
    """GET /api/cart"""

    def test_get_cart_items(self, client, mock_db):
        cart_item = _make_cart_item(1, USERS["user1"], PRODUCTS[0], qty=2)
        mock_db.register_query(User, [USERS["user1"]])
        mock_db.register_query(CartItem, [cart_item])

        resp = client.get("/api/cart", headers=_enduser_headers())

        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True
        assert body["data"]["itemCount"] == 1

    def test_get_cart_empty(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])
        mock_db.register_query(CartItem, [])

        resp = client.get("/api/cart", headers=_enduser_headers())

        assert resp.status_code == 200
        assert resp.get_json()["data"]["itemCount"] == 0

    def test_get_cart_requires_enduser_role(self, client, mock_db):
        """Dealer should be forbidden from accessing the cart."""
        mock_db.register_query(User, [USERS["dealer1"]])

        resp = client.get("/api/cart", headers=_dealer_headers())

        assert resp.status_code == 403


class TestAddToCart:
    """POST /api/cart"""

    def test_add_product_to_cart(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])
        mock_db.register_query(Product, [PRODUCTS[0]])
        mock_db.register_query(CartItem, [])  # nothing existing

        resp = client.post("/api/cart",
                           headers=_enduser_headers(),
                           json={"productId": 1, "quantity": 1})

        assert resp.status_code == 201
        body = resp.get_json()
        assert body["success"] is True

    def test_add_product_missing_id(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])

        resp = client.post("/api/cart",
                           headers=_enduser_headers(),
                           json={"quantity": 1})

        assert resp.status_code == 400

    def test_add_product_not_found(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])
        mock_db.register_query(Product, [])
        mock_db.register_query(CartItem, [])

        resp = client.post("/api/cart",
                           headers=_enduser_headers(),
                           json={"productId": 999, "quantity": 1})

        assert resp.status_code == 404

    def test_add_no_auth(self, client, mock_db):
        resp = client.post("/api/cart", json={"productId": 1})
        assert resp.status_code == 401


class TestUpdateCartItem:
    """PUT /api/cart/<id>"""

    def test_update_quantity(self, client, mock_db):
        cart_item = _make_cart_item(10, USERS["user1"], PRODUCTS[0], qty=1)
        mock_db.register_query(User, [USERS["user1"]])
        mock_db.register_query(CartItem, [cart_item])
        mock_db.register_query(Product, [PRODUCTS[0]])

        resp = client.put("/api/cart/10",
                          headers=_enduser_headers(),
                          json={"quantity": 3})

        assert resp.status_code == 200
        assert resp.get_json()["success"] is True

    def test_update_invalid_quantity(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])

        resp = client.put("/api/cart/10",
                          headers=_enduser_headers(),
                          json={"quantity": 0})

        assert resp.status_code == 400


class TestDeleteCartItem:
    """DELETE /api/cart/<id>"""

    def test_remove_item(self, client, mock_db):
        cart_item = _make_cart_item(10, USERS["user1"], PRODUCTS[0])
        mock_db.register_query(User, [USERS["user1"]])
        mock_db.register_query(CartItem, [cart_item])

        resp = client.delete("/api/cart/10", headers=_enduser_headers())

        assert resp.status_code == 200
        assert resp.get_json()["success"] is True

    def test_remove_nonexistent_item(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])
        mock_db.register_query(CartItem, [])

        resp = client.delete("/api/cart/999", headers=_enduser_headers())

        assert resp.status_code == 404
