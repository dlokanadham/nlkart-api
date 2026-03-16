"""Tests for dealer endpoints: /api/dealer."""
from tests.conftest import (
    USERS, PRODUCTS, PASSWORD, basic_auth_header, MockQuery,
)
from app.models.product import Product
from app.models.user import User


def _dealer_headers():
    return basic_auth_header("dealer1", PASSWORD)


def _enduser_headers():
    return basic_auth_header("user1", PASSWORD)


class TestDealerGetProducts:
    """GET /api/dealer/products"""

    def test_list_own_products(self, client, mock_db):
        dealer_products = [p for p in PRODUCTS if p.DealerId == USERS["dealer1"].UserId]
        mock_db.register_query(User, [USERS["dealer1"]])
        mock_db.register_query(Product, dealer_products)

        resp = client.get("/api/dealer/products", headers=_dealer_headers())

        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True
        assert len(body["data"]) == len(dealer_products)

    def test_enduser_cannot_access_dealer_products(self, client, mock_db):
        mock_db.register_query(User, [USERS["user1"]])

        resp = client.get("/api/dealer/products", headers=_enduser_headers())

        assert resp.status_code == 403


class TestDealerAddProduct:
    """POST /api/dealer/products"""

    def test_add_product_success(self, client, mock_db):
        mock_db.register_query(User, [USERS["dealer1"]])

        resp = client.post("/api/dealer/products",
                           headers=_dealer_headers(),
                           json={
                               "name": "New Gadget",
                               "categoryId": 1,
                               "price": 999.99,
                               "originalPrice": 1200.00,
                               "stock": 50,
                           })

        assert resp.status_code == 201
        body = resp.get_json()
        assert body["success"] is True
        assert "submitted for review" in body["message"].lower()

    def test_add_product_missing_name(self, client, mock_db):
        mock_db.register_query(User, [USERS["dealer1"]])

        resp = client.post("/api/dealer/products",
                           headers=_dealer_headers(),
                           json={
                               "categoryId": 1,
                               "price": 999.99,
                               "originalPrice": 1200.00,
                               "stock": 50,
                           })

        assert resp.status_code == 400

    def test_add_product_invalid_price(self, client, mock_db):
        mock_db.register_query(User, [USERS["dealer1"]])

        resp = client.post("/api/dealer/products",
                           headers=_dealer_headers(),
                           json={
                               "name": "Test",
                               "categoryId": 1,
                               "price": -10,
                               "originalPrice": 100,
                               "stock": 5,
                           })

        assert resp.status_code == 400


class TestDealerUpdateProduct:
    """PUT /api/dealer/products/<id>"""

    def test_update_product(self, client, mock_db):
        product = PRODUCTS[0]  # owned by dealer1
        mock_db.register_query(User, [USERS["dealer1"]])
        mock_db.register_query(Product, [product])

        resp = client.put(f"/api/dealer/products/{product.ProductId}",
                          headers=_dealer_headers(),
                          json={"name": "Updated Laptop", "stock": 200})

        assert resp.status_code == 200
        assert resp.get_json()["success"] is True

    def test_update_product_not_found(self, client, mock_db):
        mock_db.register_query(User, [USERS["dealer1"]])
        mock_db.register_query(Product, [])

        resp = client.put("/api/dealer/products/999",
                          headers=_dealer_headers(),
                          json={"name": "Ghost"})

        assert resp.status_code == 404


class TestDealerGetSingleProduct:
    """GET /api/dealer/products/<id>"""

    def test_get_own_product(self, client, mock_db):
        mock_db.register_query(User, [USERS["dealer1"]])
        mock_db.register_query(Product, [PRODUCTS[0]])

        resp = client.get(f"/api/dealer/products/{PRODUCTS[0].ProductId}",
                          headers=_dealer_headers())

        assert resp.status_code == 200
        assert resp.get_json()["data"]["name"] == "Laptop"

    def test_get_nonexistent_product(self, client, mock_db):
        mock_db.register_query(User, [USERS["dealer1"]])
        mock_db.register_query(Product, [])

        resp = client.get("/api/dealer/products/999",
                          headers=_dealer_headers())

        assert resp.status_code == 404
