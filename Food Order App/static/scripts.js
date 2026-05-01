// ---------------- CUSTOMER LOGIN ----------------
function loginUser() {
    const email = document.getElementById("loginEmail").value.trim();
    const password = document.getElementById("loginPassword").value.trim();
    const errorDiv = document.getElementById("loginError");

    if (!email || !password) {
        errorDiv.textContent = "Please fill all fields";
        return;
    }

    fetch("/api/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            window.location.href = "/home"; // redirect to user home
        } else {
            errorDiv.textContent = data.message || "Invalid login details";
        }
    })
    .catch(error => {
        console.error("Error:", error);
        errorDiv.textContent = "Server error, please try again";
    });
}

// ---------------- CUSTOMER REGISTER ----------------
function registerUser() {
    const name = document.getElementById('regName').value.trim();
    const email = document.getElementById('regEmail').value.trim();
    const password = document.getElementById('regPassword').value.trim();
    const phone = document.getElementById('regPhone').value.trim();
    const errorDiv = document.getElementById('regError');

    if (!name || !email || !password || !phone) {
        errorDiv.textContent = "Please fill all fields";
        return;
    }

    fetch('/api/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, email, password, phone_number: phone })
    })
    .then(async res => {
        const data = await res.json();
        if (res.ok && data.success) {
            window.location.href = "/login";
        } else {
            errorDiv.textContent = data.message || "Registration failed";
        }
    })
    .catch(() => errorDiv.textContent = "Server error");
}

// ---------------- LOGOUT ----------------
function logoutUser() {
    fetch('/logout')
        .then(() => window.location.href = '/login');
}

// ---------------- PLACE ORDER ----------------
function placeOrder(itemName, itemType, price, qtyId, resId) {
    const qty = document.getElementById(qtyId).value;
    const restaurantId = document.getElementById(resId).value;

    if (!qty || qty <= 0) {
        alert("Enter a valid quantity");
        return;
    }

    if (!restaurantId) {
        alert("Please select a restaurant");
        return;
    }

    fetch('/place_order', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
            item_name: itemName, 
            item_type: itemType, 
            quantity: qty, 
            price: price,
            restaurant_id: restaurantId
        })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            alert(data.message);
        } else {
            alert(data.message || "Order failed");
        }
    })
    .catch(() => alert("Server error"));
}

function loginRestaurant(e) {
    e.preventDefault();

    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    axios.post('/api/res_login', { email, password })
        .then(response => {
            if (response.data.success) {
                window.location.href = '/res_home';
            } else {
                document.getElementById('errorMsg').textContent = response.data.message;
            }
        })
        .catch(error => {
            document.getElementById('errorMsg').textContent = 'Server error!';
        });
}

// ---------------- CANCEL ORDER ----------------
function cancelOrder(orderId) {
    if (!confirm("Do you really want to cancel this order?")) return;

    fetch("/cancel_order", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ id: orderId })
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message);
        if (data.success) location.reload(); // refresh orders page
    })
    .catch(err => {
        console.error(err);
        alert("Server error, please try again.");
    });
}


// Safe addEventListener checks for pages that may not have certain elements
const resLoginForm = document.getElementById('resLoginForm');
if (resLoginForm) {
    resLoginForm.addEventListener('submit', function(e) {
        e.preventDefault();
        // your login code
    });
}




// ---------------- LIMITED OFFERS ----------------
function buyLimitedOffer(itemId) {
    alert(`Buying item ${itemId} from limited offers at 50% off!`);
}

// ---------------- RESTAURANT REGISTER ----------------
function registerRestaurant() {
    const name = document.getElementById('resName').value.trim();
    const restaurant_name = document.getElementById('restaurantName').value.trim();
    const email = document.getElementById('resEmail').value.trim();
    const password = document.getElementById('resPassword').value.trim();
    const phone = document.getElementById('resPhone').value.trim();
    const address = document.getElementById('resAddress').value.trim();
    const errorDiv = document.getElementById('resRegError');

    if (!name || !restaurant_name || !email || !password || !phone || !address) {
        errorDiv.textContent = "Please fill all fields";
        return;
    }

    fetch('/api/res_register', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({name, restaurant_name, email, password, phone_number: phone, address})
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            alert(data.message);
            window.location.href = "/res_login";
        } else {
            errorDiv.textContent = data.message;
        }
    })
    .catch(() => errorDiv.textContent = "Server error");
}

// ---------------- RESTAURANT LOGIN ----------------



function updateOrderStatus(orderId, newStatus) {
    fetch('/api/update_order_status', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ order_id: orderId, status: newStatus })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            alert("Order status updated!");
            location.reload();
        } else {
            alert("Error updating order.");
        }
    })
    .catch(() => alert("Server error."));
}


// ---------------- ADD TO CART ----------------
function addToCart(itemName, itemType, price, qtyId, resId) {
    const quantity = document.getElementById(qtyId).value;
    const restaurant_id = document.getElementById(resId).value;

    if (!restaurant_id) {
        alert("Please select a restaurant!");
        return;
    }

    fetch('/add_to_cart', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            item_name: itemName,
            item_type: itemType,
            price: price,
            quantity: quantity,
            restaurant_id: restaurant_id
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            alert(`${itemName} added to cart!`);
        } else {
            alert("Error: " + data.message);
        }
    })
    .catch(error => {
        console.error("Error:", error);
        alert("Something went wrong. Check console for details.");
    });
}

function removeCartItem(cartId) {
    fetch('/remove_from_cart', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({id: cartId})
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message);
        if(data.success){
            location.reload(); // refresh the page to update cart
        }
    })
    .catch(err => alert("Error: " + err));
}

document.getElementById('resLoginForm').addEventListener('submit', function(e) {
    e.preventDefault(); // Prevent form from reloading page

    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;

    axios.post('/api/res_login', { email, password })
        .then(response => {
            if (response.data.success) {
                window.location.href = '/res_home';
            } else {
                document.getElementById('errorMsg').textContent = response.data.message;
            }
        })
        .catch(error => {
            document.getElementById('errorMsg').textContent = 'Server error!';
        });
});

// --------------- Chatbot ----------------
function toggleChat() {
    const chatWindow = document.getElementById("chatWindow");
    chatWindow.classList.toggle("hidden");
}

function sendMessage() {
    const input = document.getElementById("chatInput");
    const msg = input.value.trim();
    if (!msg) return;

    const chatBox = document.getElementById("chatMessages");
    chatBox.innerHTML += `<div class="text-right"><span class="bg-orange-200 px-2 py-1 rounded-lg">${msg}</span></div>`;
    input.value = "";
    chatBox.scrollTop = chatBox.scrollHeight; // scroll to bottom

    // Auto-response after delay
    setTimeout(() => {
        let reply = "🤖 Sorry, I didn’t understand that.";
        const lowerMsg = msg.toLowerCase();

        if (lowerMsg.includes("menu")) {
            reply = "🍴 You can check our Menu section above!";
        } else if (lowerMsg.includes("order")) {
            reply = "🛒 You can track your orders in the Orders page!";
        } else if (lowerMsg.includes("offer")) {
            reply = "🔥 Check our Limited Offers section for exciting deals!";
        } else if (lowerMsg.includes("hello") || lowerMsg.includes("hi")) {
            reply = "👋 Hello! How can I assist you today?";
        }

        chatBox.innerHTML += `<div class="text-left"><span class="bg-gray-200 px-2 py-1 rounded-lg">${reply}</span></div>`;
        chatBox.scrollTop = chatBox.scrollHeight; // scroll to bottom
    }, 800);
}
// Place order from cart/limited offers

// Place all cart items as orders

function removeCartItem(cartId) {
    fetch('/remove_from_cart', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({id: cartId})
    })
    .then(res => res.json())
    .then(data => {
        alert(data.message);
        if(data.success){
            location.reload();
        }
    });
}

function placecartOrder() {
    // Make a POST request to the server
    fetch("/place_cart_order", {
        method: "POST",
        headers: { 'Content-Type': 'application/json' }
    })
    .then(response => response.json())
    .then(data => {
        // Show the server message
        alert(data.message);

        // If successful, redirect to orders page
        if (data.success) {
            window.location.href = "/orders";
        }
    })
    .catch(error => {
        console.error("Error placing cart order:", error);
        alert("Server error, please try again.");
    });
}

