"""Honest demo catalogue.

Every seeded product is labelled Demo and says it is not for sale, so the
live portfolio page never looks like a real shop with real stock. Seeding is
idempotent: products are matched by name and never duplicated. Existing demo
rows that still carry the old generic description get the richer per product
description, while any description edited by hand is left untouched.
"""

import secrets

DEMO_SELLER_USERNAME = "demo_seller"
DEMO_SELLER_EMAIL = "demo-seller@example.invalid"

GENERIC_DEMO_DESCRIPTION = (
    "Produk contoh untuk demo portofolio, bukan barang yang dijual."
)

DEMO_PRODUCTS = [
    {
        "name": "Demo: Headphone Bluetooth",
        "image_url": "static/images/products/headphone.jpg",
        "description": (
            "Contoh listing audio untuk demo portofolio: headphone nirkabel "
            "dengan bantalan telinga empuk untuk menemani kerja dan belajar. "
            "Bukan barang yang dijual."
        ),
        "price": 349000,
        "stock": 25,
        "category": "Audio",
    },
    {
        "name": "Demo: Speaker Portable",
        "image_url": "static/images/products/speaker-portable.jpg",
        "description": (
            "Contoh listing audio untuk demo portofolio: speaker kecil yang "
            "mudah dibawa, cocok untuk kamar dan meja kerja. "
            "Bukan barang yang dijual."
        ),
        "price": 259000,
        "stock": 18,
        "category": "Audio",
    },
    {
        "name": "Demo: Laptop 14 Inci",
        "image_url": "static/images/products/laptop-14.jpg",
        "description": (
            "Contoh listing laptop untuk demo portofolio: layar 14 inci "
            "untuk coding, dokumen, dan kelas online sehari hari. "
            "Bukan barang yang dijual."
        ),
        "price": 7499000,
        "stock": 7,
        "category": "Laptop",
    },
    {
        "name": "Demo: Mouse Wireless",
        "image_url": "static/images/products/mouse-wireless.jpg",
        "description": (
            "Contoh listing elektronik untuk demo portofolio: mouse nirkabel "
            "ringan tanpa kabel yang mengganggu meja. "
            "Bukan barang yang dijual."
        ),
        "price": 129000,
        "stock": 60,
        "category": "Elektronik",
    },
    {
        "name": "Demo: Keyboard Mekanik",
        "image_url": "static/images/products/keyboard-mekanik.jpg",
        "description": (
            "Contoh listing elektronik untuk demo portofolio: keyboard "
            "mekanik dengan tombol responsif untuk mengetik dan coding. "
            "Bukan barang yang dijual."
        ),
        "price": 459000,
        "stock": 32,
        "category": "Elektronik",
    },
    {
        "name": "Demo: Smartwatch",
        "image_url": "static/images/products/smartwatch.jpg",
        "description": (
            "Contoh listing elektronik untuk demo portofolio: jam pintar "
            "untuk notifikasi dan pengingat aktivitas harian. "
            "Bukan barang yang dijual."
        ),
        "price": 899000,
        "stock": 14,
        "category": "Elektronik",
    },
    {
        "name": "Demo: Kaos Polos",
        "image_url": "static/images/products/kaos-polos.jpg",
        "description": (
            "Contoh listing fashion untuk demo portofolio: kaos polos "
            "sederhana yang mudah dipadukan untuk aktivitas harian. "
            "Bukan barang yang dijual."
        ),
        "price": 79000,
        "stock": 120,
        "category": "Fashion",
    },
    {
        "name": "Demo: Sepatu Lari",
        "image_url": "static/images/products/sepatu-lari.jpg",
        "description": (
            "Contoh listing fashion untuk demo portofolio: sepatu lari "
            "ringan untuk jalan pagi dan olahraga santai. "
            "Bukan barang yang dijual."
        ),
        "price": 399000,
        "stock": 40,
        "category": "Fashion",
    },
]


def seed_demo_products(db):
    from backend.models.product import Product
    from backend.models.user import User
    from backend.utils.security import get_password_hash

    seller = db.query(User).filter(User.username == DEMO_SELLER_USERNAME).first()
    if seller is None:
        seller = User(
            email=DEMO_SELLER_EMAIL,
            username=DEMO_SELLER_USERNAME,
            # Random and never stored anywhere, so nobody can log in as the
            # demo seller.
            hashed_password=get_password_hash(secrets.token_urlsafe(32)),
            full_name="Demo Seller",
            is_seller=True,
        )
        db.add(seller)
        db.commit()
        db.refresh(seller)

    existing = {
        product.name: product
        for product in db.query(Product)
        .filter(Product.name.in_([item["name"] for item in DEMO_PRODUCTS]))
        .all()
    }
    added = 0
    changed = False
    for item in DEMO_PRODUCTS:
        product = existing.get(item["name"])
        if product is None:
            db.add(Product(seller_id=seller.id, **item))
            added += 1
            changed = True
        else:
            if product.description == GENERIC_DEMO_DESCRIPTION:
                # Upgrade only rows still carrying the old generic text, so a
                # description edited by hand is never overwritten.
                product.description = item["description"]
                changed = True
            if not product.image_url:
                product.image_url = item["image_url"]
                changed = True
    if changed:
        db.commit()
    return added
