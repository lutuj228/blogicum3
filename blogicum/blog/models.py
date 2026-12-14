"""Модели данных блога."""

from django.contrib.auth import get_user_model
from django.db import models

from core.constants import FIELDS_MAX_LENGTH, STR_LENGTH
from core.models import PublishedAndCreatedAt

User = get_user_model()


class Category(PublishedAndCreatedAt):
    """Категория публикаций блога."""

    title = models.CharField('Заголовок', max_length=FIELDS_MAX_LENGTH)
    description = models.TextField('Описание')
    slug = models.SlugField(
        'Идентификатор',
        help_text='Идентификатор страницы для URL; разрешены символы '
                  'латиницы, цифры, дефис и подчёркивание.',
        unique=True
    )

    class Meta(PublishedAndCreatedAt.Meta):
        """Настройки модели категории."""

        verbose_name = 'категория'
        verbose_name_plural = 'Категории'

    def __str__(self) -> str:
        """Возвращает сокращённое название категории."""
        return self.title[:STR_LENGTH]


class Location(PublishedAndCreatedAt):
    """Местоположение, связанное с публикациями."""

    name = models.CharField('Название места', max_length=FIELDS_MAX_LENGTH)

    class Meta(PublishedAndCreatedAt.Meta):
        """Настройки модели местоположения."""

        verbose_name = 'местоположение'
        verbose_name_plural = 'Местоположения'

    def __str__(self) -> str:
        """Возвращает сокращённое название местоположения."""
        return self.name[:STR_LENGTH]


class Post(PublishedAndCreatedAt):
    """Публикация пользователя с датой, категорией и изображением."""

    title = models.CharField('Заголовок', max_length=FIELDS_MAX_LENGTH)
    text = models.TextField('Текст')
    pub_date = models.DateTimeField(
        'Дата и время публикации',
        help_text='Если установить дату и время в будущем — '
                  'можно делать отложенные публикации.'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name='Автор публикации',
    )
    location = models.ForeignKey(
        Location,
        blank=True, null=True,
        on_delete=models.SET_NULL,
        verbose_name='Местоположение'
    )
    category = models.ForeignKey(
        Category, null=True,
        on_delete=models.SET_NULL,
        verbose_name='Категория'
    )
    image = models.ImageField(
        'Изображение',
        blank=True,
        upload_to='post_images/'
    )

    class Meta:
        """Настройки связей, названий и сортировки публикаций."""

        default_related_name = 'posts'
        verbose_name = 'публикация'
        verbose_name_plural = 'Публикации'
        ordering = ('-pub_date',)

    def __str__(self) -> str:
        """Возвращает сокращённый заголовок публикации."""
        return self.title[:STR_LENGTH]


class Comment(models.Model):
    """Комментарий пользователя к публикации."""

    text = models.TextField()
    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name='comments'
    )
    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE
    )
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        """Сортировка комментариев от старых к новым."""

        ordering = ('created_at',)
