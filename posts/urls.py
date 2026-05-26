from django.urls import path

from . import views

app_name = 'posts'

urlpatterns = [
    path('', views.home_view, name='home'),
    path('posts/new/', views.create_post_view, name='create'),
    path('posts/<int:pk>/', views.detail_view, name='detail'),
    path('posts/<int:pk>/like/', views.like_post_view, name='like'),
    path('posts/<int:pk>/save/', views.save_post_view, name='save'),
    path('users/<str:username>/', views.profile_view, name='profile'),
    path('api/posts/', views.PostListAPIView.as_view(), name='api_posts'),
]
