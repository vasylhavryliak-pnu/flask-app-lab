from datetime import datetime, timezone
from flask import render_template, redirect, url_for, flash, request, abort
from flask_login import login_required, current_user
from sqlalchemy.orm import joinedload, selectinload
from app import db
from app.utils import save_image, delete_uploaded_image, sanitize_html
from . import post_bp
from .models import Post, Tag, post_bookmarks
from .forms import PostForm


def _check_post_owner(post: Post) -> None:
    if post.user_id != current_user.id and not current_user.is_admin:
        abort(403)


@post_bp.route("/post")
def list_posts():
    tab = request.args.get("tab", "all")
    page = request.args.get("page", 1, type=int)

    if tab in ("following", "saved") and not current_user.is_authenticated:
        flash("Будь ласка, увійдіть, щоб переглянути цю стрічку.", "warning")
        return redirect(url_for("users.login"))

    stmt = (
        db.select(Post)
        .where(Post.is_active.is_(True))
        .options(joinedload(Post.user), selectinload(Post.tags))
    )

    if tab == "following":
        followed_ids = [u.id for u in current_user.following] + [current_user.id]
        stmt = stmt.where(Post.user_id.in_(followed_ids))
    elif tab == "saved":
        stmt = stmt.join(post_bookmarks, Post.id == post_bookmarks.c.post_id).where(
            post_bookmarks.c.user_id == current_user.id
        )

    stmt = stmt.order_by(Post.posted.desc())
    pagination = db.paginate(stmt, page=page, per_page=6, error_out=False)

    return render_template(
        "all_posts.html",
        posts=pagination.items,
        pagination=pagination,
        current_tab=tab
    )


@post_bp.route("/post/create", methods=["GET", "POST"])
@login_required
def create_post():
    form = PostForm()
    all_tags = db.session.scalars(db.select(Tag).order_by(Tag.name)).all()
    form.tags.choices = [(tag.id, tag.name) for tag in all_tags]

    if form.validate_on_submit():
        selected_tags = (
            db.session.scalars(db.select(Tag).where(Tag.id.in_(form.tags.data))).all()
            if form.tags.data
            else []
        )
        image_path = save_image(form.image.data, "posts", max_size=(1200, 800)) if form.image.data else None

        new_post = Post(
            title=form.title.data.strip(),
            content=sanitize_html(form.content.data),
            image=image_path,
            category=form.category.data,
            posted=form.publish_date.data or datetime.now(timezone.utc).replace(tzinfo=None),
            is_active=form.enabled.data,
            user_id=current_user.id,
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
@login_required
def update_post(id):
    post = db.get_or_404(Post, id)
    _check_post_owner(post)

    form = PostForm(obj=post)
    all_tags = db.session.scalars(db.select(Tag).order_by(Tag.name)).all()
    form.tags.choices = [(tag.id, tag.name) for tag in all_tags]

    if request.method == "GET":
        form.publish_date.data = post.posted
        form.enabled.data = post.is_active
        form.tags.data = [tag.id for tag in post.tags]

    if form.validate_on_submit():
        selected_tags = (
            db.session.scalars(db.select(Tag).where(Tag.id.in_(form.tags.data))).all()
            if form.tags.data
            else []
        )
        if form.image.data:
            new_image = save_image(form.image.data, "posts", max_size=(1200, 800))
            if new_image:
                delete_uploaded_image(post.image)
                post.image = new_image

        post.title = form.title.data.strip()
        post.content = sanitize_html(form.content.data)
        post.category = form.category.data
        post.posted = form.publish_date.data
        post.is_active = form.enabled.data
        post.tags = selected_tags
        db.session.commit()
        flash("Пост успішно оновлено!", "success")
        return redirect(url_for("posts.detail_post", id=post.id))

    if request.method == "POST":
        flash("Помилка при оновленні поста. Перевірте дані.", "danger")

    return render_template("add_post.html", form=form, post=post, page_title="Редагувати пост")


@post_bp.route("/post/<int:id>/delete", methods=["GET", "POST"])
@login_required
def delete_post(id):
    post = db.get_or_404(Post, id)
    _check_post_owner(post)

    if request.method == "POST":
        delete_uploaded_image(post.image)
        db.session.delete(post)
        db.session.commit()
        flash(f"Пост «{post.title}» видалено!", "info")
        return redirect(url_for("posts.list_posts"))

    return render_template("delete_confirm.html", post=post)