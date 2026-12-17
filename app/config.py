import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Базова конфігурація для всіх середовищ."""
    SECRET_KEY = os.environ.get("SECRET_KEY", "9f8e7d6c5b4a3f2e1d0c9b8a7f6e5d4c")
    SQLALCHEMY_TRACK_MODIFICATIONS = False


class DevelopmentConfig(Config):
    """Конфігурація для розробки (використовується за замовчуванням)."""
    DEBUG = True
    #SQLALCHEMY_ECHO = True
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///data.sqlite")


class TestingConfig(Config):
    """Конфігурація для модульних тестів із БД у пам'яті."""
    TESTING = True
    WTF_CSRF_ENABLED = False
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"


class ProductionConfig(Config):
    """Конфігурація для продакшену."""
    DEBUG = False
    SQLALCHEMY_DATABASE_URI = os.environ.get("DATABASE_URL", "sqlite:///prod.sqlite")


config_by_name = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig
}