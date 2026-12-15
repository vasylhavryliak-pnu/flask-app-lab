from flask import request, redirect, url_for, render_template, session, flash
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

    return render_template("profile.html", title="Profile", username=username)

@user_bp.route("/logout", methods=["GET", "POST"])
def logout():
    session.pop("username", None)
    flash("Ви вийшли з системи.", "info")
    return redirect(url_for("users.login"))