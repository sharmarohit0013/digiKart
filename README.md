# E-Commerce Application

A full-stack e-commerce application with a FastAPI backend and React frontend, featuring product management, shopping cart functionality, and checkout capabilities.

## Features

### Backend (FastAPI)
- ✅ **Product Management**: Create, list, and retrieve products
- 🛒 **Shopping Cart**: Add items to cart with quantity management
- 💳 **Checkout Process**: Complete orders with automatic stock updates
- 🗄️ **SQLite Database**: Lightweight database with SQLAlchemy ORM
- 📝 **Comprehensive Logging**: Detailed logging for debugging and monitoring
- 🛡️ **Error Handling**: Robust error handling with meaningful messages
- 📚 **API Documentation**: Auto-generated OpenAPI/Swagger documentation
- 🔒 **CORS Support**: Configured for frontend integration
- ✅ **Unit Tests**: Comprehensive test suite with pytest

### Frontend (React)
- 🎨 **Modern UI**: Clean and responsive design
- 📱 **Mobile Friendly**: Responsive layout for all devices
- 🛍️ **Product Catalog**: Browse and view products
- 🛒 **Shopping Cart**: Real-time cart management
- 💰 **Checkout**: Simple checkout process
- ⚡ **Real-time Updates**: Instant feedback on actions
- 🎯 **Admin Features**: Add new products directly from UI

### Infrastructure
- 🐳 **Docker Support**: Multi-container setup with Docker Compose
- 🔄 **Hot Reload**: Development mode with live updates
- 🚀 **Production Ready**: Optimized builds and deployment

## Technology Stack

### Backend
- **Framework**: FastAPI 0.115.0
- **Database**: SQLite with SQLAlchemy 2.0.36
- **Validation**: Pydantic 2.10.3
- **Server**: Uvicorn 0.32.1
- **Testing**: pytest 8.3.4

### Frontend
- **Framework**: React 18.2.0
- **HTTP Client**: Axios 1.6.0
- **Build Tool**: React Scripts 5.0.1
- **Web Server**: Nginx (Alpine)

### Infrastructure
- **Containerization**: Docker & Docker Compose
- **Reverse Proxy**: Nginx

## Project Structure

```
ecommerce/
├── app/                     # Backend application
│   ├── __init__.py          # Application package
│   ├── main.py              # FastAPI application and endpoints
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   └── schemas.py           # Pydantic schemas
├── frontend/                # Frontend application
│   ├── public/              # Static files
│   │   └── index.html       # HTML template
│   ├── src/                 # React source code
│   │   ├── App.js           # Main React component
│   │   ├── App.css          # Application styles
│   │   ├── index.js         # React entry point
│   │   └── index.css        # Global styles
│   ├── Dockerfile           # Frontend Docker image
│   ├── nginx.conf           # Nginx configuration
│   ├── package.json         # Node dependencies
│   └── .dockerignore        # Docker ignore file
├── tests/                   # Backend tests
│   ├── __init__.py          # Tests package
│   └── test_main.py         # Unit tests
├── .dockerignore            # Docker ignore file
├── .gitignore               # Git ignore file
├── docker-compose.yml       # Multi-container configuration
├── Dockerfile               # Backend Docker image
├── pytest.ini               # Pytest configuration
├── requirements.txt         # Python dependencies
└── README.md                # This file
```

## Installation

### Prerequisites

- Docker and Docker Compose (recommended)
- OR:
  - Python 3.11 or higher
  - Node.js 18 or higher
  - npm or yarn

### Local Setup

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd ecommerce
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**:
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Access the API**:
   - API: http://localhost:8000
   - Interactive API docs (Swagger): http://localhost:8000/docs
   - Alternative API docs (ReDoc): http://localhost:8000/redoc

### Docker Setup (Recommended)

1. **Build and run both frontend and backend**:
   ```bash
   docker-compose up --build
   ```

2. **Access the application**:
   - **Frontend UI**: http://localhost:3000
   - **Backend API**: http://localhost:8000
   - **API Documentation**: http://localhost:8000/docs

3. **Stop the containers**:
   ```bash
   docker-compose down
   ```

### Manual Setup (Development)

#### Backend Setup

1. **Navigate to project root**:
   ```bash
   cd ecommerce
   ```

2. **Create virtual environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the backend**:
   ```bash
   uvicorn app.main:app --reload
   ```

5. **Backend will be available at**: http://localhost:8000

#### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Run the development server**:
   ```bash
   npm start
   ```

4. **Frontend will be available at**: http://localhost:3000

## API Endpoints

### Frontend Features

The React frontend provides:
- **Product Catalog**: View all available products
- **Add Products**: Admin interface to add new products
- **Shopping Cart**: Add items and view cart summary
- **Checkout**: Complete purchase with one click
- **Real-time Updates**: Instant feedback on all actions

### Backend API Endpoints

#### Root & Health
- `GET /` - Welcome message and API information
- `GET /health` - Health check endpoint

#### Products
- `POST /products` - Create a new product
- `GET /products` - List all products (with pagination)
- `GET /products/{product_id}` - Get a specific product by ID

#### Cart
- `POST /cart/items` - Add an item to the cart
- `GET /cart` - View all items in the cart with totals

#### Checkout
- `POST /checkout` - Process checkout and create an order

## API Usage Examples

### Create a Product

```bash
curl -X POST "http://localhost:8000/products" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Laptop",
    "description": "High-performance laptop",
    "price": 999.99,
    "stock": 10
  }'
```

**Response**:
```json
{
  "id": 1,
  "name": "Laptop",
  "description": "High-performance laptop",
  "price": 999.99,
  "stock": 10,
  "created_at": "2024-01-01T12:00:00"
}
```

### List Products

```bash
curl -X GET "http://localhost:8000/products"
```

**Response**:
```json
[
  {
    "id": 1,
    "name": "Laptop",
    "description": "High-performance laptop",
    "price": 999.99,
    "stock": 10,
    "created_at": "2024-01-01T12:00:00"
  }
]
```

### Get Product by ID

```bash
curl -X GET "http://localhost:8000/products/1"
```

### Add Item to Cart

```bash
curl -X POST "http://localhost:8000/cart/items" \
  -H "Content-Type: application/json" \
  -d '{
    "product_id": 1,
    "quantity": 2
  }'
```

**Response**:
```json
{
  "id": 1,
  "product_id": 1,
  "quantity": 2,
  "product": {
    "id": 1,
    "name": "Laptop",
    "description": "High-performance laptop",
    "price": 999.99,
    "stock": 10,
    "created_at": "2024-01-01T12:00:00"
  },
  "created_at": "2024-01-01T12:05:00"
}
```

### View Cart

```bash
curl -X GET "http://localhost:8000/cart"
```

**Response**:
```json
{
  "items": [
    {
      "id": 1,
      "product_id": 1,
      "quantity": 2,
      "product": {
        "id": 1,
        "name": "Laptop",
        "description": "High-performance laptop",
        "price": 999.99,
        "stock": 10,
        "created_at": "2024-01-01T12:00:00"
      },
      "created_at": "2024-01-01T12:05:00"
    }
  ],
  "total_items": 2,
  "subtotal": 1999.98
}
```

### Checkout

```bash
curl -X POST "http://localhost:8000/checkout"
```

**Response**:
```json
{
  "order_id": 1,
  "total_amount": 1999.98,
  "status": "completed",
  "message": "Order placed successfully"
}
```

## Running Tests

### Backend Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app tests/

# Run specific test file
pytest tests/test_main.py -v

# Run specific test class
pytest tests/test_main.py::TestProducts -v
```

### Frontend Tests

```bash
cd frontend
npm test
```

## Database

The application uses SQLite as the database, which creates a file named `ecommerce.db` in the project root directory. The database schema includes:

### Tables

1. **products**
   - `id`: Primary key
   - `name`: Product name
   - `description`: Product description
   - `price`: Product price
   - `stock`: Available quantity
   - `created_at`: Creation timestamp

2. **cart_items**
   - `id`: Primary key
   - `product_id`: Foreign key to products
   - `quantity`: Item quantity
   - `created_at`: Creation timestamp

3. **orders**
   - `id`: Primary key
   - `total_amount`: Order total
   - `status`: Order status
   - `created_at`: Creation timestamp

## Logging

The application includes comprehensive logging:

- **INFO**: Normal operations (product creation, cart updates, checkout)
- **WARNING**: Potential issues (product not found, insufficient stock)
- **ERROR**: Errors and exceptions

Logs are output to the console with timestamps and log levels.

## Error Handling

The API provides meaningful error responses:

- `400 Bad Request`: Invalid input or business logic errors
- `404 Not Found`: Resource not found
- `422 Unprocessable Entity`: Validation errors
- `500 Internal Server Error`: Server errors

Example error response:
```json
{
  "detail": "Product with ID 999 not found"
}
```

## Development

### Adding New Features

1. Define models in `app/models.py`
2. Create Pydantic schemas in `app/schemas.py`
3. Implement endpoints in `app/main.py`
4. Write tests in `tests/test_main.py`

### Code Style

The project follows Python best practices:
- Type hints for better code clarity
- Docstrings for functions and classes
- Meaningful variable and function names
- Separation of concerns (models, schemas, endpoints)

## Production Considerations

For production deployment, consider:

1. **Database**: Replace SQLite with PostgreSQL or MySQL
2. **Environment Variables**: Use environment variables for configuration
3. **Authentication**: Add JWT or OAuth2 authentication
4. **Rate Limiting**: Implement rate limiting for API endpoints
5. **CORS**: Configure CORS for frontend integration
6. **Monitoring**: Add application monitoring (e.g., Prometheus, Grafana)
7. **Logging**: Configure structured logging with log aggregation
8. **HTTPS**: Use HTTPS with proper SSL certificates
9. **Load Balancing**: Deploy behind a load balancer for scalability

## Troubleshooting

### Common Issues

1. **Port already in use**:
   ```bash
   # Change port in docker-compose.yml or when running uvicorn
   uvicorn app.main:app --port 8001
   ```

2. **Database locked error**:
   - Ensure only one instance is running
   - Delete `ecommerce.db` and restart

3. **Import errors**:
   - Ensure virtual environment is activated
   - Reinstall dependencies: `pip install -r requirements.txt`

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests for new features
5. Ensure all tests pass
6. Submit a pull request

## License

This project is open source and available under the MIT License.

## Support

For issues, questions, or contributions, please open an issue on the repository.

## Acknowledgments

Built with:
- [FastAPI](https://fastapi.tiangolo.com/) - Modern, fast web framework
- [SQLAlchemy](https://www.sqlalchemy.org/) - SQL toolkit and ORM
- [Pydantic](https://pydantic-docs.helpmanual.io/) - Data validation
- [Uvicorn](https://www.uvicorn.org/) - ASGI server

---

**Version**: 1.0.0  
**Last Updated**: 2024