from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Regexp, Optional
from app import db
from .models import User
from flask_wtf.file import FileField, FileAllowed

class RegistrationForm(FlaskForm):
    username = StringField(
        "Ім'я користувача",
        validators=[
            DataRequired(message="Введіть ім'я користувача."),
            Length(min=4, max=16, message="Довжина має бути від 4 до 16 символів."),
            Regexp(
                r"^[A-Za-z][A-Za-z0-9_.]*$",
                message="Ім'я має починатися з літери і містити лише літери, цифри, крапки або підкреслення."
            )
        ]
    )
    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Введіть електронну пошту."),
            Email(message="Некоректний формат email.")
        ]
    )
    password = PasswordField(
        "Пароль",
        validators=[
            DataRequired(message="Введіть пароль."),
            Length(min=6, message="Пароль має містити щонайменше 6 символів.")
        ]
    )
    confirm_password = PasswordField(
        "Підтвердіть пароль",
        validators=[
            DataRequired(message="Повторіть пароль."),
            EqualTo("password", message="Паролі не збігаються.")
        ]
    )
    submit = SubmitField("Зареєструватися")

    def validate_username(self, username):
        user = db.session.scalar(db.select(User).where(User.username == username.data))
        if user:
            raise ValidationError(f"Користувач з іменем {username.data} вже існує.")

    def validate_email(self, email):
        user = db.session.scalar(db.select(User).where(User.email == email.data))
        if user:
            raise ValidationError(f"Користувач з таким емейлом {email.data} вже існує.")


class LoginForm(FlaskForm):
    email = StringField(
        "Email",
        validators=[
            DataRequired(message="Введіть email."),
            Email(message="Некоректний формат email.")
        ]
    )
    password = PasswordField(
        "Пароль",
        validators=[DataRequired(message="Введіть пароль.")]
    )
    remember = BooleanField("Запам'ятати мене")
    submit = SubmitField("Увійти")

class EditProfileForm(FlaskForm):
    bio = TextAreaField(
        "Про себе (біо)",
        validators=[Optional(), Length(max=500, message="Максимум 500 символів.")]
    )
    avatar = FileField(
        "Аватар (PNG, JPG, WEBP)",
        validators=[FileAllowed(["png", "jpg", "jpeg", "webp"], "Дозволені лише зображення.")]
    )
    submit = SubmitField("Зберегти зміни")