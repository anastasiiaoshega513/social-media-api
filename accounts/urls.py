from django.urls import path

from accounts.views import (
    CreateUserView,
    ManageUserView,
    FollowUserView,
    UserDetailView,
)

urlpatterns = [
    path("<int:pk>/", UserDetailView.as_view(), name="user_detail"),
    path("<int:pk>/follow/", FollowUserView.as_view(), name="follow"),
    path("register/", CreateUserView.as_view(), name="create"),
    path("me/", ManageUserView.as_view(), name="manage"),
]

app_name = "accounts"
