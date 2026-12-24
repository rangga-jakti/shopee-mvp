import os
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from backend.database import IS_PERSISTENT, SessionLocal, init_database
from backend.models.cart import CartItem  # noqa: F401
from backend.models.order import Order, OrderItem  # noqa: F401
from backend.models.product import Product  # noqa: F401
from backend.models.user import User  # noqa: F401
from backend.routes import auth, cart, orders, products

FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"


@asynccontextmanager
async def lifespan(app):
    init_database()
    yield


app = FastAPI(
    title="Shopee MVP API",
    description="Simple Marketplace API",
    version="1.1.0",
    lifespan=lifespan,
)

_default_origins = (
    "https://shopee-mvp-six.vercel.app,"
    "http://localhost:8000,http://127.0.0.1:8000,"
    "http://localhost:5500,http://127.0.0.1:5500"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv("CORS_ORIGINS", _default_origins).split(",")
        if origin.strip()
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount(
    "/static",
    StaticFiles(directory=str(FRONTEND_DIR / "static")),
    name="static",
)

app.include_router(auth.router)
app.include_router(products.router)
app.include_router(cart.router)
app.include_router(orders.router)


def _page(name):
    return FileResponse(str(FRONTEND_DIR / name))


@app.get("/")
def root():
    return _page("index.html")


@app.get("/index.html")
def index_page():
    return _page("index.html")


@app.get("/login.html")
def login_page():
    return _page("login.html")


@app.get("/register.html")
def register_page():
    return _page("register.html")


@app.get("/seller.html")
def seller_page():
    return _page("seller.html")


@app.get("/product-detail.html")
def product_detail_page():
    return _page("product-detail.html")


@app.get("/cart.html")
def cart_page():
    return _page("cart.html")


@app.get("/orders.html")
def orders_page():
    return _page("orders.html")


@app.get("/payment.html")
def payment_page():
    return _page("payment.html")


@app.get("/health")
def health_check():
    db = SessionLocal()
    try:
        db.execute(text("SELECT 1"))
        database = "ok"
    except Exception:
        database = "error"
    finally:
        db.close()
    return {
        "status": "healthy" if database == "ok" else "degraded",
        "database": database,
        # Honest signal: False means the SQLite /tmp fallback, whose data
        # resets when the serverless instance recycles.
        "persistent_database": IS_PERSISTENT,
    }
