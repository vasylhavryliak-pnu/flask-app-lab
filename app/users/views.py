from flask import request, redirect, url_for, render_template, session, flash, make_response
from . import user_bp

USERS_DB = {
    "user1": "12345",
    "admin": "admin"
}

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

@user_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        if username in USERS_DB and USERS_DB[username] == password:
            session["username"] = username
            flash("Ви успішно увійшли в систему!", "success")
            return redirect(url_for("users.profile"))
        else:
            flash("Wrong data! Try again!", "danger")
            return redirect(url_for("users.login"))

    return render_template("login.html", title="Login")

@user_bp.route("/profile")
def profile():
    username = session.get("username")
    if not username:
        flash("Будь ласка, увійдіть у систему для перегляду профілю!", "warning")
        return redirect(url_for("users.login"))

    theme = request.cookies.get("theme", "light")

    return render_template(
        "profile.html",
        title="Profile",
        username=username,
        cookies=request.cookies,
        theme=theme
    )

@user_bp.route("/logout", methods=["GET", "POST"])
def logout():
    session.pop("username", None)
    flash("Ви вийшли з системи.", "info")
    return redirect(url_for("users.login"))

@user_bp.route("/add_cookie", methods=["POST"])
def add_cookie():
    if "username" not in session:
        flash("Спочатку увійдіть у систему!", "warning")
        return redirect(url_for("users.login"))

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
def delete_cookie():
    if "username" not in session:
        flash("Спочатку увійдіть у систему!", "warning")
        return redirect(url_for("users.login"))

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
def delete_all_cookies():
    if "username" not in session:
        flash("Спочатку увійдіть у систему!", "warning")
        return redirect(url_for("users.login"))

    resp = make_response(redirect(url_for("users.profile")))
    deleted_count = 0
    for key in request.cookies:
        if key != "session":
            resp.delete_cookie(key)
            deleted_count += 1

    flash(f"Усі користувацькі кукі ({deleted_count} шт.) видалено!", "info")
    return resp

@user_bp.route("/set_theme/<string:theme>")
def set_theme(theme):
    if "username" not in session:
        flash("Спочатку увійдіть у систему!", "warning")
        return redirect(url_for("users.login"))

    if theme not in ("light", "dark"):
        flash("Невідома кольорова схема!", "danger")
        return redirect(url_for("users.profile"))

    resp = make_response(redirect(url_for("users.profile")))
    resp.set_cookie("theme", theme, max_age=60 * 60 * 24 * 30)
    theme_name = "темну" if theme == "dark" else "світлу"
    flash(f"Кольорову схему змінено на {theme_name}!", "info")
    return resp