import unittest
from datetime import datetime
from app import create_app, db
from app.posts.models import Post


class PostCRUDTestCase(unittest.TestCase):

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

    def test_create_post(self):
        """US01: створення нового поста через POST /post/create."""
        response = self.client.post(
            "/post/create",
            data={
                "title": "Новий пост про Flask",
                "content": "Детальний текст публікації про ORM SQLAlchemy 2.0.",
                "category": "tech",
                "enabled": "y",
                "publish_date": "2026-12-17T12:00"
            },
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Новий пост про Flask".encode("utf-8"), response.data)

        post = db.session.scalar(db.select(Post).where(Post.title == "Новий пост про Flask"))
        self.assertIsNotNone(post)
        self.assertEqual(post.category, "tech")
        self.assertEqual(post.author, "Anonymous")
        self.assertTrue(post.is_active)

    def test_list_posts(self):
        """US02: перегляд списку лише активних постів GET /post."""
        p1 = Post(title="Активний пост", content="Контент 1", category="news", is_active=True)
        p2 = Post(title="Прихований пост", content="Контент 2", category="other", is_active=False)
        db.session.add_all([p1, p2])
        db.session.commit()

        response = self.client.get("/post")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Активний пост".encode("utf-8"), response.data)
        self.assertNotIn("Прихований пост".encode("utf-8"), response.data)

    def test_view_post_detail(self):
        """US03: перегляд деталей конкретного поста GET /post/<id>."""
        post = Post(
            title="Детальний пост",
            content="Повний вміст статті для перегляду.",
            category="publication",
            author="Vasyl",
            posted=datetime(2026, 12, 17, 10, 30)
        )
        db.session.add(post)
        db.session.commit()

        response = self.client.get(f"/post/{post.id}")
        self.assertEqual(response.status_code, 200)
        self.assertIn("Детальний пост".encode("utf-8"), response.data)
        self.assertIn("Повний вміст статті для перегляду.".encode("utf-8"), response.data)
        self.assertIn(b"Vasyl", response.data)

    def test_update_post(self):
        """US04: редагування існуючого поста POST /post/<id>/update."""
        post = Post(title="Старий заголовок", content="Старий текст", category="other", is_active=True)
        db.session.add(post)
        db.session.commit()

        response = self.client.post(
            f"/post/{post.id}/update",
            data={
                "title": "Оновлений заголовок",
                "content": "Оновлений текст публікації.",
                "category": "news",
                "enabled": "y",
                "publish_date": "2026-12-18T15:00"
            },
            follow_redirects=True
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("Оновлений заголовок".encode("utf-8"), response.data)

        updated = db.session.get(Post, post.id)
        self.assertEqual(updated.title, "Оновлений заголовок")
        self.assertEqual(updated.category, "news")

    def test_delete_post(self):
        """US05: підтвердження (GET) та видалення поста (POST) /post/<id>/delete."""
        post = Post(title="Пост для видалення", content="Текст", category="other")
        db.session.add(post)
        db.session.commit()
        post_id = post.id

        get_resp = self.client.get(f"/post/{post_id}/delete")
        self.assertEqual(get_resp.status_code, 200)
        self.assertIn("Пост для видалення".encode("utf-8"), get_resp.data)

        post_resp = self.client.post(f"/post/{post_id}/delete", follow_redirects=True)
        self.assertEqual(post_resp.status_code, 200)
        self.assertIsNone(db.session.get(Post, post_id))

    def test_404_not_found(self):
        """US06: повернення статусу 404 при зверненні до неіснуючого поста."""
        response = self.client.get("/post/9999")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()