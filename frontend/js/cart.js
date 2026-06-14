// Cart Functions
async function getCart() {
    const result = await apiRequest('/cart/', 'GET');
    if (result.success) {
        return result.data;
    }
    return { items: [], total_price: 0, total_items: 0 };
}

async function addToCart(productId, quantity = 1) {
    const token = localStorage.getItem('access_token');
    if (!token) {
        openAuthModal();
        showToast('কার্টে যোগ করতে লগইন করুন', 'warning');
        return false;
    }
    
    const result = await apiRequest('/cart/add/', 'POST', { product_id: productId, quantity });
    if (result.success) {
        showToast('কার্টে যোগ হয়েছে!');
        updateCartCount();
        return true;
    } else {
        showToast(result.data.error || 'যোগ করতে ব্যর্থ!', 'error');
        return false;
    }
}

async function updateCartItem(itemId, quantity) {
    const result = await apiRequest('/cart/update/', 'POST', { item_id: itemId, quantity });
    if (result.success) {
        updateCartCount();
        loadCartPage();
        return true;
    } else {
        showToast(result.data.error || 'আপডেট ব্যর্থ!', 'error');
        return false;
    }
}

async function removeFromCart(itemId) {
    const result = await apiRequest('/cart/remove/', 'POST', { item_id: itemId });
    if (result.success) {
        showToast('সরানো হয়েছে!');
        updateCartCount();
        loadCartPage();
        return true;
    }
    return false;
}

async function updateCartCount() {
    const cart = await getCart();
    const cartCountSpans = document.querySelectorAll('#cartCount');
    cartCountSpans.forEach(span => {
        if (span) span.textContent = cart.total_items || 0;
    });
}

async function loadCartPage() {
    const cartContainer = document.getElementById('cartItems');
    const summaryContainer = document.getElementById('cartSummary');
    const emptyCartDiv = document.getElementById('emptyCart');
    
    if (!cartContainer) return;
    
    const cart = await getCart();
    
    if (!cart.items || cart.items.length === 0) {
        if (cartContainer) cartContainer.style.display = 'none';
        if (summaryContainer) summaryContainer.style.display = 'none';
        if (emptyCartDiv) emptyCartDiv.style.display = 'block';
        return;
    }
    
    if (cartContainer) cartContainer.style.display = 'block';
    if (summaryContainer) summaryContainer.style.display = 'block';
    if (emptyCartDiv) emptyCartDiv.style.display = 'none';
    
    // Render cart items
    cartContainer.innerHTML = cart.items.map(item => `
        <div class="cart-item" data-id="${item.id}">
            <img src="${item.product_detail?.image || 'https://via.placeholder.com/80'}" alt="${item.product_name}">
            <div>
                <h4>${item.product_name}</h4>
                <p>৳${item.product_price}</p>
            </div>
            <div class="cart-item-quantity">
                <button onclick="updateCartItem('${item.id}', ${item.quantity - 1})">-</button>
                <span>${item.quantity}</span>
                <button onclick="updateCartItem('${item.id}', ${item.quantity + 1})">+</button>
            </div>
            <button onclick="removeFromCart('${item.id}')" class="btn-remove"><i class="fas fa-trash"></i></button>
        </div>
    `).join('');
    
    // Render summary
    const subtotal = cart.total_price;
    const shipping = subtotal > 1000 ? 0 : 60;
    const total = subtotal + shipping;
    
    summaryContainer.innerHTML = `
        <div class="summary-item"><span>সাবটোটাল</span><span>৳${subtotal}</span></div>
        <div class="summary-item"><span>ডেলিভারি চার্জ</span><span>৳${shipping}</span></div>
        <div class="summary-total"><span>মোট</span><span>৳${total}</span></div>
        <a href="checkout.html" class="btn btn-primary" style="width:100%; margin-top:1rem;">চেকআউট</a>
    `;
}

async function loadOrderSummary() {
    const cart = await getCart();
    const summaryContainer = document.getElementById('orderSummary');
    if (!summaryContainer) return;
    
    const subtotal = cart.total_price;
    const shipping = subtotal > 1000 ? 0 : 60;
    const total = subtotal + shipping;
    
    summaryContainer.innerHTML = `
        <h3>অর্ডার সামারি</h3>
        ${cart.items?.map(item => `
            <div class="order-item">
                <span>${item.product_name} x${item.quantity}</span>
                <span>৳${item.total_price}</span>
            </div>
        `).join('') || ''}
        <div class="summary-item"><span>সাবটোটাল</span><span>৳${subtotal}</span></div>
        <div class="summary-item"><span>ডেলিভারি চার্জ</span><span>৳${shipping}</span></div>
        <div class="summary-total"><span>মোট</span><span>৳${total}</span></div>
    `;
    
    return { subtotal, shipping, total };
}