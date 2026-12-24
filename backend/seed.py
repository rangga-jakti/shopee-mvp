"""Honest demo catalogue.

Every seeded product is labelled Demo and says it is not for sale, so the
live portfolio page never looks like a real shop with real stock. Seeding is
idempotent: products are matched by name and never duplicated.
"""

import secrets

DEMO_SELLER_USERNAME = "demo_seller"
DEMO_SELLER_EMAIL = "demo-seller@example.invalid"

DEMO_PRODUCTS = [
    {
        "name": "Demo: Headphone Bluetooth",
        "description": "Produk contoh untuk demo portofolio, bukan barang yang dijual.",
        "price": 349000,
        "stock": 25,
        "category": "Audio",
    },
    {
        "name": "Demo: Speaker Portable",
        "description": "Produk contoh untuk demo portofolio, bukan barang yang dijual.",
        "price": 259000,
        "stock": 18,
        "category": "Audio",
    },
    {
        "name": "Demo: Laptop 14 Inci",
        "description": "Produk contoh untuk demo portofolio, bukan barang yang dijual.",
        "price": 7499000,
        "stock": 7,
        "category": "Laptop",
    },
    {
        "name": "Demo: Mouse Wireless",
        "description": "Produk contoh untuk demo portofolio, bukan barang yang dijual.",
        "price": 129000,
        "stock": 60,
        "category": "Elektronik",
    },
    {
        "name": "Demo: Keyboard Mekanik",
        "description": "Produk contoh untuk demo portofolio, bukan barang yang dijual.",
        "price": 459000,
        "stock": 32,
        "category": "Elektronik",
    },
    {
        "name": "Demo: Smartwatch",
        "description": "Produk contoh untuk demo portofolio, bukan barang yang dijual.",
        "price": 899000,
        "stock": 14,
        "category": "Elektronik",
    },
    {
        "name": "Demo: Kaos Polos",
        "description": "Produk contoh untuk demo portofolio, bukan barang yang dijual.",
        "price": 79000,
        "stock": 120,
        "category": "Fashion",
    },
    {
        "name": "Demo: Sepatu Lari",
        "description": "Produk contoh untuk demo portofolio, bukan barang yang dijual.",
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
        name
        for (name,) in db.query(Product.name)
        .filter(Product.name.in_([item["name"] for item in DEMO_PRODUCTS]))
        .all()
    }
    added = 0
    for item in DEMO_PRODUCTS:
        if item["name"] in existing:
            continue
        db.add(Product(image_url=None, seller_id=seller.id, **item))
        added += 1
    if added:
        db.commit()
    return added
