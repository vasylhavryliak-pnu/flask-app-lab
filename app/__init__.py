import logging
import os
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_mail import Mail
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import MetaData
from .config import config_by_name


class Base(DeclarativeBase):
    metadata = MetaData(naming_convention={
        "ix": "ix_%(column_0_label)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s"
    })


db = SQLAlchemy(model_class=Base)
migrate = Migrate()
bcrypt = Bcrypt()
mail = Mail()
login_manager = LoginManager()
login_manager.login_view = "users.login"
login_manager.login_message = "Будь ласка, увійдіть, щоб отримати доступ до цієї сторінки."
login_manager.login_message_category = "warning"


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "default")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )

    db.init_app(app)
    migrate.init_app(app, db)
    bcrypt.init_app(app)
    mail.init_app(app)
    login_manager.init_app(app)

    from .views import register_views
    register_views(app)

    from .users import user_bp
    app.register_blueprint(user_bp)

    from .products import product_bp
    app.register_blueprint(product_bp)

    from .products import views as product_views
    app.add_url_rule("/product", view_func=product_views.list_products)
    app.add_url_rule("/product/add", view_func=product_views.add_product, methods=["GET", "POST"])
    app.add_url_rule("/product/<int:product_id>", view_func=product_views.detail_product)
    app.add_url_rule("/product/<int:product_id>/edit", view_func=product_views.edit_product, methods=["GET", "POST"])
    app.add_url_rule("/product/<int:product_id>/delete", view_func=product_views.delete_product, methods=["POST"])

    from .products import models as product_models
    from .posts import post_bp, models as post_models
    app.register_blueprint(post_bp)
    from .users import models as user_models

    from .admin import init_admin
    init_admin(app, db)

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    return app