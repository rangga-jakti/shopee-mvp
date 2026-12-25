// product-visual.js - honest product illustrations drawn in code.
//
// Demo products have no photo, and using a stock photo would pretend a real
// item is for sale. Instead each product gets a simple line illustration
// drawn here as inline SVG, so the catalogue looks alive without fake
// imagery or external image licences.

const PRODUCT_VISUALS = [
  {
    match: ["headphone", "headset"],
    tone: "tone-audio",
    label: "Ilustrasi headphone",
    art: `<path d="M32 78v-14a28 28 0 0 1 56 0v14"/><rect x="24" y="72" width="16" height="30" rx="8"/><rect x="80" y="72" width="16" height="30" rx="8"/><path d="M88 102c0 8-6 12-16 12"/>`,
  },
  {
    match: ["speaker"],
    tone: "tone-audio",
    label: "Ilustrasi speaker portable",
    art: `<rect x="38" y="26" width="44" height="72" rx="12"/><circle cx="60" cy="72" r="14"/><circle cx="60" cy="72" r="5"/><circle cx="60" cy="42" r="6"/><path d="M48 90h24"/>`,
  },
  {
    match: ["laptop", "notebook"],
    tone: "tone-laptop",
    label: "Ilustrasi laptop",
    art: `<rect x="30" y="34" width="60" height="42" rx="5"/><path d="M22 88h76l-6 10H28z"/><path d="M46 55h28"/>`,
  },
  {
    match: ["mouse"],
    tone: "tone-elektronik",
    label: "Ilustrasi mouse wireless",
    art: `<rect x="42" y="24" width="36" height="68" rx="18"/><path d="M60 24v24"/><circle cx="60" cy="40" r="3"/><path d="M92 34a22 22 0 0 1 0 28M100 26a34 34 0 0 1 0 44"/>`,
  },
  {
    match: ["keyboard"],
    tone: "tone-elektronik",
    label: "Ilustrasi keyboard mekanik",
    art: `<rect x="20" y="42" width="80" height="40" rx="8"/><path d="M30 54h8M44 54h8M58 54h8M72 54h8M30 68h8M44 68h34M84 68h6"/>`,
  },
  {
    match: ["smartwatch", "jam"],
    tone: "tone-elektronik",
    label: "Ilustrasi smartwatch",
    art: `<path d="M50 14h20l3 20H47zM47 90h26l-3 20H50z"/><rect x="38" y="32" width="44" height="58" rx="14"/><path d="M60 48v14l10 6"/>`,
  },
  {
    match: ["kaos", "baju", "shirt"],
    tone: "tone-fashion",
    label: "Ilustrasi kaos polos",
    art: `<path d="M46 28 24 42l10 16 8-4v44h36V54l8 4 10-16-22-14a14 14 0 0 1-28 0z"/>`,
  },
  {
    match: ["sepatu", "lari", "shoes"],
    tone: "tone-fashion",
    label: "Ilustrasi sepatu lari",
    art: `<path d="M18 82c14 2 24-2 34-12l10-10c8 8 16 12 28 14 8 1 12 4 12 10v6H18z"/><path d="M18 98h84M52 66l8 6M62 58l8 6"/>`,
  },
];

const CATEGORY_VISUALS = {
  Audio: PRODUCT_VISUALS[0],
  Laptop: PRODUCT_VISUALS[2],
  Elektronik: PRODUCT_VISUALS[3],
  Fashion: PRODUCT_VISUALS[6],
};

function productVisual(product) {
  const name = String(product?.name || "").toLowerCase();
  const visual =
    PRODUCT_VISUALS.find((item) =>
      item.match.some((keyword) => name.includes(keyword)),
    ) ||
    CATEGORY_VISUALS[product?.category] || {
      tone: "tone-umum",
      label: "Ilustrasi produk",
      art: `<path d="M28 44 60 28l32 16v40L60 100 28 84z"/><path d="M28 44l32 16 32-16M60 60v40"/>`,
    };
  return `<span class="product-art ${visual.tone}" role="img" aria-label="${visual.label}">
    <svg viewBox="0 0 120 124" fill="none" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${visual.art}</svg>
  </span>`;
}

function isDemoProduct(product) {
  return String(product?.name || "").startsWith("Demo:");
}
