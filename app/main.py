"""Main FastAPI application."""
import logging
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List

from app.database import get_db, init_db
from app.models import Product, CartItem, Order
from app.schemas import (
    ProductCreate,
    ProductResponse,
    CartItemCreate,
    CartItemResponse,
    CartResponse,
    CheckoutResponse,
    ErrorResponse
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="E-Commerce API",
    description="A simple e-commerce API with product, cart, and checkout functionality",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    try:
        init_db()
        logger.info("Application started successfully")
    except Exception as e:
        logger.error(f"Error during startup: {e}")
        raise


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Internal server error"}
    )


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": "Welcome to E-Commerce API",
        "docs": "/docs",
        "version": "1.0.0"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


# Product Endpoints
@app.post(
    "/products",
    response_model=ProductResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Products"]
)
async def create_product(
    product: ProductCreate,
    db: Session = Depends(get_db)
):
    """Create a new product."""
    try:
        logger.info(f"Creating product: {product.name}")
        db_product = Product(**product.model_dump())
        db.add(db_product)
        db.commit()
        db.refresh(db_product)
        logger.info(f"Product created successfully: ID {db_product.id}")
        return db_product
    except Exception as e:
        logger.error(f"Error creating product: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error creating product"
        )


@app.get(
    "/products",
    response_model=List[ProductResponse],
    tags=["Products"]
)
async def list_products(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all products with pagination."""
    try:
        logger.info(f"Fetching products: skip={skip}, limit={limit}")
        products = db.query(Product).offset(skip).limit(limit).all()
        logger.info(f"Retrieved {len(products)} products")
        return products
    except Exception as e:
        logger.error(f"Error fetching products: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error fetching products"
        )


@app.get(
    "/products/{product_id}",
    response_model=ProductResponse,
    tags=["Products"]
)
async def get_product(
    product_id: int,
    db: Session = Depends(get_db)
):
    """Get a product by ID."""
    try:
        logger.info(f"Fetching product with ID: {product_id}")
        product = db.query(Product).filter(Product.id == product_id).first()
        if not product:
            logger.warning(f"Product not found: ID {product_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product with ID {product_id} not found"
            )
        logger.info(f"Product retrieved: {product.name}")
        return product
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching product: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error fetching product"
        )


# Cart Endpoints
@app.post(
    "/cart/items",
    response_model=CartItemResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Cart"]
)
async def add_to_cart(
    cart_item: CartItemCreate,
    db: Session = Depends(get_db)
):
    """Add an item to the cart."""
    try:
        logger.info(f"Adding item to cart: product_id={cart_item.product_id}, quantity={cart_item.quantity}")
        
        # Check if product exists
        product = db.query(Product).filter(Product.id == cart_item.product_id).first()
        if not product:
            logger.warning(f"Product not found: ID {cart_item.product_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Product with ID {cart_item.product_id} not found"
            )
        
        # Check stock availability
        if product.stock < cart_item.quantity:
            logger.warning(f"Insufficient stock for product ID {cart_item.product_id}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Insufficient stock. Available: {product.stock}"
            )
        
        # Check if item already in cart
        existing_item = db.query(CartItem).filter(
            CartItem.product_id == cart_item.product_id
        ).first()
        
        if existing_item:
            # Update quantity
            existing_item.quantity += cart_item.quantity
            db.commit()
            db.refresh(existing_item)
            logger.info(f"Updated cart item: ID {existing_item.id}")
            return existing_item
        else:
            # Create new cart item
            db_cart_item = CartItem(**cart_item.model_dump())
            db.add(db_cart_item)
            db.commit()
            db.refresh(db_cart_item)
            logger.info(f"Cart item created: ID {db_cart_item.id}")
            return db_cart_item
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding to cart: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error adding item to cart"
        )


@app.get(
    "/cart",
    response_model=CartResponse,
    tags=["Cart"]
)
async def view_cart(db: Session = Depends(get_db)):
    """View all items in the cart."""
    try:
        logger.info("Fetching cart items")
        cart_items = db.query(CartItem).all()
        
        # Calculate totals
        total_items = sum(item.quantity for item in cart_items)
        subtotal = sum(item.quantity * item.product.price for item in cart_items)
        
        logger.info(f"Cart retrieved: {len(cart_items)} unique items, {total_items} total items")
        
        return {
            "items": cart_items,
            "total_items": total_items,
            "subtotal": subtotal
        }
    except Exception as e:
        logger.error(f"Error fetching cart: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error fetching cart"
        )


# Checkout Endpoint
@app.post(
    "/checkout",
    response_model=CheckoutResponse,
    tags=["Checkout"]
)
async def checkout(db: Session = Depends(get_db)):
    """Process checkout and create an order."""
    try:
        logger.info("Processing checkout")
        
        # Get all cart items
        cart_items = db.query(CartItem).all()
        
        if not cart_items:
            logger.warning("Checkout attempted with empty cart")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cart is empty"
            )
        
        # Calculate total and validate stock
        total_amount = 0
        for item in cart_items:
            product = item.product
            if product.stock < item.quantity:
                logger.warning(f"Insufficient stock during checkout for product ID {product.id}")
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Insufficient stock for {product.name}. Available: {product.stock}"
                )
            total_amount += item.quantity * product.price
        
        # Create order
        order = Order(total_amount=total_amount, status="completed")
        db.add(order)
        
        # Update product stock
        for item in cart_items:
            product = item.product
            product.stock -= item.quantity
            logger.info(f"Updated stock for product ID {product.id}: {product.stock}")
        
        # Clear cart
        for item in cart_items:
            db.delete(item)
        
        db.commit()
        db.refresh(order)
        
        logger.info(f"Checkout completed: Order ID {order.id}, Total: ${total_amount:.2f}")
        
        return {
            "order_id": order.id,
            "total_amount": total_amount,
            "status": order.status,
            "message": "Order placed successfully"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error during checkout: {e}")
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Error processing checkout"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


