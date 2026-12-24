import os

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


def normalize_database_url(url):
    """Accept the URLs managed Postgres providers hand out."""
    if not url:
        return url
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


def default_database_url():
    configured = os.getenv("DATABASE_URL") or os.getenv("POSTGRES_URL")
    if configured:
        return normalize_database_url(configured)
    if os.getenv("VERCEL"):
        # Fallback only. Serverless /tmp is wiped when instances recycle,
        # so production should set DATABASE_URL to a managed Postgres.
        return "sqlite:////tmp/shopee_mvp.db"
    return "sqlite:///./shopee_mvp.db"


SQLALCHEMY_DATABASE_URL = default_database_url()
IS_SQLITE = SQLALCHEMY_DATABASE_URL.startswith("sqlite")
IS_PERSISTENT = not IS_SQLITE

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False} if IS_SQLITE else {},
    pool_pre_ping=not IS_SQLITE,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_database():
    """Create tables and seed clearly-labelled demo products once."""
    from backend.models import cart, order, product, user  # noqa: F401

    Base.metadata.create_all(bind=engine)
    if os.getenv("SEED_DEMO_PRODUCTS", "1") != "0":
        from backend.seed import seed_demo_products

        db = SessionLocal()
        try:
            seed_demo_products(db)
        finally:
            db.close()
