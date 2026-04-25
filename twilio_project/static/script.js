let cart = JSON.parse(localStorage.getItem("cart")) || [];

// ADD TO CART
function addToCart(id, name, price) {
    cart.push({ id, name, price });

    localStorage.setItem("cart", JSON.stringify(cart));

    updateCart();
}
fetch("/add_order", {
    method: "POST",
    headers: {
        "Content-Type": "application/json"
    },
    body: JSON.stringify({
        name: name,
        price: price
    })
});
// UPDATE CART UI
function updateCart() {
    let cartDiv = document.getElementById("cart-items");
    let count = document.getElementById("cart-count");

    count.innerText = cart.length;

    if (cart.length === 0) {
        cartDiv.innerHTML = "Cart is empty";
        return;
    }

    let html = "";

    cart.forEach((item, index) => {
        html += `
            <div>
                ${item.name} - ₹${item.price}
                <button onclick="removeItem(${index})">X</button>
            </div>
        `;
    });

    cartDiv.innerHTML = html;
}

// REMOVE ITEM
function removeItem(index) {
    cart.splice(index, 1);
    localStorage.setItem("cart", JSON.stringify(cart));
    updateCart();
}

// CART TOGGLE
function toggleCart() {
    document.getElementById("cart-panel").classList.toggle("open");
}

// NAVIGATION
function showHome() {
    document.getElementById("home-section").style.display = "grid";
}

// HELP CENTER REDIRECT
function goHelp() {
    window.location.href = "/help";
}

// CHECKOUT → GO TO HELP
function checkout() {
    window.location.href = "/help";
}

// INIT
updateCart();