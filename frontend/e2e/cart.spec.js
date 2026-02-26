const { test, expect } = require('@playwright/test');

test.describe('Cart Page', () => {
  test.beforeEach(async ({ page }) => {
    // Start at products page
    await page.goto('/');
  });

  test('should display empty cart message when cart is empty', async ({ page }) => {
    // Navigate to cart
    await page.goto('/cart');
    
    // Check for empty cart message
    await expect(page.locator('.empty-cart')).toBeVisible();
    await expect(page.locator('.empty-cart p')).toContainText('Your cart is empty');
    
    // Check continue shopping button
    await expect(page.locator('a:has-text("Continue Shopping")')).toBeVisible();
  });

  test('should display cart items after adding products', async ({ page }) => {
    // Wait for products to load
    await page.waitForSelector('.product-card', { timeout: 10000 });
    
    // Add first product to cart
    const firstProduct = page.locator('.product-card').first();
    await firstProduct.locator('button:has-text("Add to Cart")').click();
    
    // Wait for success message
    await expect(page.locator('.message.success')).toBeVisible();
    
    // Navigate to cart
    await page.goto('/cart');
    
    // Verify cart has items
    await expect(page.locator('.cart-items')).toBeVisible();
    await expect(page.locator('.cart-item')).toHaveCount(1);
  });

  test('should display cart header correctly', async ({ page }) => {
    await page.goto('/cart');
    
    // Check header elements
    await expect(page.locator('h1')).toContainText('DigiKart');
    await expect(page.locator('.slogan')).toContainText('The Digital Way to Shop Smarter');
    
    // Check back to products link
    await expect(page.locator('a:has-text("Back to Products")')).toBeVisible();
  });

  test('should navigate back to products page', async ({ page }) => {
    await page.goto('/cart');
    
    // Click back to products
    await page.click('a:has-text("Back to Products")');
    
    // Verify navigation
    await expect(page).toHaveURL('/');
    await expect(page.locator('.products-section')).toBeVisible();
  });

  test('should increase item quantity in cart', async ({ page }) => {
    // Add product to cart first
    await page.waitForSelector('.product-card', { timeout: 10000 });
    const firstProduct = page.locator('.product-card').first();
    await firstProduct.locator('button:has-text("Add to Cart")').click();
    await page.waitForTimeout(1000);
    
    // Navigate to cart
    await page.goto('/cart');
    
    // Get initial quantity
    const quantityDisplay = page.locator('.quantity-display').first();
    const initialQuantity = await quantityDisplay.textContent();
    
    // Click increase button
    await page.locator('.btn-quantity:has-text("+")').first().click();
    
    // Wait for update
    await page.waitForTimeout(1000);
    
    // Verify quantity increased
    const newQuantity = await quantityDisplay.textContent();
    expect(parseInt(newQuantity)).toBeGreaterThan(parseInt(initialQuantity));
  });

  test('should decrease item quantity in cart', async ({ page }) => {
    // Add product to cart with quantity 2
    await page.waitForSelector('.product-card', { timeout: 10000 });
    const firstProduct = page.locator('.product-card').first();
    await firstProduct.locator('input[type="number"]').fill('2');
    await firstProduct.locator('button:has-text("Add to Cart")').click();
    await page.waitForTimeout(1000);
    
    // Navigate to cart
    await page.goto('/cart');
    
    // Get initial quantity
    const quantityDisplay = page.locator('.quantity-display').first();
    const initialQuantity = await quantityDisplay.textContent();
    
    // Click decrease button
    await page.locator('.btn-quantity:has-text("-")').first().click();
    
    // Wait for update
    await page.waitForTimeout(1000);
    
    // Verify quantity decreased
    const newQuantity = await quantityDisplay.textContent();
    expect(parseInt(newQuantity)).toBeLessThan(parseInt(initialQuantity));
  });

  test('should remove item from cart', async ({ page }) => {
    // Add product to cart
    await page.waitForSelector('.product-card', { timeout: 10000 });
    const firstProduct = page.locator('.product-card').first();
    await firstProduct.locator('button:has-text("Add to Cart")').click();
    await page.waitForTimeout(1000);
    
    // Navigate to cart
    await page.goto('/cart');
    
    // Verify item exists
    await expect(page.locator('.cart-item')).toHaveCount(1);
    
    // Click remove button
    await page.locator('button:has-text("Remove")').first().click();
    
    // Wait for removal
    await page.waitForTimeout(1000);
    
    // Verify empty cart
    await expect(page.locator('.empty-cart')).toBeVisible();
  });

  test('should display order summary correctly', async ({ page }) => {
    // Add product to cart
    await page.waitForSelector('.product-card', { timeout: 10000 });
    const firstProduct = page.locator('.product-card').first();
    await firstProduct.locator('button:has-text("Add to Cart")').click();
    await page.waitForTimeout(1000);
    
    // Navigate to cart
    await page.goto('/cart');
    
    // Check order summary section
    await expect(page.locator('.cart-summary-section')).toBeVisible();
    await expect(page.locator('.cart-total h3')).toContainText('Order Summary');
    
    // Check summary rows
    await expect(page.locator('.summary-row')).toHaveCount(2); // Items and Total
  });

  test('should complete checkout successfully', async ({ page }) => {
    // Add product to cart
    await page.waitForSelector('.product-card', { timeout: 10000 });
    const firstProduct = page.locator('.product-card').first();
    await firstProduct.locator('button:has-text("Add to Cart")').click();
    await page.waitForTimeout(1000);
    
    // Navigate to cart
    await page.goto('/cart');
    
    // Click checkout button
    await page.locator('button:has-text("Proceed to Checkout")').click();
    
    // Wait for success message
    await expect(page.locator('.message.success')).toContainText('Order placed');
    
    // Verify cart is empty after checkout
    await page.waitForTimeout(1000);
    await expect(page.locator('.empty-cart')).toBeVisible();
  });

  test('should disable checkout button when cart is empty', async ({ page }) => {
    await page.goto('/cart');
    
    // Verify checkout button doesn't exist for empty cart
    await expect(page.locator('button:has-text("Proceed to Checkout")')).not.toBeVisible();
  });

  test('should display cart item details correctly', async ({ page }) => {
    // Add product to cart
    await page.waitForSelector('.product-card', { timeout: 10000 });
    const firstProduct = page.locator('.product-card').first();
    await firstProduct.locator('button:has-text("Add to Cart")').click();
    await page.waitForTimeout(1000);
    
    // Navigate to cart
    await page.goto('/cart');
    
    const cartItem = page.locator('.cart-item').first();
    
    // Check cart item has required elements
    await expect(cartItem.locator('h3')).toBeVisible(); // Product name
    await expect(cartItem.locator('.cart-item-price')).toBeVisible(); // Price
    await expect(cartItem.locator('.quantity-controls')).toBeVisible(); // Quantity controls
    await expect(cartItem.locator('.cart-item-subtotal')).toBeVisible(); // Subtotal
    await expect(cartItem.locator('button:has-text("Remove")')).toBeVisible(); // Remove button
  });

  test('should update total price when quantity changes', async ({ page }) => {
    // Add product to cart
    await page.waitForSelector('.product-card', { timeout: 10000 });
    const firstProduct = page.locator('.product-card').first();
    await firstProduct.locator('button:has-text("Add to Cart")').click();
    await page.waitForTimeout(1000);
    
    // Navigate to cart
    await page.goto('/cart');
    
    // Get initial total
    const totalElement = page.locator('.summary-row.total span').last();
    const initialTotal = await totalElement.textContent();
    
    // Increase quantity
    await page.locator('.btn-quantity:has-text("+")').first().click();
    await page.waitForTimeout(1000);
    
    // Get new total
    const newTotal = await totalElement.textContent();
    
    // Verify total changed
    expect(newTotal).not.toBe(initialTotal);
  });
});

// Made with Bob
