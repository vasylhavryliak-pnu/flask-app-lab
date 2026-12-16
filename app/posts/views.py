from datetime import datetime
from flask import render_template, redirect, url_for, flash, request, session
from app import db
from . import post_bp
from .models import Post
from .forms import PostForm


@post_bp.route("/post")
def list_posts():
    stmt = (
        db.select(Post)
        .where(Post.is_active.is_(True))
        .order_by(Post.posted.desc())
    )
    posts = db.session.scalars(stmt).all()
    return render_template("all_posts.html", posts=posts)


@post_bp.route("/post/create", methods=["GET", "POST"])
def create_post():
    form = PostForm()

    if form.validate_on_submit():
        current_author = session.get("username") or session.get("user") or "Anonymous"
        new_post = Post(
            title=form.title.data.strip(),
            content=form.content.data.strip(),
            category=form.category.data,
            posted=form.publish_date.data or datetime.utcnow(),
            is_active=form.enabled.data,
            author=str(current_author)[:20]
        )
        db.session.add(new_post)
        db.session.commit()
        flash("Пост успішно створено!", "success")
        return redirect(url_for("posts.list_posts"))

    if request.method == "POST":
        flash("Помилка валідації. Перевірте заповнені поля.", "danger")

    return render_template("add_post.html", form=form, page_title="Створити новий пост")


@post_bp.route("/post/<int:id>")
def detail_post(id):
    post = db.get_or_404(Post, id)
    return render_template("detail_post.html", post=post)


@post_bp.route("/post/<int:id>/update", methods=["GET", "POST"])
def update_post(id):
    post = db.get_or_404(Post, id)
    form = PostForm(obj=post)

    # Ручна ініціалізація полів, імена яких відрізняються у формі та моделі
    if request.method == "GET":
        form.publish_date.data = post.posted
        form.enabled.data = post.is_active

    if form.validate_on_submit():
        post.title = form.title.data.strip()
        post.content = form.content.data.strip()
        post.category = form.category.data
        post.posted = form.publish_date.data
        post.is_active = form.enabled.data
        db.session.commit()
        flash("Пост успішно оновлено!", "success")
        return redirect(url_for("posts.detail_post", id=post.id))

    if request.method == "POST":
        flash("Помилка при оновленні поста. Перевірте дані.", "danger")

    return render_template("add_post.html", form=form, post=post, page_title="Редагувати пост")


@post_bp.route("/post/<int:id>/delete", methods=["GET", "POST"])
def delete_post(id):
    post = db.get_or_404(Post, id)

    if request.method == "POST":
        db.session.delete(post)
        db.session.commit()
        flash(f"Пост «{post.title}» видалено!", "info")
        return redirect(url_for("posts.list_posts"))

    return render_template("delete_confirm.html", post=post)