"""Unit tests for the DigiKart API."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.models import Product

# Create in-memory SQLite database for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    """Override database dependency for testing."""
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()


@pytest.fixture(scope="function")
def test_db():
    """Create test database."""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(test_db):
    """Create test client."""
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture
def sample_product():
    """Sample product data."""
    return {
        "name": "Test Product",
        "description": "A test product",
        "price": 29.99,
        "stock": 10
    }


class TestRoot:
    """Test root endpoints."""

    def test_root(self, client):
        """Test root endpoint."""
        response = client.get("/")
        assert response.status_code == 200
        assert "message" in response.json()
        assert "DigiKart API" in response.json()["message"]

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


class TestProducts:
    """Test product endpoints."""

    def test_create_product(self, client, sample_product):
        """Test creating a product."""
        response = client.post("/products", json=sample_product)
        assert response.status_code == 201
        data = response.json()
        assert data["name"] == sample_product["name"]
        assert data["price"] == sample_product["price"]
        assert "id" in data
        assert "created_at" in data

    def test_create_product_invalid_price(self, client):
        """Test creating a product with invalid price."""
        invalid_product = {
            "name": "Invalid Product",
            "price": -10.0,
            "stock": 5
        }
        response = client.post("/products", json=invalid_product)
        assert response.status_code == 422

    def test_list_products_empty(self, client):
        """Test listing products when none exist."""
        response = client.get("/products")
        assert response.status_code == 200
        assert response.json() == []

    def test_list_products(self, client, sample_product):
        """Test listing products."""
        # Create a product first
        client.post("/products", json=sample_product)

        response = client.get("/products")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == sample_product["name"]

    def test_list_products_pagination(self, client):
        """Test product pagination."""
        # Create multiple products
        for i in range(5):
            client.post("/products", json={
                "name": f"Product {i}",
                "price": 10.0 + i,
                "stock": 10
            })

        response = client.get("/products?skip=2&limit=2")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2

    def test_get_product(self, client, sample_product):
        """Test getting a product by ID."""
        # Create a product first
        create_response = client.post("/products", json=sample_product)
        product_id = create_response.json()["id"]

        response = client.get(f"/products/{product_id}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == product_id
        assert data["name"] == sample_product["name"]

    def test_get_product_not_found(self, client):
        """Test getting a non-existent product."""
        response = client.get("/products/999")
        assert response.status_code == 404
        assert "not found" in response.json()["detail"].lower()


class TestCart:
    """Test cart endpoints."""

    def test_add_to_cart(self, client, sample_product):
        """Test adding item to cart."""
        # Create a product first
        create_response = client.post("/products", json=sample_product)
        product_id = create_response.json()["id"]

        cart_item = {"product_id": product_id, "quantity": 2}
        response = client.post("/cart/items", json=cart_item)
        assert response.status_code == 201
        data = response.json()
        assert data["product_id"] == product_id
        assert data["quantity"] == 2

    def test_add_to_cart_product_not_found(self, client):
        """Test adding non-existent product to cart."""
        cart_item = {"product_id": 999, "quantity": 1}
        response = client.post("/cart/items", json=cart_item)
        assert response.status_code == 404

    def test_add_to_cart_insufficient_stock(self, client, sample_product):
        """Test adding more items than available stock."""
        # Create a product with limited stock
        create_response = client.post("/products", json=sample_product)
        product_id = create_response.json()["id"]

        cart_item = {"product_id": product_id, "quantity": 100}
        response = client.post("/cart/items", json=cart_item)
        assert response.status_code == 400
        assert "stock" in response.json()["detail"].lower()

    def test_add_to_cart_update_quantity(self, client, sample_product):
        """Test updating quantity when adding same product again."""
        # Create a product
        create_response = client.post("/products", json=sample_product)
        product_id = create_response.json()["id"]

        # Add to cart first time
        cart_item = {"product_id": product_id, "quantity": 2}
        client.post("/cart/items", json=cart_item)

        # Add same product again
        response = client.post("/cart/items", json=cart_item)
        assert response.status_code == 201
        data = response.json()
        assert data["quantity"] == 4  # 2 + 2

    def test_view_cart_empty(self, client):
        """Test viewing empty cart."""
        response = client.get("/cart")
        assert response.status_code == 200
        data = response.json()
        assert data["items"] == []
        assert data["total_items"] == 0
        assert data["subtotal"] == 0

    def test_view_cart(self, client, sample_product):
        """Test viewing cart with items."""
        # Create a product and add to cart
        create_response = client.post("/products", json=sample_product)
        product_id = create_response.json()["id"]

        cart_item = {"product_id": product_id, "quantity": 2}
        client.post("/cart/items", json=cart_item)

        response = client.get("/cart")
        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 1
        assert data["total_items"] == 2
        assert data["subtotal"] == sample_product["price"] * 2


class TestCheckout:
    """Test checkout endpoint."""

    def test_checkout_empty_cart(self, client):
        """Test checkout with empty cart."""
        response = client.post("/checkout")
        assert response.status_code == 400
        assert "empty" in response.json()["detail"].lower()

    def test_checkout_success(self, client, sample_product):
        """Test successful checkout."""
        # Create a product and add to cart
        create_response = client.post("/products", json=sample_product)
        product_id = create_response.json()["id"]

        cart_item = {"product_id": product_id, "quantity": 2}
        client.post("/cart/items", json=cart_item)

        response = client.post("/checkout")
        assert response.status_code == 200
        data = response.json()
        assert "order_id" in data
        assert data["total_amount"] == sample_product["price"] * 2
        assert data["status"] == "completed"

        # Verify cart is empty after checkout
        cart_response = client.get("/cart")
        assert len(cart_response.json()["items"]) == 0

        # Verify stock is updated
        product_response = client.get(f"/products/{product_id}")
        assert product_response.json()["stock"] == sample_product["stock"] - 2

    def test_checkout_insufficient_stock(self, client):
        """Test checkout when stock becomes insufficient."""
        # Create a product with limited stock
        product = {
            "name": "Limited Product",
            "price": 50.0,
            "stock": 1
        }
        create_response = client.post("/products", json=product)
        product_id = create_response.json()["id"]

        # Try to add more than available
        cart_item = {"product_id": product_id, "quantity": 1}
        client.post("/cart/items", json=cart_item)

        # Manually reduce stock to 0 to simulate race condition
        # In real scenario, another user might have purchased
        db = next(override_get_db())
        product_obj = db.query(Product).filter(Product.id == product_id).first()
        product_obj.stock = 0
        db.commit()

        response = client.post("/checkout")
        assert response.status_code == 400
        assert "stock" in response.json()["detail"].lower()


class TestEdgeCases:
    """Test edge cases and error scenarios."""

    def test_create_product_with_zero_stock(self, client):
        """Test creating a product with zero stock."""
        product = {
            "name": "Zero Stock Product",
            "price": 10.0,
            "stock": 0
        }
        response = client.post("/products", json=product)
        assert response.status_code == 201
        assert response.json()["stock"] == 0

    def test_create_product_with_description(self, client):
        """Test creating a product with description."""
        product = {
            "name": "Product with Description",
            "description": "This is a detailed description",
            "price": 25.0,
            "stock": 5
        }
        response = client.post("/products", json=product)
        assert response.status_code == 201
        assert response.json()["description"] == "This is a detailed description"

    def test_list_products_with_skip_and_limit(self, client):
        """Test listing products with skip and limit parameters."""
        # Create multiple products
        for i in range(10):
            client.post("/products", json={
                "name": f"Product {i}",
                "price": 10.0 + i,
                "stock": 5
            })

        # Test with skip and limit
        response = client.get("/products?skip=3&limit=3")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3

    def test_add_to_cart_with_exact_stock(self, client, sample_product):
        """Test adding exact available stock to cart."""
        # Create product
        create_response = client.post("/products", json=sample_product)
        product_id = create_response.json()["id"]

        # Add exact stock amount to cart
        cart_item = {"product_id": product_id, "quantity": sample_product["stock"]}
        response = client.post("/cart/items", json=cart_item)
        assert response.status_code == 201
        assert response.json()["quantity"] == sample_product["stock"]

    def test_checkout_updates_stock_correctly(self, client, sample_product):
        """Test that checkout correctly updates product stock."""
        # Create product
        create_response = client.post("/products", json=sample_product)
        product_id = create_response.json()["id"]
        initial_stock = sample_product["stock"]

        # Add to cart
        quantity = 3
        cart_item = {"product_id": product_id, "quantity": quantity}
        client.post("/cart/items", json=cart_item)

        # Checkout
        client.post("/checkout")

        # Verify stock updated
        product_response = client.get(f"/products/{product_id}")
        assert product_response.json()["stock"] == initial_stock - quantity

    def test_multiple_items_in_cart(self, client):
        """Test adding multiple different products to cart."""
        # Create multiple products
        product_ids = []
        for i in range(3):
            response = client.post("/products", json={
                "name": f"Product {i}",
                "price": 10.0 + i,
                "stock": 10
            })
            product_ids.append(response.json()["id"])

        # Add all to cart
        for product_id in product_ids:
            client.post("/cart/items", json={"product_id": product_id, "quantity": 2})

        # View cart
        cart_response = client.get("/cart")
        cart_data = cart_response.json()
        assert len(cart_data["items"]) == 3
        assert cart_data["total_items"] == 6

    def test_cart_calculates_subtotal_correctly(self, client):
        """Test that cart calculates subtotal correctly."""
        # Create products with different prices
        product1 = client.post("/products", json={
            "name": "Product 1",
            "price": 10.50,
            "stock": 10
        }).json()
        product2 = client.post("/products", json={
            "name": "Product 2",
            "price": 25.75,
            "stock": 10
        }).json()

        # Add to cart
        client.post("/cart/items", json={"product_id": product1["id"], "quantity": 2})
        client.post("/cart/items", json={"product_id": product2["id"], "quantity": 3})

        # Check subtotal
        cart_response = client.get("/cart")
        expected_subtotal = (10.50 * 2) + (25.75 * 3)
        assert cart_response.json()["subtotal"] == expected_subtotal


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
