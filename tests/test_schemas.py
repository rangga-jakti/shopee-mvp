import os, unittest
os.environ.setdefault("SECRET_KEY","test-only-secret")
from pydantic import ValidationError
from backend.schemas.product import ProductCreate
from backend.schemas.user import UserRegister
from backend.utils.security import create_access_token, decode_access_token

class SchemaTests(unittest.TestCase):
    def test_product_rejects_non_positive_price(self):
        with self.assertRaises(ValidationError): ProductCreate(name="Item",price=0)
    def test_product_rejects_negative_stock(self):
        with self.assertRaises(ValidationError): ProductCreate(name="Item",price=10,stock=-1)
    def test_user_rejects_short_username_and_password(self):
        with self.assertRaises(ValidationError):
            UserRegister(email="a@example.com",username="ab",password="12345")
    def test_access_token_round_trip(self):
        token=create_access_token({"sub":"rangga"})
        self.assertEqual(decode_access_token(token)["sub"],"rangga")
if __name__=="__main__": unittest.main()
