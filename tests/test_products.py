"""Tests for product browsing endpoints: /api/products."""
from tests.conftest import PRODUCTS, CATEGORIES, MockQuery

from app.models.product import Product, Category


class TestProductList:
    """GET /api/products"""

    def test_list_products(self, client, mock_db):
        approved = [p for p in PRODUCTS if p.ApprovalStatus == "Approved"]
        mock_db.register_query(Product, approved)

        resp = client.get("/api/products")

        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True
        assert "products" in body["data"]
        assert "pagination" in body["data"]

    def test_list_products_empty(self, client, mock_db):
        mock_db.register_query(Product, [])

        resp = client.get("/api/products")

        assert resp.status_code == 200
        assert resp.get_json()["data"]["products"] == []
        assert resp.get_json()["data"]["pagination"]["total"] == 0


class TestProductDetail:
    """GET /api/products/<id>"""

    def test_get_product_found(self, client, mock_db):
        mock_db.register_query(Product, [PRODUCTS[0]])

        resp = client.get("/api/products/1")

        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True
        assert body["data"]["name"] == "Laptop"

    def test_get_product_not_found(self, client, mock_db):
        mock_db.register_query(Product, [])

        resp = client.get("/api/products/999")

        assert resp.status_code == 404


class TestProductSearch:
    """GET /api/products/search"""

    def test_search_with_query(self, client, mock_db):
        mock_db.register_query(Product, [PRODUCTS[0]])

        resp = client.get("/api/products/search?q=Laptop")

        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True

    def test_search_missing_query(self, client, mock_db):
        resp = client.get("/api/products/search")
        assert resp.status_code == 400


class TestCategories:
    """GET /api/products/categories"""

    def test_list_categories(self, client, mock_db):
        mock_db.register_query(Category, CATEGORIES)

        resp = client.get("/api/products/categories")

        assert resp.status_code == 200
        body = resp.get_json()
        assert body["success"] is True
        assert len(body["data"]) == 2
        assert body["data"][0]["name"] == "Electronics"
