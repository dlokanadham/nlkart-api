"""Tests for order endpoints: /api/orders."""
from decimal import Decimal
from unittest.mock import patch

from tests.conftest import (
    USERS, PRODUCTS, PASSWORD, basic_auth_header,
    _make_cart_item, _make_order, MockQuery,
)
from app.models.order import Order
from app.models.cart import CartItem
from app.models.product import Product
from app.models.user import User
from app.models.notification import Notification


def _enduser_headers():
    return basic_auth_header("user1", PASSWORD)


class TestOrderList:
    """GET /api/orders"""

    def test_get_orders(self, client, mock_db):
        order = _make_order(1, USERS["user1"], 50000)
        mock_db.register_query(User, [USERS["user1"]])
        mock_db.register_query(Order, [order])

        resp = client.get("/api/orders", headers=_enduser_headers())

        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True
        assert len(body["data"]) == 1

    def test_get_orders_empty(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])
        mock_db.register_query(Order, [])

        resp = client.get("/api/orders", headers=_enduser_headers())

        assert resp.status_code == 200
        assert resp.get_json()["data"] == []

    def test_get_orders_no_auth(self, client, mock_db):
        resp = client.get("/api/orders")
        assert resp.status_code == 401


class TestPlaceOrder:
    """POST /api/orders"""

    def test_place_order_success(self, client, mock_db):
        user = USERS["user1"]
        original_balance = user.WalletBalance
        user.WalletBalance = Decimal("60000")  # enough

        cart_item = _make_cart_item(1, user, PRODUCTS[0], qty=1)
        mock_db.register_query(User, [user])
        mock_db.register_query(CartItem, [cart_item])
        mock_db.register_query(Product, [PRODUCTS[0]])
        mock_db.register_query(Order, [])

        resp = client.post("/api/orders",
                           headers=_enduser_headers(),
                           json={"shippingAddress": "123 Test St"})

        assert resp.status_code == 201
        body = resp.get_json()
        assert body["success"] is True
        assert body["message"] == "Order placed successfully"

        user.WalletBalance = original_balance  # restore

    def test_place_order_empty_cart(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])
        mock_db.register_query(CartItem, [])

        resp = client.post("/api/orders",
                           headers=_enduser_headers(),
                           json={"shippingAddress": "123 Test St"})

        assert resp.status_code == 400
        assert "empty" in resp.get_json()["message"].lower()

    def test_place_order_missing_address(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])

        resp = client.post("/api/orders",
                           headers=_enduser_headers(),
                           json={})

        assert resp.status_code == 400

    def test_place_order_insufficient_balance(self, client, mock_db):
        user = USERS["user1"]
        original_balance = user.WalletBalance
        user.WalletBalance = Decimal("0")  # not enough

        cart_item = _make_cart_item(1, user, PRODUCTS[0], qty=1)
        mock_db.register_query(User, [user])
        mock_db.register_query(CartItem, [cart_item])
        mock_db.register_query(Product, [PRODUCTS[0]])

        resp = client.post("/api/orders",
                           headers=_enduser_headers(),
                           json={"shippingAddress": "123 Test St"})

        assert resp.status_code == 400
        assert "insufficient" in resp.get_json()["message"].lower()

        user.WalletBalance = original_balance  # restore


class TestOrderDetail:
    """GET /api/orders/<id>"""

    def test_get_order_found(self, client, mock_db):
        order = _make_order(1, USERS["user1"], 50000)
        mock_db.register_query(User, [USERS["user1"]])
        mock_db.register_query(Order, [order])

        resp = client.get("/api/orders/1", headers=_enduser_headers())

        assert resp.status_code == 200
        assert resp.get_json()["data"]["orderId"] == 1

    def test_get_order_not_found(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])
        mock_db.register_query(Order, [])

        resp = client.get("/api/orders/999", headers=_enduser_headers())

        assert resp.status_code == 404
