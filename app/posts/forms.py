from datetime import datetime, timezone
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import StringField, TextAreaField, BooleanField, SelectField, SubmitField, DateTimeLocalField, SelectMultipleField
from wtforms.validators import DataRequired, Length


class PostForm(FlaskForm):
    title = StringField(
        "Заголовок поста",
        validators=[
            DataRequired(message="Введіть заголовок поста."),
            Length(min=3, max=150, message="Довжина заголовка має бути від 3 до 150 символів.")
        ]
    )
    content = TextAreaField(
        "Текст публікації",
        validators=[DataRequired(message="Введіть текст публікації.")]
    )
    image = FileField(
        "Обкладинка поста (PNG, JPG, WEBP)",
        validators=[FileAllowed(["png", "jpg", "jpeg", "webp"], "Дозволені лише зображення.")]
    )
    category = SelectField(
        "Категорія",
        choices=[
            ("news", "Новини (News)"),
            ("publication", "Публікація (Publication)"),
            ("tech", "Технології (Tech)"),
            ("other", "Інше (Other)")
        ],
        validators=[DataRequired(message="Оберіть категорію.")]
    )
    publish_date = DateTimeLocalField(
        "Дата та час публікації",
        format="%Y-%m-%dT%H:%M",
        default=lambda: datetime.now(timezone.utc).replace(tzinfo=None),
        validators=[DataRequired(message="Вкажіть дату та час публікації.")]
    )
    tags = SelectMultipleField("Теги", coerce=int)
    enabled = BooleanField("Активний (відображати на сайті)", default=True)
    submit = SubmitField("Зберегти пост")

    
class CommentForm(FlaskForm):
    content = TextAreaField(
        "Коментар",
        render_kw={"rows": 3},
        validators=[
            DataRequired(message="Введіть текст коментаря."),
            Length(min=2, max=1000, message="Довжина коментаря має бути від 2 до 1000 символів.")
        ]
    )
    submit = SubmitField("Надіслати")