"""Статические страницы и обработчики ошибок HTTP."""

from django.shortcuts import render
from django.views.generic import TemplateView


class AboutView(TemplateView):
    """Отображение страницы информации о проекте."""

    template_name = 'pages/about.html'


class RulesView(TemplateView):
    """Отображение страницы правил проекта."""

    template_name = 'pages/rules.html'


def page_not_found(request, exception):
    """Возвращает страницу ошибки 404."""
    return render(request, 'pages/404.html', status=404)


def csrf_failure(request, reason=''):
    """Возвращает страницу ошибки проверки CSRF."""
    return render(request, 'pages/403csrf.html', status=403)


def fail_500(request):
    """Возвращает страницу внутренней ошибки сервера."""
    return render(request, 'pages/500.html', status=500)
