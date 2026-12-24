import os
import tempfile
import unittest

os.environ.setdefault("SECRET_KEY", "test-only-secret")
_db_file = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
_db_file.close()
os.environ["DATABASE_URL"] = f"sqlite:///{_db_file.name}"

from fastapi.testclient import TestClient  # noqa: E402

from backend.database import normalize_database_url  # noqa: E402
from backend.main import app  # noqa: E402


class DatabaseUrlTests(unittest.TestCase):
    def test_postgres_url_normalized(self):
        self.assertEqual(
            normalize_database_url("postgres://u:p@host/db"),
            "postgresql+psycopg://u:p@host/db",
        )
        self.assertEqual(
            normalize_database_url("postgresql://u:p@host/db"),
            "postgresql+psycopg://u:p@host/db",
        )
        self.assertEqual(
            normalize_database_url("sqlite:////tmp/x.db"), "sqlite:////tmp/x.db"
        )


class MarketplaceFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(app)
        cls.client.__enter__()

    @classmethod
    def tearDownClass(cls):
        cls.client.__exit__(None, None, None)

    def test_demo_seed_search_cart_order_pay(self):
        client = self.client

        health = client.get("/health")
        self.assertEqual(health.status_code, 200)
        self.assertEqual(health.json()["database"], "ok")

        products = client.get("/products/").json()
        self.assertGreaterEqual(len(products), 8)
        self.assertTrue(all(p["name"].startswith("Demo:") for p in products))

        found = client.get("/products/", params={"q": "headphone"}).json()
        self.assertEqual(len(found), 1)
        product = found[0]

        register = client.post(
            "/auth/register",
            json={
                "email": "buyer@example.com",
                "username": "buyer_demo",
                "password": "buyer-pass-123",
                "is_seller": False,
            },
        )
        self.assertIn(register.status_code, (201, 400))

        login = client.post(
            "/auth/login",
            json={"username": "buyer_demo", "password": "buyer-pass-123"},
        )
        self.assertEqual(login.status_code, 200)
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        added = client.post(
            "/cart/",
            json={"product_id": product["id"], "quantity": 2},
            headers=headers,
        )
        self.assertEqual(added.status_code, 201)

        over_stock = client.post(
            "/cart/",
            json={"product_id": product["id"], "quantity": product["stock"]},
            headers=headers,
        )
        self.assertEqual(over_stock.status_code, 400)

        # Tampered client price must be ignored.
        order = client.post(
            "/orders/",
            json={
                "shipping_address": "Jalan Demo Nomor 1, Tangerang",
                "items": [
                    {"product_id": product["id"], "quantity": 2, "price": 1}
                ],
            },
            headers=headers,
        )
        self.assertEqual(order.status_code, 201)
        self.assertEqual(order.json()["total_amount"], product["price"] * 2)

        cart = client.get("/cart/", headers=headers).json()
        self.assertEqual(cart["total_quantity"], 0)

        paid = client.post(
            f"/orders/{order.json()['id']}/pay",
            json={"payment_method": "simulasi"},
            headers=headers,
        )
        self.assertEqual(paid.status_code, 200)
        self.assertEqual(paid.json()["status"], "paid")

        orders = client.get("/orders/", headers=headers).json()
        self.assertTrue(any(o["status"] == "paid" for o in orders))


if __name__ == "__main__":
    unittest.main()
