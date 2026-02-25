import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function Cart() {
  const [cart, setCart] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');

  useEffect(() => {
    fetchCart();
  }, []);

  const fetchCart = async () => {
    try {
      const response = await axios.get(`${API_URL}/cart`);
      setCart(response.data.items || []);
    } catch (error) {
      showMessage('Error fetching cart: ' + error.message, 'error');
    }
  };

  const updateCartItem = async (productId, quantity) => {
    setLoading(true);
    try {
      await axios.post(`${API_URL}/cart/items`, {
        product_id: productId,
        quantity: quantity
      });
      showMessage('Cart updated!', 'success');
      fetchCart();
    } catch (error) {
      showMessage('Error updating cart: ' + error.message, 'error');
    }
    setLoading(false);
  };

  const removeFromCart = async (productId) => {
    setLoading(true);
    try {
      await axios.post(`${API_URL}/cart/items`, {
        product_id: productId,
        quantity: 0
      });
      showMessage('Item removed from cart!', 'success');
      fetchCart();
    } catch (error) {
      showMessage('Error removing item: ' + error.message, 'error');
    }
    setLoading(false);
  };

  const checkout = async () => {
    setLoading(true);
    try {
      const response = await axios.post(`${API_URL}/checkout`);
      showMessage(`Order placed! Total: $${response.data.total}`, 'success');
      fetchCart();
    } catch (error) {
      showMessage('Error during checkout: ' + error.message, 'error');
    }
    setLoading(false);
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
        <Link to="/" className="cart-link">
          <div className="cart-summary">
            <span>← Back to Products</span>
          </div>
        </Link>
      </header>

      {message && (
        <div className={`message ${message.type}`}>
          {message.text}
        </div>
      )}

      <div className="cart-page">
        <h2>Shopping Cart</h2>
        
        {cart.length === 0 ? (
          <div className="empty-cart">
            <p>Your cart is empty</p>
            <Link to="/" className="btn btn-primary">Continue Shopping</Link>
          </div>
        ) : (
          <>
            <div className="cart-items">
              {cart.map(item => (
                <div key={item.product.id} className="cart-item">
                  {item.product.image_url && (
                    <img
                      src={item.product.image_url}
                      alt={item.product.name}
                      className="cart-item-image"
                    />
                  )}
                  <div className="cart-item-details">
                    <h3>{item.product.name}</h3>
                    <p className="cart-item-price">${item.product.price} each</p>
                  </div>
                  <div className="cart-item-actions">
                    <div className="quantity-controls">
                      <button
                        onClick={() => updateCartItem(item.product.id, item.quantity - 1)}
                        disabled={loading || item.quantity <= 1}
                        className="btn-quantity"
                      >
                        -
                      </button>
                      <span className="quantity-display">{item.quantity}</span>
                      <button
                        onClick={() => updateCartItem(item.product.id, item.quantity + 1)}
                        disabled={loading || item.quantity >= item.product.stock}
                        className="btn-quantity"
                      >
                        +
                      </button>
                    </div>
                    <p className="cart-item-subtotal">
                      ${(item.quantity * item.product.price).toFixed(2)}
                    </p>
                    <button
                      className="btn btn-danger"
                      onClick={() => removeFromCart(item.product.id)}
                      disabled={loading}
                    >
                      Remove
                    </button>
                  </div>
                </div>
              ))}
            </div>

            <div className="cart-summary-section">
              <div className="cart-total">
                <h3>Order Summary</h3>
                <div className="summary-row">
                  <span>Items ({getTotalItems()}):</span>
                  <span>${getTotalPrice()}</span>
                </div>
                <div className="summary-row total">
                  <span>Total:</span>
                  <span>${getTotalPrice()}</span>
                </div>
              </div>
              <button
                className="btn btn-success btn-checkout"
                onClick={checkout}
                disabled={loading || cart.length === 0}
              >
                {loading ? 'Processing...' : 'Proceed to Checkout'}
              </button>
              <Link to="/" className="btn btn-secondary">Continue Shopping</Link>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

export default Cart;

// Made with Bob
