const { test, expect } = require('@playwright/test');

test.describe('Products Page', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
  });

  test('should display the products page with header', async ({ page }) => {
    // Check header elements
    await expect(page.locator('h1')).toContainText('DigiKart');
    await expect(page.locator('.slogan')).toContainText('The Digital Way to Shop Smarter');
    
    // Check cart link is present
    await expect(page.locator('.cart-link')).toBeVisible();
  });

  test('should display products grid', async ({ page }) => {
    // Wait for products to load
    await page.waitForSelector('.products-grid', { timeout: 10000 });
    
    // Check if products section exists
    await expect(page.locator('.products-section h2')).toContainText('Products');
    
    // Check if at least one product card exists (assuming seed data)
    const productCards = page.locator('.product-card');
    await expect(productCards.first()).toBeVisible();
  });

  test('should show add product form when button is clicked', async ({ page }) => {
    // Click add product button
    await page.click('button:has-text("Add New Product")');
    
    // Check if form is visible
    await expect(page.locator('.add-product-form')).toBeVisible();
    
    // Check form fields
    await expect(page.locator('input[placeholder="Product Name"]')).toBeVisible();
    await expect(page.locator('input[placeholder="Description"]')).toBeVisible();
    await expect(page.locator('input[placeholder="Price"]')).toBeVisible();
    await expect(page.locator('input[placeholder="Stock"]')).toBeVisible();
  });

  test('should add a new product successfully', async ({ page }) => {
    // Click add product button
    await page.click('button:has-text("Add New Product")');
    
    // Fill in product details
    await page.fill('input[placeholder="Product Name"]', 'Test Product E2E');
    await page.fill('input[placeholder="Description"]', 'This is a test product from E2E');
    await page.fill('input[placeholder="Price"]', '99.99');
    await page.fill('input[placeholder="Stock"]', '50');
    
    // Submit form
    await page.click('button[type="submit"]:has-text("Add Product")');
    
    // Wait for success message
    await expect(page.locator('.message.success')).toContainText('Product added successfully');
    
    // Verify product appears in the list
    await expect(page.locator('.product-card:has-text("Test Product E2E")')).toBeVisible();
  });

  test('should update quantity selector', async ({ page }) => {
    // Wait for products to load
    await page.waitForSelector('.product-card', { timeout: 10000 });
    
    // Find first product with stock
    const firstProduct = page.locator('.product-card').first();
    const quantityInput = firstProduct.locator('input[type="number"]');
    
    // Change quantity
    await quantityInput.fill('3');
    
    // Verify value changed
    await expect(quantityInput).toHaveValue('3');
  });

  test('should add product to cart', async ({ page }) => {
    // Wait for products to load
    await page.waitForSelector('.product-card', { timeout: 10000 });
    
    // Get initial cart count
    const cartSummary = page.locator('.cart-summary');
    const initialCartText = await cartSummary.textContent();
    
    // Click add to cart on first product
    const firstProduct = page.locator('.product-card').first();
    await firstProduct.locator('button:has-text("Add to Cart")').click();
    
    // Wait for success message
    await expect(page.locator('.message.success')).toContainText('Added');
    
    // Verify cart count increased
    await page.waitForTimeout(1000); // Wait for cart to update
    const updatedCartText = await cartSummary.textContent();
    expect(updatedCartText).not.toBe(initialCartText);
  });

  test('should navigate to cart page', async ({ page }) => {
    // Click on cart link
    await page.click('.cart-link');
    
    // Verify navigation to cart page
    await expect(page).toHaveURL('/cart');
    await expect(page.locator('h2')).toContainText('Shopping Cart');
  });

  test('should disable add to cart for out of stock products', async ({ page }) => {
    // Wait for products to load
    await page.waitForSelector('.product-card', { timeout: 10000 });
    
    // Look for out of stock products
    const outOfStockButton = page.locator('button:has-text("Out of Stock")');
    
    if (await outOfStockButton.count() > 0) {
      // Verify button is disabled
      await expect(outOfStockButton.first()).toBeDisabled();
    }
  });

  test('should display product details correctly', async ({ page }) => {
    // Wait for products to load
    await page.waitForSelector('.product-card', { timeout: 10000 });
    
    const firstProduct = page.locator('.product-card').first();
    
    // Check product has required elements
    await expect(firstProduct.locator('h3')).toBeVisible(); // Product name
    await expect(firstProduct.locator('.price')).toBeVisible(); // Price
    await expect(firstProduct.locator('.stock')).toBeVisible(); // Stock
    await expect(firstProduct.locator('.product-actions')).toBeVisible(); // Actions
  });
});

// Made with Bob
