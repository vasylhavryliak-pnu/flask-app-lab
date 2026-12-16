import io
import os
import shutil
import tempfile
import unittest

from app import app
from app.products import db as products_db
from app.products import views as products_views


class ProductBlueprintTestCase(unittest.TestCase):

    def setUp(self):
        """Налаштування тестового клієнта та ізольованої тимчасової БД."""
        app.config["TESTING"] = True
        app.config["WTF_CSRF_ENABLED"] = False
        self.client = app.test_client()

        self.test_dir = tempfile.mkdtemp()
        self.orig_db_path = products_db.DB_PATH
        self.orig_upload_folder = products_views.UPLOAD_FOLDER

        products_db.DB_PATH = os.path.join(self.test_dir, "test_products.json")
        products_views.UPLOAD_FOLDER = os.path.join(self.test_dir, "uploads")
        os.makedirs(products_views.UPLOAD_FOLDER, exist_ok=True)

    def tearDown(self):
        """Відновлення шляхів та видалення тимчасових файлів після тесту."""
        products_db.DB_PATH = self.orig_db_path
        products_views.UPLOAD_FOLDER = self.orig_upload_folder
        shutil.rmtree(self.test_dir, ignore_errors=True)

    def test_products_list_page(self):
        """READ: тест списку товарів /products/."""
        response = self.client.get("/products/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Laptop", response.data)
        self.assertIn(b"Phone", response.data)
        self.assertIn(b"PC", response.data)

    def test_detail_product_page(self):
        """READ: тест детальної сторінки товару /products/<id>."""
        response = self.client.get("/products/1")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Laptop", response.data)
        self.assertIn(b"1200.00", response.data)

    def test_detail_product_not_found(self):
        """READ: тест неіснуючого товару (має повернути 404)."""
        response = self.client.get("/products/999")
        self.assertEqual(response.status_code, 404)

    def test_create_product_with_image(self):
        """CREATE: тест додавання нового товару разом із зображенням."""
        fake_image = (io.BytesIO(b"fake-png-binary-data"), "tablet.png")
        data = {
            "name": "Tablet Pro",
            "category": "Accessories",
            "price": 599.99,
            "quantity": 7,
            "content": "Сучасний планшет зі стилусом у комплекті.",
            "image": fake_image
        }
        response = self.client.post(
            "/products/add",
            data=data,
            content_type="multipart/form-data",
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Tablet Pro".encode("utf-8"), response.data)

        created = products_db.get_product_by_id(4)
        self.assertIsNotNone(created)
        self.assertEqual(created["price"], 599.99)
        self.assertIsNotNone(created["image"])

    def test_create_product_validation_error(self):
        """CREATE: перевірка валідації при некоректних даних."""
        data = {
            "name": "AB",
            "category": "Laptops",
            "price": -10,
            "quantity": 1,
            "content": "Опис"
        }
        response = self.client.post(
            "/products/add",
            data=data,
            content_type="multipart/form-data",
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(products_db.get_product_by_id(4))

    def test_update_product(self):
        """UPDATE: тест редагування існуючого товару."""
        data = {
            "name": "Gaming Laptop",
            "category": "Laptops",
            "price": 1450.50,
            "quantity": 4,
            "content": "Оновлений опис ігрового ноутбука."
        }
        response = self.client.post(
            "/products/1/edit",
            data=data,
            content_type="multipart/form-data",
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Gaming Laptop".encode("utf-8"), response.data)

        updated = products_db.get_product_by_id(1)
        self.assertEqual(updated["name"], "Gaming Laptop")
        self.assertEqual(updated["price"], 1450.50)

    def test_delete_product(self):
        """DELETE: тест видалення товару через POST-запит."""
        response = self.client.post("/products/1/delete", follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(products_db.get_product_by_id(1))


if __name__ == "__main__":
    unittest.main()