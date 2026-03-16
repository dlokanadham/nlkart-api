# nlkart-api - Flask REST API Backend

A comprehensive e-commerce REST API built with Flask, Flask-RESTX, and SQLAlchemy. Provides authentication, product management, order processing, wallet system, and role-based access control for the nlkart platform.

## Tech Stack

| Technology | Version | Purpose |
|-----------|---------|---------|
| Flask | 3.1.0 | Web framework |
| Flask-RESTX | 1.3.0 | REST API with auto-generated Swagger docs |
| Flask-CORS | 5.0.0 | Cross-Origin Resource Sharing |
| SQLAlchemy | 2.0.36 | ORM for database operations |
| PyODBC | 5.2.0 | SQL Server ODBC driver |
| Bcrypt | 4.2.1 | Password hashing & verification |

## Features

### Authentication & Authorization
- **Basic Auth** — Base64 encoded username:password in Authorization header
- **Password Hashing** — bcrypt with 12 rounds
- **Role-Based Access** — 5 roles with granular endpoint permissions
- **Auth Middleware** — `@auth_required` and `@role_required(*roles)` decorators

### Business Logic
- **Product Approval Workflow** — Dealer → Pending → Reviewer → Approved/Rejected
- **Wallet Payment System** — Recharge, deduct on orders, transaction history
- **Stock Management** — Validates availability, decrements on order placement
- **Product Ratings** — Auto-calculated average from user reviews
- **Offer/Discount Rules** — Category, season, price range, date-based matching
- **Notification System** — Event-driven alerts (order placed, product approved/rejected)
- **Cart Management** — Add/update/remove with stock validation, prevents duplicates

### API Quality
- **Swagger/OpenAPI** — Auto-generated interactive docs at `/swagger`
- **Consistent JSON Responses** — `{ success: true/false, data/message }` envelope
- **Pagination** — Configurable page size with total counts
- **Sorting & Filtering** — By name, price, rating, category
- **Error Handling** — Proper HTTP status codes with descriptive messages

## Project Structure

```
nlkart-api/
├── run.py                        # Entry point (localhost:8007)
├── requirements.txt              # Python dependencies
│
├── app/
│   ├── __init__.py               # App factory (create_app)
│   ├── config.py                 # Configuration (DB, CORS, SECRET_KEY)
│   ├── database.py               # SQLAlchemy engine, SessionLocal, Base
│   │
│   ├── models/                   # Database ORM models
│   │   ├── user.py               # Role, User
│   │   ├── product.py            # Category, Product
│   │   ├── order.py              # Order, OrderItem
│   │   ├── cart.py               # CartItem
│   │   ├── review.py             # ProductReview
│   │   ├── notification.py       # Notification
│   │   └── offer.py              # OfferRule
│   │
│   ├── middleware/
│   │   └── auth.py               # get_current_user, auth_required, role_required
│   │
│   └── routes/                   # API endpoint namespaces
│       ├── auth.py               # /api/auth — Login, Me
│       ├── products.py           # /api/products — Browse (public)
│       ├── cart.py               # /api/cart — Cart management
│       ├── orders.py             # /api/orders — Order operations
│       ├── reviews.py            # /api/reviews — Product reviews
│       ├── dealer.py             # /api/dealer — Dealer product CRUD
│       ├── approval.py           # /api/reviewer — Approve/reject products
│       ├── users.py              # /api/admin — User management
│       ├── notifications.py      # /api/notifications — User alerts
│       ├── wallet.py             # /api/wallet — Balance & transactions
│       └── admin_utils.py        # /api/admin/utils — Run utilities
│
├── tests/
│   ├── conftest.py               # Shared fixtures, mocks, fake objects
│   ├── test_auth.py              # Authentication tests
│   ├── test_products.py          # Product browsing tests
│   ├── test_cart.py              # Cart management tests
│   ├── test_orders.py            # Order placement tests
│   ├── test_dealer.py            # Dealer operations tests
│   ├── test_approval.py          # Product approval tests
│   └── test_wallet.py            # Wallet & transaction tests
│
└── .gitignore
```

## API Endpoints

### Authentication — `/api/auth`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/auth/login` | None | Login with username/password, returns Base64 token |
| GET | `/api/auth/me` | BasicAuth | Get current authenticated user info |

### Products — `/api/products` (Public)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/products` | None | List approved products (paginated, filterable, sortable) |
| GET | `/api/products/<id>` | None | Get single product details |
| GET | `/api/products/search?q=` | None | Search products by name/description |
| GET | `/api/products/categories` | None | List all active categories |

**Query Parameters:** `page`, `per_page` (max 50), `search`, `category_id`, `sort_by` (name/price/rating/created), `sort_order` (asc/desc)

### Cart — `/api/cart` (EndUser)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/cart` | BasicAuth | Get cart items + total amount |
| POST | `/api/cart` | BasicAuth | Add product to cart (increments if exists) |
| PUT | `/api/cart/<id>` | BasicAuth | Update cart item quantity |
| DELETE | `/api/cart/<id>` | BasicAuth | Remove item from cart |

### Orders — `/api/orders`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/orders` | BasicAuth | List orders (EndUser: own, Admin/Support: all) |
| POST | `/api/orders` | BasicAuth (EndUser) | Place order from cart (deducts wallet) |
| GET | `/api/orders/<id>` | BasicAuth | Get single order details |

**Order Placement Logic:**
1. Validates cart is not empty
2. Checks product stock availability
3. Deducts total from wallet balance
4. Creates transaction record
5. Decrements product stock
6. Clears cart
7. Creates notification

### Reviews — `/api/reviews`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/reviews/<product_id>` | None | Get all reviews + average rating |
| POST | `/api/reviews/<product_id>` | BasicAuth (EndUser) | Add review (1-5 stars, one per user) |

### Dealer — `/api/dealer` (Dealer)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/dealer/products` | BasicAuth | List own products |
| POST | `/api/dealer/products` | BasicAuth | Create product (status: Pending) |
| GET | `/api/dealer/products/<id>` | BasicAuth | Get own product details |
| PUT | `/api/dealer/products/<id>` | BasicAuth | Update product (resets to Pending if rejected) |

### Reviewer — `/api/reviewer` (Reviewer)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/reviewer/pending` | BasicAuth | List all pending products |
| GET | `/api/reviewer/product/<id>` | BasicAuth | Get product details |
| POST | `/api/reviewer/approve/<id>` | BasicAuth | Approve product + notify dealer |
| POST | `/api/reviewer/reject/<id>` | BasicAuth | Reject product + notify dealer |

### Admin — `/api/admin` (Administrator)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/admin/users` | BasicAuth | List all users |
| POST | `/api/admin/users` | BasicAuth | Create new user with role |
| PUT | `/api/admin/users/<id>` | BasicAuth | Update user details |
| PUT | `/api/admin/users/<id>/toggle` | BasicAuth | Toggle active/inactive |
| GET | `/api/admin/roles` | BasicAuth | List all roles |

### Admin Utilities — `/api/admin/utils` (Administrator)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| POST | `/api/admin/utils/run-rating` | BasicAuth | Recalculate product ratings |
| POST | `/api/admin/utils/run-offers` | BasicAuth | Apply offer discount rules |
| POST | `/api/admin/utils/run-notifications` | BasicAuth | Generate event notifications |
| POST | `/api/admin/utils/run-all` | BasicAuth | Run all three utilities |

### Notifications — `/api/notifications`

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/notifications` | BasicAuth | Get notifications + unread count |
| PUT | `/api/notifications/<id>/read` | BasicAuth | Mark notification as read |

### Wallet — `/api/wallet` (EndUser)

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/wallet` | BasicAuth | Get balance + recent transactions |
| POST | `/api/wallet/recharge` | BasicAuth | Add funds (Rs.100 - Rs.50,000) |

### Health Check

| Method | Endpoint | Auth | Description |
|--------|----------|------|-------------|
| GET | `/api/health` | None | Service health status |

## Database Models

### Entity Relationship

```
Roles 1──N Users 1──N Products 1──N ProductReviews
                  │         │
                  │         ├──N CartItems
                  │         │
                  │         └──N OrderItems ──N Orders 1──N Transactions
                  │
                  ├──N Notifications
                  │
                  └──N CartItems

Categories 1──N Products
           1──N OfferRules
```

### Models Summary

| Model | Table | Key Fields |
|-------|-------|------------|
| **Role** | Roles | RoleId, RoleName (unique), Description |
| **User** | Users | UserId, Email (unique), Username (unique), PasswordHash, RoleId (FK), WalletBalance, IsActive |
| **Category** | Categories | CategoryId, Name (unique), Description, ImageUrl, IsActive |
| **Product** | Products | ProductId, DealerId (FK), CategoryId (FK), Name, Price, OriginalPrice, Stock, ApprovalStatus, AverageRating, DiscountPercent, ReviewedBy (FK), ReviewerNotes |
| **CartItem** | CartItems | CartItemId, UserId (FK), ProductId (FK), Quantity — Unique(UserId, ProductId) |
| **Order** | Orders | OrderId, UserId (FK), TotalAmount, DiscountAmount, OrderStatus, ShippingAddress |
| **OrderItem** | OrderItems | OrderItemId, OrderId (FK), ProductId (FK), Quantity, UnitPrice |
| **ProductReview** | ProductReviews | ReviewId, ProductId (FK), UserId (FK), Rating (1-5), Comment — Unique(UserId, ProductId) |
| **Transaction** | Transactions | TransactionId, UserId (FK), OrderId (FK nullable), Amount, Type (Debit/Credit), BalanceAfter |
| **Notification** | Notifications | NotificationId, UserId (FK), Title, Message, IsRead |
| **OfferRule** | OfferRules | OfferId, Name, DiscountPercent, CategoryId (FK nullable), SeasonTag, MinPrice, MaxPrice, IsActive, StartDate, EndDate |

## Database Configuration

```python
# SQL Server connection (Windows Integrated Authentication)
Server: localhost
Database: nlkart_db
Driver: ODBC Driver 17 for SQL Server
Auth: Trusted_Connection=yes
```

## How to Run

### Prerequisites
- Python 3.11+
- SQL Server running on localhost with Windows Authentication
- ODBC Driver 17 for SQL Server
- `nlkart_db` database deployed (see nlkart-database repo)

### Install & Start

```bash
cd nlkart-api

# Install dependencies
python -m pip install -r requirements.txt

# Start the API server
python run.py
```

- API runs at: **http://localhost:8007**
- Swagger UI at: **http://localhost:8007/swagger**

### Test Login

```bash
curl -X POST http://localhost:8007/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"Testing@123"}'
```

## Running Tests

```bash
cd nlkart-api

# Run all tests with verbose output
python -m pytest tests/ -v

# Run specific test file
python -m pytest tests/test_auth.py -v

# Run with coverage
python -m pytest tests/ --cov=app
```

### Test Coverage — 60 tests across 7 files

| Test File | Tests | What It Tests |
|-----------|-------|---------------|
| `test_auth.py` | 5 | Login success, wrong password, unknown user, missing body, empty credentials |
| `test_products.py` | 4 | List products, empty list, product detail, product not found |
| `test_cart.py` | 10 | Get cart, empty cart, add product, update quantity, remove, role access |
| `test_orders.py` | 10 | List orders, place order, insufficient balance, empty cart, stock check |
| `test_dealer.py` | 10 | List own products, create product, edit, role access, status handling |
| `test_approval.py` | 11 | List pending, approve, reject, role access, notification creation |
| `test_wallet.py` | 10 | Get balance, recharge, limits, transaction history, role access |

**Test Infrastructure (`conftest.py`):**
- All database calls mocked — no SQL Server needed for tests
- `get_db` patched in all 12 importing modules
- Fresh fake objects per test (no state leakage between tests)
- Fake classes: FakeUser, FakeProduct, FakeCategory, FakeOrder, FakeCartItem, FakeRole
- MockSession and MockQuery for SQLAlchemy simulation
- `auth_headers(username, password)` fixture for Basic Auth

## Example API Requests

### Login
```bash
POST /api/auth/login
Content-Type: application/json

{"username": "admin", "password": "Testing@123"}

# Response 200:
{
  "success": true,
  "data": {
    "token": "YWRtaW46VGVzdGluZ0AxMjM=",
    "user": { "userId": 1, "username": "admin", "roleName": "Administrator", ... }
  }
}
```

### Browse Products
```bash
GET /api/products?page=1&per_page=12&category_id=1&sort_by=price&sort_order=asc

# Response 200:
{
  "success": true,
  "data": {
    "products": [...],
    "pagination": { "page": 1, "perPage": 12, "total": 20, "totalPages": 2 }
  }
}
```

### Place Order
```bash
POST /api/orders
Authorization: Basic dXNlcjE6VGVzdGluZ0AxMjM=
Content-Type: application/json

{"shippingAddress": "123 Main St, Mumbai, India"}

# Response 201:
{
  "success": true,
  "message": "Order placed successfully",
  "data": { "orderId": 1, "totalAmount": 3498.00, "items": [...] }
}
```

## Role Permissions Matrix

| Endpoint Group | EndUser | Dealer | Reviewer | Administrator | SupportAgent |
|---------------|---------|--------|----------|---------------|-------------|
| Products (browse) | Read | Read | Read | Read | Read |
| Cart | CRUD | - | - | - | - |
| Orders | Own | - | - | All | All |
| Reviews | Create | - | - | - | - |
| Dealer Products | - | CRUD | - | - | - |
| Approve/Reject | - | - | Yes | - | - |
| User Management | - | - | - | CRUD | - |
| Wallet | Own | - | - | - | - |
| Notifications | Own | Own | Own | Own | Own |
| Admin Utilities | - | - | - | Run | - |

## Related Repositories

| Repo | Description |
|------|-------------|
| [nlkart](https://github.com/dlokanadham/nlkart) | React frontend |
| [nlkart-database](https://github.com/dlokanadham/nlkart-database) | SQL Server DACPAC project |
| [nlkart-utils](https://github.com/dlokanadham/nlkart-utils) | Python utility scripts |
| [nlkart-trend-analyzer](https://github.com/dlokanadham/nlkart-trend-analyzer) | Analytics dashboard |
