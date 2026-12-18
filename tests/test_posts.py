import unittest
from datetime import datetime
from app import create_app, db
from app.posts.models import Post
from app.users.models import User


class PostCRUDTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
            WTF_CSRF_ENABLED=False,
        )
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

        self.user = User(
            username="tester",
            email="tester@example.com",
            password=User.hash_password("pass123"),
            role="user",
        )
        db.session.add(self.user)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def login(self):
        return self.client.post(
            "/users/login",
            data={"email": "tester@example.com", "password": "pass123"},
            follow_redirects=True,
        )

    def test_create_post(self):
        """US01: створення нового поста через POST /post/create."""
        self.login()
        response = self.client.post(
            "/post/create",
            data={
                "title": "Новий пост про Flask",
                "content": "Текст нового поста",
                "category": "tech",
                "publish_date": "2026-12-17T10:30",
                "enabled": "y",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Новий пост про Flask".encode("utf-8"), response.data)

    def test_list_posts(self):
        """US02: перегляд списку лише активних постів GET /post."""
        active_post = Post(
            title="Активний пост",
            content="Контент 1",
            category="news",
            is_active=True,
            user_id=self.user.id,
        )
        inactive_post = Post(
            title="Чернетка",
            content="Контент 2",
            category="news",
            is_active=False,
            user_id=self.user.id,
        )
        db.session.add_all([active_post, inactive_post])
        db.session.commit()

        response = self.client.get("/post")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Активний пост".encode("utf-8"), response.data)
        self.assertNotIn("Чернетка".encode("utf-8"), response.data)

    def test_view_post_detail(self):
        """US03: перегляд деталей конкретного поста GET /post/<id>."""
        post = Post(
            title="Детальний пост",
            content="Повний текст поста",
            category="tech",
            is_active=True,
            posted=datetime(2026, 12, 17, 10, 30),
            user_id=self.user.id,
        )
        db.session.add(post)
        db.session.commit()

        response = self.client.get(f"/post/{post.id}")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Детальний пост".encode("utf-8"), response.data)

    def test_update_post(self):
        """US04: редагування існуючого поста POST /post/<id>/update."""
        self.login()
        post = Post(
            title="Старий заголовок",
            content="Старий текст",
            category="other",
            is_active=True,
            user_id=self.user.id,
        )
        db.session.add(post)
        db.session.commit()

        response = self.client.post(
            f"/post/{post.id}/update",
            data={
                "title": "Оновлений заголовок",
                "content": "Оновлений текст",
                "category": "tech",
                "publish_date": "2026-12-17T12:00",
                "enabled": "y",
            },
            follow_redirects=True,
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Оновлений заголовок".encode("utf-8"), response.data)

    def test_delete_post(self):
        """US05: підтвердження (GET) та видалення поста (POST) /post/<id>/delete."""
        self.login()
        post = Post(
            title="Пост для видалення",
            content="Текст",
            category="other",
            is_active=True,
            user_id=self.user.id,
        )
        db.session.add(post)
        db.session.commit()

        confirm_resp = self.client.get(f"/post/{post.id}/delete")
        self.assertEqual(confirm_resp.status_code, 200)

        delete_resp = self.client.post(
            f"/post/{post.id}/delete",
            follow_redirects=True,
        )
        self.assertEqual(delete_resp.status_code, 200)
        self.assertIsNone(db.session.get(Post, post.id))

    def test_404_not_found(self):
        """US06: повернення статусу 404 при зверненні до неіснуючого поста."""
        response = self.client.get("/post/99999")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()