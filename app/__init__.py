from flask import Flask

app = Flask(__name__)
app.config.from_pyfile("../config.py")

from . import views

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