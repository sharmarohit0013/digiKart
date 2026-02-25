import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function Products() {
  const [products, setProducts] = useState([]);
  const [cart, setCart] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');
  const [showAddProduct, setShowAddProduct] = useState(false);
  const [quantities, setQuantities] = useState({});
  const [newProduct, setNewProduct] = useState({
    name: '',
    description: '',
    price: '',
    stock: '',
    image_url: ''
  });

  useEffect(() => {
    fetchProducts();
    fetchCart();
  }, []);

  const fetchProducts = async () => {
    try {
      const response = await axios.get(`${API_URL}/products`);
      setProducts(response.data);
    } catch (error) {
      showMessage('Error fetching products: ' + error.message, 'error');
    }
  };

  const fetchCart = async () => {
    try {
      const response = await axios.get(`${API_URL}/cart`);
      setCart(response.data.items || []);
    } catch (error) {
      console.error('Error fetching cart:', error);
    }
  };

  const addProduct = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      await axios.post(`${API_URL}/products`, {
        name: newProduct.name,
        description: newProduct.description,
        price: parseFloat(newProduct.price),
        stock: parseInt(newProduct.stock),
        image_url: newProduct.image_url || null
      });
      showMessage('Product added successfully!', 'success');
      setNewProduct({ name: '', description: '', price: '', stock: '', image_url: '' });
      setShowAddProduct(false);
      fetchProducts();
    } catch (error) {
      showMessage('Error adding product: ' + error.message, 'error');
    }
    setLoading(false);
  };

  const addToCart = async (productId, quantity = 1) => {
    setLoading(true);
    try {
      await axios.post(`${API_URL}/cart/items`, {
        product_id: productId,
        quantity: quantity
      });
      showMessage(`Added ${quantity} item(s) to cart!`, 'success');
      setQuantities({ ...quantities, [productId]: 1 });
      fetchCart();
      fetchProducts();
    } catch (error) {
      showMessage('Error adding to cart: ' + error.message, 'error');
    }
    setLoading(false);
  };

  const updateQuantity = (productId, value) => {
    const qty = parseInt(value) || 1;
    setQuantities({ ...quantities, [productId]: qty });
  };

  const getQuantity = (productId) => {
    return quantities[productId] || 1;
  };

  const showMessage = (msg, type) => {
    setMessage({ text: msg, type });
    setTimeout(() => setMessage(''), 3000);
  };

  const getTotalItems = () => {
    return cart.reduce((sum, item) => sum + item.quantity, 0);
  };

  const getTotalPrice = () => {
    return cart.reduce((sum, item) => sum + (item.quantity * item.product.price), 0).toFixed(2);
  };

  return (
    <div className="App">
      <header className="header">
        <Link to="/" style={{ textDecoration: 'none', color: 'inherit' }}>
          <h1>
            <span className="brand-name">🛒 Digi<span className="brand-box">Kart</span></span>
            <span className="slogan">The Digital Way to Shop Smarter</span>
          </h1>
        </Link>
        <Link to="/cart" className="cart-link">
          <div className="cart-summary">
            <span>Cart: {getTotalItems()} items</span>
            <span>${getTotalPrice()}</span>
          </div>
        </Link>
      </header>

      {message && (
        <div className={`message ${message.type}`}>
          {message.text}
        </div>
      )}

      <div className="products-container">
        <div className="products-section">
          <div className="section-header">
            <h2>Products</h2>
            <button
              className="btn btn-primary"
              onClick={() => setShowAddProduct(!showAddProduct)}
            >
              {showAddProduct ? 'Cancel' : '+ Add New Product'}
            </button>
          </div>

          {showAddProduct && (
            <form className="add-product-form" onSubmit={addProduct}>
              <input
                type="text"
                placeholder="Product Name"
                value={newProduct.name}
                onChange={(e) => setNewProduct({...newProduct, name: e.target.value})}
                required
              />
              <input
                type="text"
                placeholder="Description"
                value={newProduct.description}
                onChange={(e) => setNewProduct({...newProduct, description: e.target.value})}
              />
              <input
                type="number"
                step="0.01"
                placeholder="Price"
                value={newProduct.price}
                onChange={(e) => setNewProduct({...newProduct, price: e.target.value})}
                required
              />
              <input
                type="number"
                placeholder="Stock"
                value={newProduct.stock}
                onChange={(e) => setNewProduct({...newProduct, stock: e.target.value})}
                required
              />
              <input
                type="text"
                placeholder="Image URL (optional)"
                value={newProduct.image_url}
                onChange={(e) => setNewProduct({...newProduct, image_url: e.target.value})}
              />
              <button type="submit" className="btn btn-success" disabled={loading}>
                {loading ? 'Adding...' : 'Add Product'}
              </button>
            </form>
          )}

          <div className="products-grid">
            {products.map(product => (
              <div key={product.id} className="product-card">
                {product.image_url && (
                  <img
                    src={product.image_url}
                    alt={product.name}
                    className="product-image"
                  />
                )}
                <h3>{product.name}</h3>
                <p className="description">{product.description}</p>
                <div className="product-footer">
                  <span className="price">${product.price}</span>
                  <span className="stock">Stock: {product.stock}</span>
                </div>
                <div className="product-actions">
                  <div className="quantity-selector">
                    <label>Qty:</label>
                    <input
                      type="number"
                      min="1"
                      max={product.stock}
                      value={getQuantity(product.id)}
                      onChange={(e) => updateQuantity(product.id, e.target.value)}
                      disabled={product.stock === 0}
                    />
                  </div>
                  <button
                    className="btn btn-primary"
                    onClick={() => addToCart(product.id, getQuantity(product.id))}
                    disabled={loading || product.stock === 0}
                  >
                    {product.stock === 0 ? 'Out of Stock' : 'Add to Cart'}
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

export default Products;

// Made with Bob
