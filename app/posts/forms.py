from datetime import datetime
from flask_wtf import FlaskForm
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
        render_kw={"rows": 6},
        validators=[
            DataRequired(message="Введіть текст публікації.")
        ]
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
        default=datetime.utcnow,
        validators=[DataRequired(message="Вкажіть дату та час публікації.")]
    )
    enabled = BooleanField(
        "Активний (відображати на сайті)",
        default=True
    )
    submit = SubmitField("Зберегти пост")
    author_id = SelectField(
        "Автор",
        coerce=int,
        validators=[DataRequired(message="Оберіть автора.")]
    )
    tags = SelectMultipleField(
        "Теги",
        coerce=int
    )