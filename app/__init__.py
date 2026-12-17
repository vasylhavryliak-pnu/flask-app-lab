import os
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy.orm import DeclarativeBase
from .config import config_by_name


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)
migrate = Migrate()


def create_app(config_name=None):
    if config_name is None:
        config_name = os.environ.get("FLASK_ENV", "default")

    app = Flask(__name__)
    app.config.from_object(config_by_name[config_name])

    db.init_app(app)
    migrate.init_app(app, db)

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

    #from .posts import post_bp, models
    #app.register_blueprint(post_bp)

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    return app