from datetime import datetime
from flask import render_template, redirect, url_for, flash, request
from app import db
from app.users.models import User
from . import post_bp
from .models import Post, Tag
from .forms import PostForm
from sqlalchemy.orm import joinedload, selectinload

@post_bp.route("/post")
def list_posts():
    stmt = (
        db.select(Post)
        .where(Post.is_active.is_(True))
        .options(
            joinedload(Post.user),
            selectinload(Post.tags)
        )
        .order_by(Post.posted.desc())
    )
    posts = db.session.scalars(stmt).unique().all()
    return render_template("all_posts.html", posts=posts)


@post_bp.route("/post/create", methods=["GET", "POST"])
def create_post():
    form = PostForm()
    authors = db.session.scalars(db.select(User).order_by(User.id)).all()
    form.author_id.choices = [(author.id, author.username) for author in authors]

    all_tags = db.session.scalars(db.select(Tag).order_by(Tag.name)).all()
    form.tags.choices = [(tag.id, tag.name) for tag in all_tags]

    if form.validate_on_submit():
        selected_tags = (
            db.session.scalars(db.select(Tag).where(Tag.id.in_(form.tags.data))).all()
            if form.tags.data
            else []
        )
        new_post = Post(
            title=form.title.data.strip(),
            content=form.content.data.strip(),
            category=form.category.data,
            posted=form.publish_date.data or datetime.utcnow(),
            is_active=form.enabled.data,
            user_id=form.author_id.data,
            tags=selected_tags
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
    authors = db.session.scalars(db.select(User).order_by(User.id)).all()
    form.author_id.choices = [(author.id, author.username) for author in authors]

    all_tags = db.session.scalars(db.select(Tag).order_by(Tag.name)).all()
    form.tags.choices = [(tag.id, tag.name) for tag in all_tags]

    if request.method == "GET":
        form.publish_date.data = post.posted
        form.enabled.data = post.is_active
        form.author_id.data = post.user_id
        form.tags.data = [tag.id for tag in post.tags]

    if form.validate_on_submit():
        selected_tags = (
            db.session.scalars(db.select(Tag).where(Tag.id.in_(form.tags.data))).all()
            if form.tags.data
            else []
        )
        post.title = form.title.data.strip()
        post.content = form.content.data.strip()
        post.category = form.category.data
        post.posted = form.publish_date.data
        post.is_active = form.enabled.data
        post.user_id = form.author_id.data
        post.tags = selected_tags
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