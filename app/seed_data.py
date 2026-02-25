"""Seed data script to populate the database with sample products."""
import logging
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models import Base, Product

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Sample products with images
SAMPLE_PRODUCTS = [
    {
        "name": "Laptop",
        "description": "High-performance laptop with 16GB RAM and 512GB SSD",
        "price": 999.99,
        "stock": 10,
        "image_url": "https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=400"
    },
    {
        "name": "Wireless Mouse",
        "description": "Ergonomic wireless mouse with USB receiver",
        "price": 29.99,
        "stock": 50,
        "image_url": "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=400"
    },
    {
        "name": "Mechanical Keyboard",
        "description": "RGB mechanical keyboard with blue switches",
        "price": 89.99,
        "stock": 25,
        "image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400"
    },
    {
        "name": "USB-C Hub",
        "description": "7-in-1 USB-C hub with HDMI and ethernet",
        "price": 49.99,
        "stock": 30,
        "image_url": "https://images.unsplash.com/photo-1625948515291-69613efd103f?w=400"
    },
    {
        "name": "Wireless Headphones",
        "description": "Noise-cancelling Bluetooth headphones with 30-hour battery",
        "price": 199.99,
        "stock": 15,
        "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=400"
    },
    {
        "name": "4K Monitor",
        "description": "27-inch 4K UHD monitor with HDR support",
        "price": 399.99,
        "stock": 8,
        "image_url": "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?w=400"
    },
    {
        "name": "Webcam",
        "description": "1080p HD webcam with built-in microphone",
        "price": 79.99,
        "stock": 20,
        "image_url": "https://images.unsplash.com/photo-1587825140708-dfaf72ae4b04?w=400"
    },
    {
        "name": "External SSD",
        "description": "1TB portable SSD with USB 3.2 Gen 2",
        "price": 129.99,
        "stock": 35,
        "image_url": "https://images.unsplash.com/photo-1531492746076-161ca9bcad58?w=400"
    },
    {
        "name": "Desk Lamp",
        "description": "LED desk lamp with adjustable brightness and color temperature",
        "price": 45.99,
        "stock": 40,
        "image_url": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=400"
    },
    {
        "name": "Phone Stand",
        "description": "Adjustable aluminum phone and tablet stand",
        "price": 24.99,
        "stock": 60,
        "image_url": "https://images.unsplash.com/photo-1600087626014-e652e18bbff2?w=400"
    },
    {
        "name": "Wireless Charger",
        "description": "Fast wireless charging pad for Qi-enabled devices",
        "price": 34.99,
        "stock": 45,
        "image_url": "https://images.unsplash.com/photo-1591337676887-a217a6970a8a?w=400"
    },
    {
        "name": "USB Cable Pack",
        "description": "3-pack USB-C to USB-A cables (6ft each)",
        "price": 19.99,
        "stock": 100,
        "image_url": "https://images.unsplash.com/photo-1625281726291-60b0f7a0f32e?w=400"
    },
    {
        "name": "Laptop Stand",
        "description": "Ergonomic aluminum laptop stand with cooling",
        "price": 54.99,
        "stock": 22,
        "image_url": "https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=400"
    },
    {
        "name": "Bluetooth Speaker",
        "description": "Portable waterproof Bluetooth speaker with 12-hour battery",
        "price": 69.99,
        "stock": 18,
        "image_url": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=400"
    },
    {
        "name": "Gaming Mouse Pad",
        "description": "Extended RGB gaming mouse pad (31.5 x 11.8 inches)",
        "price": 29.99,
        "stock": 55,
        "image_url": "https://images.unsplash.com/photo-1625948515291-69613efd103f?w=400"
    },
    {
        "name": "Webcam Cover",
        "description": "Privacy webcam cover slider - 6 pack",
        "price": 9.99,
        "stock": 150,
        "image_url": "https://images.unsplash.com/photo-1587825140708-dfaf72ae4b04?w=400"
    },
    {
        "name": "Cable Management Box",
        "description": "Large cable organizer box with cord management",
        "price": 22.99,
        "stock": 38,
        "image_url": "https://images.unsplash.com/photo-1609081219090-a6d81d3085bf?w=400"
    },
    {
        "name": "Screen Cleaning Kit",
        "description": "Professional screen cleaning kit for monitors and laptops",
        "price": 14.99,
        "stock": 75,
        "image_url": "https://images.unsplash.com/photo-1563453392212-326f5e854473?w=400"
    },
    {
        "name": "Ergonomic Wrist Rest",
        "description": "Memory foam keyboard and mouse wrist rest set",
        "price": 18.99,
        "stock": 42,
        "image_url": "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=400"
    },
    {
        "name": "HDMI Cable",
        "description": "Premium 4K HDMI 2.1 cable - 10ft",
        "price": 16.99,
        "stock": 90,
        "image_url": "https://images.unsplash.com/photo-1591370874773-6702e8f12fd8?w=400"
    }
]


def init_db():
    """Initialize database and create tables."""
    logger.info("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    logger.info("Database tables created successfully")


def seed_products(db: Session):
    """Seed the database with sample products."""
    # Check if products already exist
    existing_count = db.query(Product).count()
    if existing_count > 0:
        logger.info(f"Database already contains {existing_count} products. Skipping seed.")
        return

    logger.info("Seeding database with sample products...")
    for product_data in SAMPLE_PRODUCTS:
        product = Product(**product_data)
        db.add(product)
    
    db.commit()
    logger.info(f"Successfully added {len(SAMPLE_PRODUCTS)} products to the database")


def main():
    """Main function to initialize and seed the database."""
    try:
        # Initialize database
        init_db()
        
        # Create database session
        db = SessionLocal()
        try:
            # Seed products
            seed_products(db)
        finally:
            db.close()
        
        logger.info("Database initialization completed successfully")
    except Exception as e:
        logger.error(f"Error during database initialization: {e}")
        raise


if __name__ == "__main__":
    main()


