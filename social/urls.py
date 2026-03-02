from django.urls import include, path
from rest_framework import routers

from social.views import PostViewSet, CommentViewSet

router = routers.DefaultRouter()
router.register("posts", PostViewSet, basename="post")
router.register("comments", CommentViewSet, basename="comment")

urlpatterns = [path("", include(router.urls))]

app_name = "social"
