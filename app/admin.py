from flask import redirect, url_for, request, abort
from flask_admin import Admin, AdminIndexView, expose
from flask_admin.contrib.sqla import ModelView
from flask_admin.menu import MenuLink
from flask_login import current_user


class SecureAdminIndexView(AdminIndexView):
    def is_accessible(self):
        return current_user.is_authenticated and current_user.is_admin

    def inaccessible_callback(self, name, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for("users.login", next=request.url))
        abort(403)

    @expose("/")
    def index(self):
        from sqlalchemy import func
        from app import db
        from app.users.models import User
        from app.posts.models import Post, Comment, Tag

        users_count = db.session.scalar(db.select(func.count(User.id))) or 0
        posts_count = db.session.scalar(db.select(func.count(Post.id))) or 0
        comments_count = db.session.scalar(db.select(func.count(Comment.id))) or 0
        tags_count = db.session.scalar(db.select(func.count(Tag.id))) or 0

        return self.render(
            "admin/index.html",
            users_count=users_count,
            posts_count=posts_count,
            comments_count=comments_count,
            tags_count=tags_count,
        )


class SecureModelView(ModelView):
    def is_accessible(self):
        return current_user.is_authenticated and current_user.is_admin

    def inaccessible_callback(self, name, **kwargs):
        if not current_user.is_authenticated:
            return redirect(url_for("users.login", next=request.url))
        abort(403)


class UserAdminView(SecureModelView):
    can_create = False
    column_list = ("id", "username", "email", "role", "created_at")
    column_exclude_list = ("password",)
    form_excluded_columns = ("password", "posts", "comments", "following", "followers_list")
    column_searchable_list = ("username", "email")
    column_filters = ("role",)


class PostAdminView(SecureModelView):
    can_create = False
    column_list = ("id", "title", "category", "is_active", "user", "posted")
    column_searchable_list = ("title", "content")
    column_filters = ("category", "is_active")


class CommentAdminView(SecureModelView):
    can_create = False
    column_list = ("id", "user", "post", "content", "created_at")
    column_searchable_list = ("content",)


def init_admin(app, db):
    from app.users.models import User
    from app.posts.models import Post, Comment, Tag

    admin = Admin(
        app,
        name="Social Admin",
        index_view=SecureAdminIndexView(name="Головна", url="/admin")
    )
    admin.add_view(UserAdminView(User, db.session, name="Користувачі"))
    admin.add_view(PostAdminView(Post, db.session, name="Публікації"))
    admin.add_view(CommentAdminView(Comment, db.session, name="Коментарі"))
    admin.add_view(SecureModelView(Tag, db.session, name="Теги"))
    admin.add_link(MenuLink(name="← На сайт", url="/post"))
    admin.add_link(MenuLink(name="Вийти", url="/users/logout"))
    return admin