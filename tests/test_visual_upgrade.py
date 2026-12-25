import unittest
from pathlib import Path

from backend.seed import DEMO_PRODUCTS, GENERIC_DEMO_DESCRIPTION

ROOT = Path(__file__).resolve().parents[1]


class DemoCatalogueTests(unittest.TestCase):
    def test_eight_demo_products_with_unique_honest_descriptions(self):
        self.assertEqual(len(DEMO_PRODUCTS), 8)
        descriptions = [item["description"] for item in DEMO_PRODUCTS]
        self.assertEqual(len(set(descriptions)), 8)
        for item in DEMO_PRODUCTS:
            self.assertTrue(item["name"].startswith("Demo:"))
            self.assertIn("Bukan barang yang dijual", item["description"])
            self.assertNotEqual(item["description"], GENERIC_DEMO_DESCRIPTION)


class ProductVisualTests(unittest.TestCase):
    def test_every_demo_product_has_a_code_drawn_illustration(self):
        visual_js = (
            ROOT / "frontend/static/js/product-visual.js"
        ).read_text(encoding="utf-8")
        for keyword in (
            "headphone",
            "speaker",
            "laptop",
            "mouse",
            "keyboard",
            "smartwatch",
            "kaos",
            "sepatu",
        ):
            self.assertIn(keyword, visual_js)
        self.assertIn("<svg", visual_js)
        self.assertNotIn("http://", visual_js)
        self.assertNotIn("https://", visual_js)

    def test_home_and_detail_load_the_shared_visual(self):
        for page in ("frontend/index.html", "frontend/product-detail.html"):
            html = (ROOT / page).read_text(encoding="utf-8")
            self.assertIn("static/js/product-visual.js", html)
            self.assertIn("static/css/marketplace.css", html)


if __name__ == "__main__":
    unittest.main()
