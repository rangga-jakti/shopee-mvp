// products.js - product listing with search, category, sort, add to cart.

let activeCategory = "";

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function formatPrice(price) {
  return new Intl.NumberFormat("id-ID").format(price);
}

const CATEGORY_ICONS = {
  Audio: "🎧",
  Laptop: "💻",
  Elektronik: "🔌",
  Fashion: "👕",
};

async function loadProducts() {
  const grid = document.getElementById("productsGrid");
  const spinner = document.getElementById("loadingSpinner");
  const empty = document.getElementById("noProducts");
  const count = document.getElementById("resultCount");
  const query = document.getElementById("searchInput")?.value.trim() || "";
  const sort = document.getElementById("sortSelect")?.value || "newest";

  const params = new URLSearchParams({ sort, limit: "60" });
  if (activeCategory) params.set("category", activeCategory);
  if (query) params.set("q", query);

  spinner.style.display = "block";
  empty.style.display = "none";
  grid.innerHTML = "";

  try {
    const response = await fetch(`${API_URL}/products/?${params}`);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const products = await response.json();
    spinner.style.display = "none";
    count.textContent = `${products.length} produk ditemukan`;
    if (products.length === 0) {
      empty.style.display = "block";
      return;
    }
    products.forEach((product) => grid.appendChild(createProductCard(product)));
  } catch (error) {
    spinner.style.display = "none";
    count.textContent = "";
    grid.innerHTML =
      '<p class="load-error">Gagal memuat produk. Coba muat ulang halaman.</p>';
    console.error("Gagal memuat produk:", error);
  }
}

function createProductCard(product) {
  const card = document.createElement("article");
  card.className = "product-card";

  const inStock = product.stock > 0;
  const icon = CATEGORY_ICONS[product.category] || "📦";
  const image = product.image_url
    ? `<img src="${escapeHtml(product.image_url)}" alt="${escapeHtml(product.name)}" loading="lazy">`
    : `<span class="product-icon" aria-hidden="true">${icon}</span>`;

  card.innerHTML = `
    <a class="product-link" href="/product-detail.html?id=${product.id}">
      <div class="product-image">${image}</div>
      <div class="product-info">
        <span class="product-category">${escapeHtml(product.category || "Umum")}</span>
        <h4 class="product-name">${escapeHtml(product.name)}</h4>
        <p class="product-description">${escapeHtml(product.description || "Tidak ada deskripsi")}</p>
        <div class="product-price">Rp ${formatPrice(product.price)}</div>
        <div class="product-stock ${inStock ? "in-stock" : "out-of-stock"}">
          ${inStock ? `Stok: ${product.stock}` : "Stok habis"}
        </div>
      </div>
    </a>
    <button type="button" class="btn-primary add-cart" ${inStock ? "" : "disabled"}>
      ${inStock ? "+ Keranjang" : "Stok habis"}
    </button>
  `;

  card.querySelector(".add-cart").addEventListener("click", () =>
    addToCart(product.id),
  );
  return card;
}

async function addToCart(productId) {
  const token = localStorage.getItem("token");
  if (!token) {
    window.location.href = "/login.html";
    return;
  }
  try {
    const response = await fetch(`${API_URL}/cart/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ product_id: productId, quantity: 1 }),
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      alert(data.detail || "Gagal menambah ke keranjang");
      return;
    }
    alert("Produk masuk keranjang");
  } catch (error) {
    alert("Gagal menambah ke keranjang. Coba lagi.");
    console.error(error);
  }
}

document.addEventListener("DOMContentLoaded", () => {
  if (!document.getElementById("productsGrid")) return;
  loadProducts();

  document.getElementById("searchForm")?.addEventListener("submit", (event) => {
    event.preventDefault();
    loadProducts();
  });
  document.getElementById("sortSelect")?.addEventListener("change", loadProducts);
  document.querySelectorAll("#categoryChips .chip").forEach((chip) => {
    chip.addEventListener("click", () => {
      document
        .querySelectorAll("#categoryChips .chip")
        .forEach((item) => item.classList.remove("active"));
      chip.classList.add("active");
      activeCategory = chip.dataset.category || "";
      loadProducts();
    });
  });
});
