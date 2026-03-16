"""
Shared fixtures for nlkart-api tests.

All database calls are mocked so tests run without a real SQL Server connection.
"""
import base64
import copy
from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import MagicMock, patch

import bcrypt
import pytest

from app.models.user import User, Role
from app.models.product import Product, Category
from app.models.cart import CartItem
from app.models.order import Order, OrderItem
from app.models.notification import Notification


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def basic_auth_header(username: str, password: str) -> dict:
    """Return an Authorization header dict for Basic Auth."""
    token = base64.b64encode(f"{username}:{password}".encode()).decode()
    return {"Authorization": f"Basic {token}"}


def make_password_hash(plain: str) -> str:
    """Create a bcrypt hash identical to what the app expects."""
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


# ---------------------------------------------------------------------------
# Pre-built domain objects
# ---------------------------------------------------------------------------

PASSWORD = "Testing@123"
PASSWORD_HASH = make_password_hash(PASSWORD)
NOW = datetime(2026, 1, 15, 12, 0, 0, tzinfo=timezone.utc)


class FakeRole:
    def __init__(self, role_id, name):
        self.RoleId = role_id
        self.RoleName = name
        self.Description = f"{name} role"

def _make_role(role_id, name):
    return FakeRole(role_id, name)


ROLES = {
    "Administrator": _make_role(1, "Administrator"),
    "Dealer": _make_role(2, "Dealer"),
    "Reviewer": _make_role(3, "Reviewer"),
    "EndUser": _make_role(4, "EndUser"),
    "SupportAgent": _make_role(5, "SupportAgent"),
}


class FakeUser:
    def __init__(self, user_id, username, role_name, wallet=0):
        self.UserId = user_id
        self.Email = f"{username}@nlkart.com"
        self.Username = username
        self.PasswordHash = PASSWORD_HASH
        self.FirstName = username.capitalize()
        self.LastName = "Test"
        self.RoleId = ROLES[role_name].RoleId
        self.role = ROLES[role_name]
        self.WalletBalance = Decimal(str(wallet))
        self.IsActive = True
        self.CreatedAt = NOW
        self.UpdatedAt = NOW

    def to_dict(self):
        return {
            'userId': self.UserId, 'email': self.Email,
            'username': self.Username, 'firstName': self.FirstName,
            'lastName': self.LastName, 'roleId': self.RoleId,
            'roleName': self.role.RoleName, 'walletBalance': float(self.WalletBalance),
            'isActive': self.IsActive, 'createdAt': self.CreatedAt.isoformat(),
            'updatedAt': self.UpdatedAt.isoformat(),
        }

def _make_user(user_id, username, role_name, wallet=0):
    return FakeUser(user_id, username, role_name, wallet)


def fresh_users():
    """Return a fresh dict of FakeUser objects (no shared mutable state)."""
    return {
        "admin": _make_user(1, "admin", "Administrator"),
        "dealer1": _make_user(2, "dealer1", "Dealer"),
        "reviewer1": _make_user(3, "reviewer1", "Reviewer"),
        "user1": _make_user(4, "user1", "EndUser", wallet=5000),
    }

# Module-level USERS for backward compatibility - tests import this directly.
# We re-create fresh objects before each test via the autouse fixture below.
USERS = fresh_users()


class FakeCategory:
    def __init__(self, cat_id, name):
        self.CategoryId = cat_id
        self.Name = name
        self.Description = f"{name} category"
        self.ImageUrl = None
        self.IsActive = True

    def to_dict(self):
        return {
            'categoryId': self.CategoryId, 'name': self.Name,
            'description': self.Description, 'imageUrl': self.ImageUrl,
            'isActive': self.IsActive,
        }

def _make_category(cat_id, name):
    return FakeCategory(cat_id, name)


def fresh_categories():
    return [
        _make_category(1, "Electronics"),
        _make_category(2, "Clothing"),
    ]

CATEGORIES = fresh_categories()


class FakeProduct:
    def __init__(self, pid, dealer, category, name, price, status="Approved", stock=100):
        self.ProductId = pid
        self.DealerId = dealer.UserId
        self.dealer = dealer
        self.CategoryId = category.CategoryId
        self.category = category
        self.Name = name
        self.Description = f"Description for {name}"
        self.Price = Decimal(str(price))
        self.OriginalPrice = Decimal(str(price + 100))
        self.ImageUrl = None
        self.Stock = stock
        self.ApprovalStatus = status
        self.ReviewerNotes = None
        self.ReviewedBy = None
        self.ReviewedAt = None
        self.AverageRating = Decimal("0")
        self.DiscountPercent = Decimal("0")
        self.CreatedAt = NOW
        self.UpdatedAt = NOW

    def to_dict(self):
        return {
            'productId': self.ProductId, 'dealerId': self.DealerId,
            'dealerName': f"{self.dealer.FirstName} {self.dealer.LastName}",
            'categoryId': self.CategoryId,
            'categoryName': self.category.Name if self.category else None,
            'name': self.Name, 'description': self.Description,
            'price': float(self.Price), 'originalPrice': float(self.OriginalPrice),
            'imageUrl': self.ImageUrl, 'stock': self.Stock,
            'approvalStatus': self.ApprovalStatus, 'reviewerNotes': self.ReviewerNotes,
            'averageRating': float(self.AverageRating),
            'discountPercent': float(self.DiscountPercent),
            'createdAt': self.CreatedAt.isoformat(), 'updatedAt': self.UpdatedAt.isoformat(),
        }

def _make_product(pid, dealer, category, name, price, status="Approved", stock=100):
    return FakeProduct(pid, dealer, category, name, price, status, stock)


def fresh_products():
    return [
        _make_product(1, USERS["dealer1"], CATEGORIES[0], "Laptop", 50000),
        _make_product(2, USERS["dealer1"], CATEGORIES[1], "T-Shirt", 500),
        _make_product(3, USERS["dealer1"], CATEGORIES[0], "Mouse", 300, status="Pending"),
    ]

PRODUCTS = fresh_products()


class FakeCartItem:
    def __init__(self, cid, user, product, qty=1):
        self.CartItemId = cid
        self.UserId = user.UserId
        self.ProductId = product.ProductId
        self.product = product
        self.Quantity = qty
        self.AddedAt = NOW

    def to_dict(self):
        return {
            'cartItemId': self.CartItemId, 'userId': self.UserId,
            'productId': self.ProductId,
            'productName': self.product.Name if self.product else None,
            'productImage': self.product.ImageUrl if self.product else None,
            'productPrice': float(self.product.Price) if self.product else 0,
            'originalPrice': float(self.product.OriginalPrice) if self.product else 0,
            'stock': self.product.Stock if self.product else 0,
            'quantity': self.Quantity,
            'addedAt': self.AddedAt.isoformat() if self.AddedAt else None,
        }

def _make_cart_item(cid, user, product, qty=1):
    return FakeCartItem(cid, user, product, qty)


class FakeOrder:
    def __init__(self, oid, user, total, status="Placed"):
        self.OrderId = oid
        self.UserId = user.UserId
        self.TotalAmount = Decimal(str(total))
        self.DiscountAmount = Decimal("0")
        self.OrderStatus = status
        self.ShippingAddress = "123 Test St"
        self.CreatedAt = NOW
        self.items = []

    def to_dict(self):
        return {
            'orderId': self.OrderId, 'userId': self.UserId,
            'totalAmount': float(self.TotalAmount),
            'discountAmount': float(self.DiscountAmount),
            'orderStatus': self.OrderStatus,
            'shippingAddress': self.ShippingAddress,
            'createdAt': self.CreatedAt.isoformat(),
            'items': [],
        }

def _make_order(oid, user, total, status="Placed"):
    return FakeOrder(oid, user, total, status)


# ---------------------------------------------------------------------------
# Mock DB session helper
# ---------------------------------------------------------------------------

class MockQuery:
    """Chainable mock that mimics SQLAlchemy query patterns."""

    def __init__(self, results=None):
        self._results = results or []

    def filter(self, *args, **kwargs):
        return self

    def order_by(self, *args):
        return self

    def offset(self, n):
        return self

    def limit(self, n):
        return self

    def count(self):
        return len(self._results)

    def all(self):
        return list(self._results)

    def first(self):
        return self._results[0] if self._results else None


class MockSession:
    """Minimal DB session mock."""

    def __init__(self):
        self._query_map = {}
        self.added = []
        self.deleted = []
        self.committed = False
        self.rolled_back = False
        self._execute_results = []

    def register_query(self, model_cls, results):
        self._query_map[model_cls] = results

    def query(self, model_cls):
        results = self._query_map.get(model_cls, [])
        return MockQuery(results)

    def add(self, obj):
        self.added.append(obj)

    def delete(self, obj):
        self.deleted.append(obj)

    def flush(self):
        for obj in self.added:
            if hasattr(obj, "OrderId") and obj.OrderId is None:
                obj.OrderId = 999

    def commit(self):
        self.committed = True

    def rollback(self):
        self.rolled_back = True

    def refresh(self, obj):
        pass

    def execute(self, *args, **kwargs):
        return self._execute_results

    def close(self):
        pass


# ---------------------------------------------------------------------------
# All modules that do `from app.database import get_db`
# ---------------------------------------------------------------------------

_GET_DB_PATCH_TARGETS = [
    "app.database.get_db",
    "app.middleware.auth.get_db",
    "app.routes.auth.get_db",
    "app.routes.products.get_db",
    "app.routes.cart.get_db",
    "app.routes.orders.get_db",
    "app.routes.dealer.get_db",
    "app.routes.approval.get_db",
    "app.routes.wallet.get_db",
    "app.routes.users.get_db",
    "app.routes.reviews.get_db",
    "app.routes.notifications.get_db",
]


# ---------------------------------------------------------------------------
# Pytest fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def _reset_shared_objects():
    """Reset module-level USERS, PRODUCTS, CATEGORIES before each test
    so that mutations in one test don't leak to the next."""
    global USERS, PRODUCTS, CATEGORIES
    USERS.update(fresh_users())
    CATEGORIES[:] = fresh_categories()
    PRODUCTS[:] = fresh_products()
    yield


@pytest.fixture()
def app():
    """Create the Flask app for testing."""
    from app import create_app
    application = create_app()
    application.config["TESTING"] = True
    return application


@pytest.fixture()
def client(app):
    """Flask test client."""
    return app.test_client()


@pytest.fixture()
def mock_db():
    """Return a fresh MockSession and patch get_db in ALL modules."""
    session = MockSession()
    patchers = [patch(target, return_value=session) for target in _GET_DB_PATCH_TARGETS]
    for p in patchers:
        p.start()
    yield session
    for p in patchers:
        p.stop()


@pytest.fixture()
def auth_headers():
    """Return a dict-factory for auth headers by username."""
    def _headers(username="user1"):
        return basic_auth_header(username, PASSWORD)
    return _headers
