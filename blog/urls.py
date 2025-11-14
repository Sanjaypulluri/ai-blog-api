from django.urls import path
from . import views

urlpatterns = [
  path('posts/', views.blog_post_list, name='blog-post-list'),
  path('posts/<int:pk>/', views.blog_post_detail, name='blog-post-detail'),
]