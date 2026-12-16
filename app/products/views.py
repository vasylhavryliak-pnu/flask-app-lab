import os
import uuid
from flask import render_template, abort, redirect, url_for, flash, request
from werkzeug.utils import secure_filename
from . import product_bp
from .forms import ProductForm
from .db import (
    get_all_products,
    get_product_by_id,
    create_product,
    update_product,
    delete_product_by_id
)

UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "static", "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def save_uploaded_image(file_storage):
    """Зберігає файл із UUID-іменем у static/uploads/ і повертає відносний шлях."""
    if not file_storage or not file_storage.filename:
        return None
    original_name = secure_filename(file_storage.filename)
    ext = os.path.splitext(original_name)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(UPLOAD_FOLDER, unique_filename)
    file_storage.save(file_path)
    return f"uploads/{unique_filename}"


def remove_image_file(relative_path):
    """Видаляє старий файл зображення з диска, якщо він існує."""
    if not relative_path:
        return
    full_path = os.path.join(os.path.dirname(__file__), "static", relative_path)
    if os.path.exists(full_path):
        os.remove(full_path)


@product_bp.route("/")
def list_products():
    products = get_all_products()
    return render_template("products.html", products=products)


@product_bp.route("/<int:product_id>")
def detail_product(product_id):
    product = get_product_by_id(product_id)
    if product is None:
        abort(404)
    return render_template("detail_product.html", product=product)


@product_bp.route("/add", methods=["GET", "POST"])
def add_product():
    form = ProductForm()

    if form.validate_on_submit():
        image_rel_path = save_uploaded_image(form.image.data)
        create_product({
            "name": form.name.data.strip(),
            "content": form.content.data.strip(),
            "price": form.price.data,
            "category": form.category.data,
            "quantity": form.quantity.data,
            "image": image_rel_path
        })
        flash(f"Товар '{form.name.data}' успішно додано!", "success")
        return redirect(url_for("products.list_products"))

    if request.method == "POST":
        flash("Помилка валідації. Перевірте введені дані товару.", "danger")

    return render_template("product_form.html", form=form, page_title="Додати новий товар")


@product_bp.route("/<int:product_id>/edit", methods=["GET", "POST"])
def edit_product(product_id):
    product = get_product_by_id(product_id)
    if product is None:
        abort(404)

    form = ProductForm(data=product)

    if form.validate_on_submit():
        image_rel_path = product.get("image")
        if form.image.data and form.image.data.filename:
            remove_image_file(image_rel_path)
            image_rel_path = save_uploaded_image(form.image.data)

        update_product(product_id, {
            "name": form.name.data.strip(),
            "content": form.content.data.strip(),
            "price": form.price.data,
            "category": form.category.data,
            "quantity": form.quantity.data,
            "image": image_rel_path
        })
        flash(f"Товар '{form.name.data}' успішно оновлено!", "success")
        return redirect(url_for("products.detail_product", product_id=product_id))

    if request.method == "POST":
        flash("Помилка при оновленні товару. Перевірте поля форми.", "danger")

    return render_template(
        "product_form.html",
        form=form,
        product=product,
        page_title=f"Редагувати товар: {product['name']}"
    )


@product_bp.route("/<int:product_id>/delete", methods=["POST"])
def delete_product(product_id):
    product = get_product_by_id(product_id)
    if product is None:
        abort(404)

    remove_image_file(product.get("image"))
    delete_product_by_id(product_id)
    flash(f"Товар '{product['name']}' видалено!", "info")
    return redirect(url_for("products.list_products"))