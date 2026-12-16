from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileSize
from wtforms import StringField, TextAreaField, FloatField, SelectField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Length, NumberRange, ValidationError


def validate_two_decimals(form, field):
    if field.data is not None:
        if round(field.data, 2) != field.data:
            raise ValidationError("Ціна повинна містити не більше двох знаків після коми.")


class ProductForm(FlaskForm):
    name = StringField(
        "Назва товару",
        validators=[
            DataRequired(message="Введіть назву товару."),
            Length(min=3, max=100, message="Назва товару має містити мінімум 3 символи.")
        ]
    )
    content = TextAreaField(
        "Опис товару",
        render_kw={"rows": 5, "cols": 40},
        validators=[
            DataRequired(message="Введіть опис товару.")
        ]
    )
    price = FloatField(
        "Ціна ($)",
        validators=[
            DataRequired(message="Введіть ціну товару."),
            NumberRange(min=0.01, message="Ціна має бути додатним числом (більше 0)."),
            validate_two_decimals
        ]
    )
    category = SelectField(
        "Категорія",
        choices=[
            ("Laptops", "Ноутбуки (Laptops)"),
            ("Smartphones", "Смартфони (Smartphones)"),
            ("Desktops", "ПК (Desktops)"),
            ("Accessories", "Аксесуари (Accessories)")
        ],
        validators=[DataRequired(message="Оберіть категорію товару.")]
    )
    quantity = IntegerField(
        "Кількість одиниць",
        validators=[
            NumberRange(min=0, message="Кількість не може бути від'ємною.")
        ],
        default=0
    )
    image = FileField(
        "Зображення товару (PNG, JPG, JPEG до 2 МБ)",
        validators=[
            FileAllowed(["png", "jpg", "jpeg"], message="Дозволені лише формати PNG, JPG або JPEG."),
            FileSize(max_size=2 * 1024 * 1024, message="Максимальний розмір файлу — 2 МБ.")
        ]
    )
    submit = SubmitField("Зберегти товар")