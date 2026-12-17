import os
import uuid
from flask import current_app
from flask_mail import Message
from PIL import Image
from app import mail
import nh3


def allowed_image(filename: str) -> bool:
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]


def save_image(file_storage, subfolder: str, max_size: tuple[int, int] = (800, 800)) -> str | None:
    """Валідує, змінює розмір і зберігає зображення у static/uploads/<subfolder>."""
    if not file_storage or not file_storage.filename:
        return None
    if not allowed_image(file_storage.filename):
        return None

    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    upload_dir = os.path.join(current_app.static_folder, "uploads", subfolder)
    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, filename)

    img = Image.open(file_storage)
    img.thumbnail(max_size)
    if ext in ("jpg", "jpeg") and img.mode in ("RGBA", "P"):
        img = img.convert("RGB")
    img.save(filepath, optimize=True, quality=85)

    return f"uploads/{subfolder}/{filename}"


def delete_uploaded_image(relative_path: str | None) -> None:
    """Видаляє старе завантажене зображення, якщо воно існує."""
    if not relative_path or not relative_path.startswith("uploads/"):
        return
    full_path = os.path.join(current_app.static_folder, relative_path)
    if os.path.exists(full_path):
        os.remove(full_path)


def send_notification_email(to_email: str, subject: str, body: str) -> None:
    """Логує та (якщо MAIL_SUPPRESS_SEND=False) надсилає email через Flask-Mail."""
    current_app.logger.info(
        "[EMAIL NOTIFICATION]\nTo: %s\nSubject: %s\nBody: %s",
        to_email,
        subject,
        body
    )
    if current_app.config.get("MAIL_SUPPRESS_SEND", True):
        return

    try:
        msg = Message(subject=subject, recipients=[to_email], body=body)
        mail.send(msg)
    except Exception as exc:
        current_app.logger.error("Не вдалося надіслати лист на %s: %s", to_email, exc)


ALLOWED_HTML_TAGS = {
    "p", "br", "strong", "em", "u", "s", "blockquote",
    "h1", "h2", "h3", "ol", "ul", "li", "a", "code", "pre"
}


def sanitize_html(html: str) -> str:
    """Очищує HTML від небезпечних тегів і атрибутів (захист від XSS)."""
    return nh3.clean(
        html or "",
        tags=ALLOWED_HTML_TAGS,
        attributes={"a": {"href", "target"}},
        url_schemes={"http", "https", "mailto"}
    )