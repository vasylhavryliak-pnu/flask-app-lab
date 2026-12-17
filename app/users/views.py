from flask import request, redirect, url_for, render_template, flash, make_response, abort, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from . import user_bp
from .models import User
from .forms import RegistrationForm, LoginForm, EditProfileForm
from app.posts.models import Post
from app.utils import save_image, delete_uploaded_image, send_notification_email


@user_bp.route("/hi/<string:name>")
def greetings(name):
    name = name.upper()
    age = request.args.get("age", None, int)
    return render_template("hi.html", name=name, age=age)


@user_bp.route("/admin")
def admin():
    to_url = url_for("users.greetings", name="administrator", age=45, _external=True)
    print(to_url)
    return redirect(to_url)


@user_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("users.account"))

    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data.strip(),
            email=form.email.data.strip().lower(),
            password=User.hash_password(form.password.data)
        )
        db.session.add(user)
        db.session.commit()
        flash(f"Акаунт для {user.username} створено! Тепер ви можете увійти.", "success")
        return redirect(url_for("users.login"))

    return render_template("register.html", form=form, title="Реєстрація")


@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("users.account"))

    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = db.session.scalar(db.select(User).where(User.email == email))

        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash("Ви успішно увійшли в систему!", "success")
            next_page = request.args.get("next")
            return redirect(next_page or url_for("users.account"))

        flash("Невірний email або пароль.", "danger")

    return render_template("login.html", form=form, title="Вхід")


@user_bp.route("/logout", methods=["GET", "POST"])
def logout():
    logout_user()
    flash("Ви вийшли з системи.", "info")
    return redirect(url_for("users.login"))


@user_bp.route("/account")
@login_required
def account():
    return render_template("account.html", title="Акаунт", user=current_user)


@user_bp.route("/all")
@login_required
def list_users():
    users = db.session.scalars(db.select(User).order_by(User.id)).all()
    return render_template("users_list.html", title="Користувачі", users=users)


@user_bp.route("/profile")
@login_required
def profile():
    theme = request.cookies.get("theme", "light")
    return render_template(
        "profile.html",
        title="Profile",
        username=current_user.username,
        cookies=request.cookies,
        theme=theme
    )


@user_bp.route("/add_cookie", methods=["POST"])
@login_required
def add_cookie():
    key = request.form.get("cookie_key", "").strip()
    value = request.form.get("cookie_value", "").strip()
    max_age_raw = request.form.get("cookie_max_age", "").strip()

    if not key:
        flash("Введіть ключ кукі!", "danger")
        return redirect(url_for("users.profile"))

    max_age = int(max_age_raw) if max_age_raw.isdigit() else None
    resp = make_response(redirect(url_for("users.profile")))
    resp.set_cookie(key, value, max_age=max_age)
    flash(f"Кукі '{key}' успішно додано!", "success")
    return resp


@user_bp.route("/delete_cookie", methods=["POST"])
@login_required
def delete_cookie():
    key = request.form.get("delete_key", "").strip()

    if not key:
        flash("Введіть ключ кукі для видалення!", "warning")
        return redirect(url_for("users.profile"))

    if key == "session":
        flash("Не можна видалити системну кукі сесії!", "danger")
        return redirect(url_for("users.profile"))

    resp = make_response(redirect(url_for("users.profile")))
    if key in request.cookies:
        resp.delete_cookie(key)
        flash(f"Кукі '{key}' успішно видалено!", "success")
    else:
        flash(f"Кукі з ключем '{key}' не знайдено.", "warning")

    return resp


@user_bp.route("/delete_all_cookies", methods=["POST"])
@login_required
def delete_all_cookies():
    resp = make_response(redirect(url_for("users.profile")))
    deleted_count = 0
    for key in request.cookies:
        if key != "session":
            resp.delete_cookie(key)
            deleted_count += 1

    flash(f"Усі користувацькі кукі ({deleted_count} шт.) видалено!", "info")
    return resp


@user_bp.route("/set_theme/<string:theme>")
@login_required
def set_theme(theme):
    if theme not in ("light", "dark"):
        flash("Невідома кольорова схема!", "danger")
        return redirect(url_for("users.profile"))

    resp = make_response(redirect(url_for("users.profile")))
    resp.set_cookie("theme", theme, max_age=60 * 60 * 24 * 30)
    theme_name = "темну" if theme == "dark" else "світлу"
    flash(f"Кольорову схему змінено на {theme_name}!", "info")
    return resp


@user_bp.route("/<string:username>")
def public_profile(username):
    """Публічний профіль користувача (доступний і гостям)."""
    user = db.session.scalar(db.select(User).where(User.username == username))
    if not user:
        abort(404)

    posts = db.session.scalars(
        db.select(Post)
        .where(Post.user_id == user.id, Post.is_active.is_(True))
        .order_by(Post.posted.desc())
    ).all()

    is_following = current_user.is_authenticated and current_user.is_following(user)
    return render_template(
        "public_profile.html",
        title=f"Профіль {user.username}",
        profile_user=user,
        posts=posts,
        is_following=is_following
    )


@user_bp.route("/profile/edit", methods=["GET", "POST"])
@login_required
def edit_profile():
    """Редагування біо та завантаження аватара."""
    form = EditProfileForm(obj=current_user)
    if form.validate_on_submit():
        current_user.bio = form.bio.data.strip() if form.bio.data else None

        if form.avatar.data:
            new_avatar = save_image(form.avatar.data, "avatars", max_size=(300, 300))
            if new_avatar:
                delete_uploaded_image(current_user.avatar)
                current_user.avatar = new_avatar
            else:
                flash("Некоректний формат зображення.", "danger")
                return render_template("edit_profile.html", form=form, title="Редагування профілю")

        db.session.commit()
        flash("Профіль оновлено!", "success")
        return redirect(url_for("users.public_profile", username=current_user.username))

    return render_template("edit_profile.html", form=form, title="Редагування профілю")


@user_bp.route("/<int:user_id>/follow", methods=["POST"])
@login_required
def toggle_follow(user_id):
    """Підписка / відписка від користувача (JSON для AJAX або редирект)."""
    target = db.session.get(User, user_id)
    if not target:
        abort(404)
    if target.id == current_user.id:
        flash("Не можна підписатися на самого себе.", "warning")
        return redirect(url_for("users.public_profile", username=target.username))

    if current_user.is_following(target):
        current_user.unfollow(target)
        following = False
    else:
        current_user.follow(target)
        following = True
        send_notification_email(
            to_email=target.email,
            subject="Новий підписник!",
            body=f"Користувач {current_user.username} підписався на вас."
        )

    db.session.commit()

    if request.headers.get("X-Requested-With") == "fetch":
        return jsonify({
            "following": following,
            "followers_count": len(target.followers_list)
        })

    flash(
        f"Ви підписалися на {target.username}." if following else f"Ви відписалися від {target.username}.",
        "info"
    )
    return redirect(url_for("users.public_profile", username=target.username))