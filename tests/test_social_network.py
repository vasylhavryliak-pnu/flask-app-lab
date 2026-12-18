import unittest
from datetime import datetime, timezone
from app import create_app, db
from app.users.models import User
from app.posts.models import Post, Comment


class SocialNetworkTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app("testing")
        self.app.config.update(
            TESTING=True,
            SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
            WTF_CSRF_ENABLED=False,
            MAIL_SUPPRESS_SEND=True,
        )
        self.client = self.app.test_client()
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()

        self.user1 = User(
            username="alice",
            email="alice@example.com",
            password=User.hash_password("pass123"),
            role="user",
        )
        self.user2 = User(
            username="bob",
            email="bob@example.com",
            password=User.hash_password("pass123"),
            role="user",
        )
        self.admin = User(
            username="admin_u",
            email="admin@example.com",
            password=User.hash_password("pass123"),
            role="admin",
        )
        db.session.add_all([self.user1, self.user2, self.admin])
        db.session.commit()

        self.post = Post(
            title="Test Post",
            content="<p>Hello <b>world</b></p>",
            category="tech",
            posted=datetime.now(timezone.utc).replace(tzinfo=None),
            is_active=True,
            user_id=self.user1.id,
        )
        db.session.add(self.post)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()

    def login(self, email, password="pass123"):
        return self.client.post(
            "/users/login",
            data={"email": email, "password": password},
            follow_redirects=True,
        )

    def test_public_profile_accessible_for_guest(self):
        resp = self.client.get(f"/users/{self.user1.username}")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"alice", resp.data)

    def test_follow_and_unfollow_toggle(self):
        self.login("bob@example.com")
        resp = self.client.post(
            f"/users/{self.user1.id}/follow",
            headers={"X-Requested-With": "fetch"},
        )
        self.assertEqual(resp.status_code, 200)
        data = resp.get_json()
        self.assertTrue(data["following"])
        self.assertEqual(data["followers_count"], 1)

        resp = self.client.post(
            f"/users/{self.user1.id}/follow",
            headers={"X-Requested-With": "fetch"},
        )
        data = resp.get_json()
        self.assertFalse(data["following"])
        self.assertEqual(data["followers_count"], 0)

    def test_create_post_sanitizes_xss(self):
        self.login("alice@example.com")
        resp = self.client.post(
            "/post/create",
            data={
                "title": "XSS Check",
                "category": "news",
                "publish_date": "2026-12-18T10:00",
                "content": '<p>Safe</p><script>alert("xss")</script>',
                "enabled": "y",
            },
            follow_redirects=True,
        )
        self.assertEqual(resp.status_code, 200)
        created = db.session.scalar(db.select(Post).where(Post.title == "XSS Check"))
        self.assertIsNotNone(created)
        self.assertNotIn("<script>", created.content)
        self.assertIn("Safe", created.content)

    def test_foreign_user_cannot_edit_post(self):
        self.login("bob@example.com")
        resp = self.client.get(f"/post/{self.post.id}/update")
        self.assertEqual(resp.status_code, 403)

    def test_admin_can_access_admin_and_edit_foreign_post(self):
        self.login("admin@example.com")
        self.assertEqual(self.client.get("/admin/").status_code, 200)
        self.assertEqual(self.client.get(f"/post/{self.post.id}/update").status_code, 200)

    def test_regular_user_blocked_from_admin(self):
        self.login("bob@example.com")
        self.assertEqual(self.client.get("/admin/").status_code, 403)

    def test_guest_redirected_from_admin(self):
        resp = self.client.get("/admin/")
        self.assertEqual(resp.status_code, 302)
        self.assertIn("/users/login", resp.location)

    def test_ajax_like_and_bookmark(self):
        self.login("bob@example.com")
        like_resp = self.client.post(f"/api/posts/{self.post.id}/like")
        self.assertEqual(like_resp.status_code, 200)
        self.assertTrue(like_resp.get_json()["liked"])
        self.assertEqual(like_resp.get_json()["likes_count"], 1)

        bm_resp = self.client.post(f"/api/posts/{self.post.id}/bookmark")
        self.assertEqual(bm_resp.status_code, 200)
        self.assertTrue(bm_resp.get_json()["bookmarked"])

    def test_comment_crud_and_permissions(self):
        self.login("bob@example.com")
        self.client.post(
            f"/post/{self.post.id}/comments",
            data={"content": "Nice post!"},
            follow_redirects=True,
        )
        comment = db.session.scalar(db.select(Comment))
        self.assertIsNotNone(comment)
        self.assertEqual(comment.content, "Nice post!")

        self.client.post(
            f"/comments/{comment.id}/edit",
            data={"content": "Updated comment"},
            follow_redirects=True,
        )
        self.assertEqual(comment.content, "Updated comment")

        self.client.post(f"/comments/{comment.id}/delete", follow_redirects=True)
        self.assertIsNone(db.session.get(Comment, comment.id))

    def test_search_finds_user_and_post(self):
        resp = self.client.get("/search?q=Test")
        self.assertEqual(resp.status_code, 200)
        self.assertIn(b"Test Post", resp.data)


if __name__ == "__main__":
    unittest.main()