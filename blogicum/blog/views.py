"""Представления публикаций, комментариев и профилей."""

from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.paginator import Paginator
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils.timezone import now
from django.views.generic import CreateView, DeleteView, UpdateView

from core.constants import POSTS_BY_PAGE

from .forms import CommentForm, PostForm, UserEditForm
from .models import Category, Comment, Post


User = get_user_model()


def filtered_select_posts(posts):
    """Возвращает видимые посты с количеством комментариев."""
    return posts.select_related(
        'author', 'category', 'location'
    ).filter(
        is_published=True,
        pub_date__lte=now(),
        category__is_published=True,
    ).annotate(
        comment_count=Count('comments')
    ).order_by('-pub_date')


def index(request):
    """Отображает главную страницу с пагинацией публикаций."""
    post_list = filtered_select_posts(Post.objects)
    paginator = Paginator(post_list, POSTS_BY_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))
    context = {
        'page_obj': page_obj
    }
    return render(request, 'blog/index.html', context)


def post_detail(request, post_id):
    """Отображает доступную публикацию и её комментарии."""
    post = get_object_or_404(Post, id=post_id)
    if post.author != request.user:
        post = get_object_or_404(
            filtered_select_posts(Post.objects),
            id=post_id
        )
    context = {
        'post': post,
        'form': CommentForm(),
        'comments': post.comments.select_related('author'),
    }
    return render(request, 'blog/detail.html', context)


def category_posts(request, category_slug):
    """Отображает опубликованные посты выбранной категории."""
    category = get_object_or_404(
        Category,
        slug=category_slug,
        is_published=True
    )
    post_list = filtered_select_posts(category.posts)
    paginator = Paginator(post_list, POSTS_BY_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'blog/category.html', {
        'page_obj': page_obj,
        'category': category
    })


def profile(request, username):
    """Отображает профиль и доступные публикации пользователя."""
    profile = get_object_or_404(User, username=username)
    if request.user == profile:
        post_list = profile.posts.select_related(
            'author', 'category', 'location'
        ).annotate(
            comment_count=Count('comments')
        ).order_by('-pub_date')
    else:
        post_list = filtered_select_posts(profile.posts)
    paginator = Paginator(post_list, POSTS_BY_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))
    context = {
        'profile': profile,
        'page_obj': page_obj
    }
    return render(request, 'blog/profile.html', context)


@login_required
def edit_profile(request):
    """Обрабатывает редактирование собственного профиля."""
    form = UserEditForm(
        request.POST or None,
        instance=request.user
    )
    context = {
        'form': form
    }
    if form.is_valid():
        form.save()
        return redirect('blog:profile', username=request.user.username)
    return render(request, 'blog/user.html', context)


class PostCreateView(LoginRequiredMixin, CreateView):
    """Создание публикации авторизованным пользователем."""

    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'

    def form_valid(self, form):
        """Назначает автора и сохраняет публикацию."""
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        """Возвращает адрес профиля автора."""
        return reverse(
            'blog:profile',
            kwargs={'username': self.request.user.username}
        )


class PostUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование публикации её автором."""

    model = Post
    form_class = PostForm
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'

    def dispatch(self, request, *args, **kwargs):
        """Проверяет авторство перед обработкой запроса."""
        if request.user.is_authenticated:
            post = self.get_object()
            if post.author != request.user:
                return redirect('blog:post_detail', post_id=post.pk)
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        """Возвращает адрес изменённой публикации."""
        return reverse(
            'blog:post_detail',
            kwargs={'post_id': self.object.pk}
        )


class PostDeleteView(LoginRequiredMixin, DeleteView):
    """Удаление публикации её автором с подтверждением."""

    model = Post
    template_name = 'blog/create.html'
    pk_url_kwarg = 'post_id'
    success_url = reverse_lazy('blog:index')

    def dispatch(self, request, *args, **kwargs):
        """Проверяет авторство перед удалением публикации."""
        if request.user.is_authenticated:
            post = self.get_object()
            if post.author != request.user:
                return redirect('blog:post_detail', post_id=post.pk)

        return super().dispatch(request, *args, **kwargs)


@login_required
def add_comment(request, post_id):
    """Создаёт комментарий к доступной публикации."""
    post = get_object_or_404(
        filtered_select_posts(Post.objects),
        pk=post_id
    )
    form = CommentForm(request.POST)
    if form.is_valid():
        comment = form.save(commit=False)
        comment.author = request.user
        comment.post = post
        comment.save()
    return redirect('blog:post_detail', post_id=post_id)


@login_required
def edit_comment(request, post_id, comment_id):
    """Обрабатывает редактирование комментария его автором."""
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        post_id=post_id
    )

    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    form = CommentForm(request.POST or None, instance=comment)

    if form.is_valid():
        form.save()
        return redirect('blog:post_detail', post_id=post_id)

    context = {
        'form': form,
        'comment': comment,
    }
    return render(request, 'blog/comment.html', context)


@login_required
def delete_comment(request, post_id, comment_id):
    """Подтверждает и обрабатывает удаление своего комментария."""
    comment = get_object_or_404(
        Comment,
        pk=comment_id,
        post_id=post_id
    )

    if comment.author != request.user:
        return redirect('blog:post_detail', post_id=post_id)

    if request.method == 'POST':
        comment.delete()
        return redirect('blog:post_detail', post_id=post_id)

    context = {
        'comment': comment,
    }
    return render(request, 'blog/comment.html', context)
