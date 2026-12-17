import unittest
from app import create_app, db
from app.users.models import User


class AuthTestCase(unittest.TestCase):

    def setUp(self):
        """Налаштування тестового клієнта та створення таблиць у пам'яті."""
        self.app = create_app("testing")
        self.client = self.app.test_client()
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        """Очищення сесії та видалення таблиць після кожного тесту."""
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def _create_user(self, username="testuser", email="test@example.com", password="password123"):
        user = User(
            username=username,
            email=email,
            password=User.hash_password(password)
        )
        db.session.add(user)
        db.session.commit()
        return user

    def test_register_page_loads(self):
        """Views: перевірка завантаження сторінки реєстрації."""
        response = self.client.get("/users/register")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Реєстрація".encode("utf-8"), response.data)

    def test_login_page_loads(self):
        """Views: перевірка завантаження сторінки входу."""
        response = self.client.get("/users/login")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Вхід".encode("utf-8"), response.data)

    def test_user_registration_saves_to_db(self):
        """Реєстрація: збереження користувача в БД із хешованим паролем."""
        response = self.client.post(
            "/users/register",
            data={
                "username": "new_user",
                "email": "new@example.com",
                "password": "secret123",
                "confirm_password": "secret123"
            },
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Акаунт для new_user створено!".encode("utf-8"), response.data)

        user = db.session.scalar(db.select(User).where(User.email == "new@example.com"))
        self.assertIsNotNone(user)
        self.assertEqual(user.username, "new_user")
        self.assertNotEqual(user.password, "secret123")
        self.assertTrue(user.check_password("secret123"))

    def test_user_registration_duplicate_email(self):
        """Реєстрація: помилка при повторному використанні email."""
        self._create_user(username="existing", email="dup@example.com")

        response = self.client.post(
            "/users/register",
            data={
                "username": "another_user",
                "email": "dup@example.com",
                "password": "secret123",
                "confirm_password": "secret123"
            },
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("вже існує".encode("utf-8"), response.data)

        users = db.session.scalars(db.select(User)).all()
        self.assertEqual(len(users), 1)

    def test_login_and_logout(self):
        """Авторизація: успішний вхід, доступ до захищених сторінок і вихід."""
        self._create_user(username="vasyl", email="vasyl@example.com", password="password123")

        login_resp = self.client.post(
            "/users/login",
            data={
                "email": "vasyl@example.com",
                "password": "password123",
                "remember": False
            },
            follow_redirects=True
        )
        self.assertEqual(login_resp.status_code, 200)
        self.assertIn("Ласкаво просимо, vasyl!".encode("utf-8"), login_resp.data)

        users_resp = self.client.get("/users/all")
        self.assertEqual(users_resp.status_code, 200)
        self.assertIn(b"vasyl@example.com", users_resp.data)

        logout_resp = self.client.get("/users/logout", follow_redirects=True)
        self.assertEqual(logout_resp.status_code, 200)
        self.assertIn("Ви вийшли з системи.".encode("utf-8"), logout_resp.data)

        account_resp = self.client.get("/users/account", follow_redirects=False)
        self.assertEqual(account_resp.status_code, 302)
        self.assertIn("/users/login", account_resp.location)

    def test_login_invalid_password(self):
        """Авторизація: відхилення входу при неправильному паролі."""
        self._create_user(username="vasyl", email="vasyl@example.com", password="password123")

        response = self.client.post(
            "/users/login",
            data={
                "email": "vasyl@example.com",
                "password": "wrongpassword"
            },
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Невірний email або пароль.".encode("utf-8"), response.data)


if __name__ == "__main__":
    unittest.main()