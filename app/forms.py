from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Regexp


class ContactForm(FlaskForm):
    name = StringField(
        "Name",
        validators=[
            DataRequired(message="Ім'я є обов'язковим полем."),
            Length(min=4, max=10, message="Довжина імені має бути від 4 до 10 символів.")
        ]
    )
    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Електронна пошта є обов'язковою."),
            Email(message="Введіть коректну адресу електронної пошти.")
        ]
    )
    phone = StringField(
        "Phone",
        validators=[
            DataRequired(message="Номер телефону є обов'язковим."),
            Regexp(
                r"^\+380\d{9}$",
                message="Номер телефону має бути у форматі +380XXXXXXXXX (9 цифр після +380)."
            )
        ]
    )
    subject = SelectField(
        "Subject",
        choices=[
            ("general", "Загальне питання"),
            ("cooperation", "Пропозиція співпраці"),
            ("project", "Замовлення проєкту"),
            ("other", "Інше")
        ],
        validators=[DataRequired(message="Оберіть тему звернення.")]
    )
    message = TextAreaField(
        "Message",
        validators=[
            DataRequired(message="Повідомлення не може бути порожнім."),
            Length(max=500, message="Максимальна довжина повідомлення — 500 символів.")
        ]
    )
    submit = SubmitField("Send Message")