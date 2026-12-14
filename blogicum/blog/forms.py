"""Формы публикаций, комментариев и профиля пользователя."""

from django import forms

from .models import Comment, Post, User


class UserEditForm(forms.ModelForm):
    """Форма редактирования профиля пользователя."""

    class Meta:
        """Модель и доступные для редактирования поля."""

        model = User
        fields = ('first_name', 'last_name', 'username', 'email')


class PostForm(forms.ModelForm):
    """Форма создания и редактирования публикации."""

    class Meta:
        """Модель публикации и поля формы."""

        model = Post
        fields = ('title', 'text', 'pub_date',
                  'category', 'location', 'image')


class CommentForm(forms.ModelForm):
    """Форма создания и редактирования комментария."""

    class Meta:
        """Модель комментария и поле его текста."""

        model = Comment
        fields = ('text',)
