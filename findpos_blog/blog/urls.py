from django.urls import path, include
from .views import PostList, PostAutoCreate, PostDetail, UserList, UserDetail, UserCreate, PostCreate, UserProfile, OwnerPostList, UsersPostList
app_name = 'blog'

urlpatterns = [
    path("", PostList.as_view(), name='post-list'),
    path("autocreate/", PostAutoCreate.as_view(), name='post-auto-create'),
    path("post/create/", PostCreate.as_view(), name='post-create'),
    path("post/<int:pk>/", PostDetail.as_view(), name='post-detail'),
    path("users/", UserList.as_view(), name='user-list'),
    path("user/<int:pk>", UserDetail.as_view(), name='user-detail'),
    path("profile/<int:pk>", UserProfile.as_view(), name='user-profile'),
    path("user/create/", UserCreate.as_view(), name='user-create'),
    path("post/me/", OwnerPostList.as_view(), name='user-post'),
    path("posts/<str:username>", UsersPostList.as_view(), name='users-post')
]