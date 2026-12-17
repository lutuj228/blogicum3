"""Абстрактные модели для приложений проекта."""


from django.db import models


class PublishedAndCreatedAt(models.Model):
    """Общая модель с признаком публикации и датой создания."""

    is_published = models.BooleanField(
        'Опубликовано',
        default=True,
        help_text='Снимите галочку, чтобы скрыть публикацию.'
    )
    created_at = models.DateTimeField('Добавлено', auto_now_add=True,)

    class Meta:
        """Настройки абстрактной модели и сортировки."""

        abstract = True
        ordering = ('created_at',)
