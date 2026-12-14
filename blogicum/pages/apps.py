"""Конфигурация приложения статических страниц."""

from django.apps import AppConfig


class PagesConfig(AppConfig):
    """Конфигурация статических страниц проекта."""

    default_auto_field = 'django.db.models.BigAutoField'
    name = 'pages'
