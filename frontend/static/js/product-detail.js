// product-detail.js - product detail with honest code drawn illustration.

let currentProduct = null;

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function getProductIdFromURL() {
  return new URLSearchParams(window.location.search).get("id");
}

async function loadProductDetail() {
  const productId = getProductIdFromURL();
  if (!productId) {
    showError();
    return;
  }

  try {
    const response = await fetch(`${API_URL}/products/${productId}`);
    if (!response.ok) throw new Error("Product not found");
    const product = await response.json();
    currentProduct = product;

    document.getElementById("loadingSpinner").style.display = "none";
    document.getElementById("productDetail").style.display = "grid";
    displayProductDetail(product);
    loadRelatedProducts(product.category);
  } catch (error) {
    console.error("Error loading product:", error);
    showError();
  }
}

function displayProductDetail(product) {
  document.title = `${product.name} - Shopee MVP`;
  document.getElementById("breadcrumbCategory").textContent =
    product.category || "Kategori";
  document.getElementById("breadcrumbName").textContent = product.name;

  const productImage = document.getElementById("productImage");
  productImage.innerHTML = product.image_url
    ? `<img src="${escapeHtml(product.image_url)}" alt="${escapeHtml(product.name)}">`
    : productVisual(product);

  document.getElementById("productName").textContent = product.name;
  document.getElementById("productPrice").textContent =
    `Rp ${formatPrice(product.price)}`;

  const stockElement = document.getElementById("productStock");
  const buyBtn = document.getElementById("buyBtn");
  if (product.stock > 0) {
    stockElement.textContent = `Stok: ${product.stock}`;
    stockElement.classList.remove("out-of-stock");
    buyBtn.disabled = false;
    buyBtn.style.opacity = "1";
    buyBtn.style.cursor = "pointer";
  } else {
    stockElement.textContent = "Stok Habis";
    stockElement.classList.add("out-of-stock");
    buyBtn.disabled = true;
    buyBtn.style.opacity = "0.5";
    buyBtn.style.cursor = "not-allowed";
  }

  document.getElementById("productCategory").textContent =
    product.category || "Umum";
  document.getElementById("productDescription").textContent =
    product.description || "Tidak ada deskripsi tersedia.";
  document.getElementById("sellerId").textContent = product.seller_id;
}

function showError() {
  document.getElementById("loadingSpinner").style.display = "none";
  document.getElementById("errorMessage").style.display = "block";
}

async function loadRelatedProducts(category) {
  if (!category) return;
  try {
    const response = await fetch(
      `${API_URL}/products/?category=${encodeURIComponent(category)}&limit=4`,
    );
    if (!response.ok) return;
    const products = await response.json();
    const relatedGrid = document.getElementById("relatedProductsGrid");
    relatedGrid.innerHTML = "";
    products
      .filter((product) => product.id !== currentProduct.id)
      .slice(0, 3)
      .forEach((product) => relatedGrid.appendChild(createRelatedCard(product)));
  } catch (error) {
    console.error("Error loading related products:", error);
  }
}

function createRelatedCard(product) {
  const card = document.createElement("article");
  card.className = "product-card";
  const inStock = product.stock > 0;
  const visual = product.image_url
    ? `<img src="${escapeHtml(product.image_url)}" alt="${escapeHtml(product.name)}" loading="lazy">`
    : productVisual(product);
  card.innerHTML = `
    <a class="product-link" href="/product-detail.html?id=${product.id}">
      <div class="product-image">
        ${visual}
        ${isDemoProduct(product) ? '<span class="demo-badge">Demo</span>' : ""}
      </div>
      <div class="product-info">
        <div class="product-meta">
          <span class="product-category">${escapeHtml(product.category || "Umum")}</span>
          <span class="stock-pill ${inStock ? "in-stock" : "out-of-stock"}">
            ${inStock ? `Stok ${product.stock}` : "Stok habis"}
          </span>
        </div>
        <h4 class="product-name">${escapeHtml(product.name)}</h4>
        <p class="product-description">${escapeHtml(product.description || "Tidak ada deskripsi")}</p>
        <div class="product-price">Rp ${formatPrice(product.price)}</div>
      </div>
    </a>
  `;
  return card;
}

function formatPrice(price) {
  return new Intl.NumberFormat("id-ID").format(price);
}

function showNotification(message, type = "success") {
  document.querySelector(".custom-notification")?.remove();
  const notification = document.createElement("div");
  notification.className = `custom-notification ${type}`;
  notification.innerHTML = `
    <div class="notification-content">
      <span class="notification-icon">${type === "success" ? "✅" : "❌"}</span>
      <span class="notification-message">${escapeHtml(message)}</span>
    </div>
  `;
  document.body.appendChild(notification);
  setTimeout(() => notification.classList.add("show"), 10);
  setTimeout(() => {
    notification.classList.remove("show");
    setTimeout(() => notification.remove(), 300);
  }, 3000);
}

async function addToCart() {
  if (!currentProduct || currentProduct.stock === 0) {
    showNotification("Produk tidak tersedia!", "error");
    return;
  }
  const user = JSON.parse(localStorage.getItem("user") || "null");
  const token = localStorage.getItem("token");
  if (!user || !token) {
    showNotification("Silakan login terlebih dahulu!", "error");
    setTimeout(() => {
      window.location.href = "/login.html";
    }, 1500);
    return;
  }

  const buyBtn = document.getElementById("buyBtn");
  const originalText = buyBtn.innerHTML;
  try {
    buyBtn.disabled = true;
    buyBtn.innerHTML = "⏳ Menambahkan...";
    const response = await fetch(`${API_URL}/cart/`, {
      method: "POST",
      headers: {
        Authorization: `Bearer ${token}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ product_id: currentProduct.id, quantity: 1 }),
    });
    if (response.ok) {
      buyBtn.innerHTML = "✅ Berhasil!";
      showNotification("Produk berhasil ditambahkan ke keranjang!", "success");
      showCartActions();
    } else {
      const data = await response.json().catch(() => ({}));
      showNotification("Gagal: " + (data.detail || "coba lagi"), "error");
      buyBtn.innerHTML = originalText;
      buyBtn.disabled = false;
    }
  } catch (error) {
    console.error("Error adding to cart:", error);
    showNotification("Terjadi kesalahan. Pastikan Anda sudah login.", "error");
    buyBtn.innerHTML = originalText;
    buyBtn.disabled = false;
  }
}

function showCartActions() {
  const actionsDiv = document.querySelector(".detail-actions");
  if (actionsDiv) {
    actionsDiv.innerHTML = `
      <button onclick="window.location.href='/'" class="btn-secondary btn-large">
        🏠 Lanjut Belanja
      </button>
      <button onclick="window.location.href='/cart.html'" class="btn-primary btn-large">
        🛒 Lihat Keranjang
      </button>
    `;
  }
}

function buyProduct() {
  addToCart();
}

document.addEventListener("DOMContentLoaded", loadProductDetail);
