"""Маршруты публикаций, комментариев и профилей."""

from django.urls import path

from .views import (
    PostCreateView, PostDeleteView, PostUpdateView, add_comment,
    category_posts, delete_comment, edit_comment, edit_profile, index,
    post_detail, profile,
)


app_name = 'blog'


urlpatterns = [
    path('posts/<int:post_id>/', post_detail, name='post_detail'),
    path('category/<slug:category_slug>/', category_posts,
         name='category_posts'),
    path('', index, name='index'),
    path('profile/<str:username>/', profile, name='profile'),
    path('edit_profile/', edit_profile, name='edit_profile'),
    path('posts/create/', PostCreateView.as_view(), name='create_post'),
    path('posts/<int:post_id>/edit/', PostUpdateView.as_view(),
         name='edit_post'),
    path('posts/<int:post_id>/delete/', PostDeleteView.as_view(),
         name='delete_post'),
    path('posts/<int:post_id>/comment/', add_comment,
         name='add_comment'),
    path('posts/<int:post_id>/edit_comment/<int:comment_id>/',
         edit_comment, name='edit_comment'),
    path('posts/<int:post_id>/delete_comment/<int:comment_id>/',
         delete_comment, name='delete_comment'),
]
