import os
from datetime import datetime
from tinydb import TinyDB, Query

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

DB_PATH = os.path.join(DATA_DIR, "products.json")


def get_products_table():
    db = TinyDB(DB_PATH, encoding="utf-8", indent=4, ensure_ascii=False)
    table = db.table("products")

    if len(table) == 0:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        initial_products = [
            {
                "id": 1,
                "name": "Laptop",
                "price": 1200.00,
                "category": "Laptops",
                "quantity": 5,
                "image": None,
                "created_at": now,
                "content": "Потужний ноутбук з процесором Intel Core i7, 16 ГБ оперативної пам'яті та SSD на 512 ГБ."
            },
            {
                "id": 2,
                "name": "Phone",
                "price": 800.00,
                "category": "Smartphones",
                "quantity": 12,
                "image": None,
                "created_at": now,
                "content": "Смартфон із 6.5-дюймовим OLED-дисплеєм, подвійною камерою та акумулятором на 5000 мА·год."
            },
            {
                "id": 3,
                "name": "PC",
                "price": 1800.00,
                "category": "Desktops",
                "quantity": 3,
                "image": None,
                "created_at": now,
                "content": "Настільний комп'ютер для ігор або роботи з графікою: RTX 4070, 32 ГБ RAM, 1 ТБ SSD."
            }
        ]
        table.insert_multiple(initial_products)

    return db, table


def get_all_products():
    db, table = get_products_table()
    items = table.all()
    db.close()
    return items


def get_product_by_id(product_id):
    db, table = get_products_table()
    Product = Query()
    item = table.get(Product.id == product_id)
    db.close()
    return item


def create_product(data):
    db, table = get_products_table()
    existing = table.all()
    next_id = max((item["id"] for item in existing), default=0) + 1

    new_product = {
        "id": next_id,
        "name": data["name"],
        "content": data["content"],
        "price": round(float(data["price"]), 2),
        "category": data["category"],
        "quantity": int(data["quantity"]),
        "image": data.get("image"),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    table.insert(new_product)
    db.close()
    return new_product


def update_product(product_id, data):
    db, table = get_products_table()
    Product = Query()
    updated_fields = {
        "name": data["name"],
        "content": data["content"],
        "price": round(float(data["price"]), 2),
        "category": data["category"],
        "quantity": int(data["quantity"]),
        "image": data["image"]
    }
    table.update(updated_fields, Product.id == product_id)
    db.close()


def delete_product_by_id(product_id):
    db, table = get_products_table()
    Product = Query()
    table.remove(Product.id == product_id)
    db.close()