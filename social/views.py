from django.utils import timezone
from django.db import transaction
from django.db.models import Q
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, OpenApiParameter
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, IsAuthenticatedOrReadOnly
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from social.models import Post, Comment, Like
from social.serializers import (
    PostSerializer,
    CommentSerializer,
    CommentCreateSerializer,
)
from social.tasks import publish_scheduled_post


class PostViewSet(viewsets.ModelViewSet):
    permission_classes = [IsAuthenticatedOrReadOnly]
    parser_classes = (MultiPartParser, FormParser)

    def get_queryset(self):
        queryset = Post.objects.select_related("user").order_by("-created_at")
        queryset = queryset.filter(
            Q(scheduled_time__isnull=True) | Q(scheduled_time__lte=timezone.now())
        )

        if self.action in ("list", "retrieve"):
            queryset = queryset.prefetch_related("likes", "comments")

        username = self.request.query_params.get("username")
        title = self.request.query_params.get("title")

        if username:
            queryset = queryset.filter(user__username__icontains=username)
        if title:
            queryset = queryset.filter(title__icontains=title)

        return queryset.distinct()

    def perform_create(self, serializer):
        post = serializer.save(user=self.request.user)
        scheduled_time = post.scheduled_time

        if scheduled_time and scheduled_time > timezone.now():
            transaction.on_commit(
                lambda: publish_scheduled_post.apply_async(
                    args=[post.id], eta=scheduled_time
                )
            )
        else:
            if post.scheduled_time is not None:
                post.scheduled_time = None
                post.save(update_fields=["scheduled_time"])

    @action(
        detail=True,
        methods=["post", "delete"],
        url_path="likes",
        permission_classes=[IsAuthenticated],
    )
    def like(self, request, pk=None):
        post = self.get_object()

        if request.method == "POST":
            Like.objects.get_or_create(user=request.user, post=post)
            return Response(
                {"liked": True, "likes_count": post.likes.count()},
                status=status.HTTP_200_OK,
            )
        elif request.method == "DELETE":
            Like.objects.filter(user=request.user, post=post).delete()
            return Response(
                {"liked": False, "likes_count": post.likes.count()},
                status=status.HTTP_200_OK,
            )

    @action(
        detail=True,
        methods=["get", "post", "delete"],
        url_path="comments",
        permission_classes=[IsAuthenticatedOrReadOnly],
    )
    def comment(self, request, pk=None):

        if request.method == "POST":
            post = self.get_object()
            text = request.data["text"]
            comment = Comment.objects.create(user=request.user, post=post, text=text)

            return Response(
                {"commented": True, "comment": comment.text},
                status=status.HTTP_201_CREATED,
            )

        elif request.method == "GET":
            post = self.get_object()
            comments = (
                Comment.objects.select_related()
                .filter(post=post)
                .order_by("-created_at")
            )

            return Response(
                [
                    {
                        "id": comment.id,
                        "text": comment.text,
                        "user": comment.user.username,
                    }
                    for comment in comments
                ]
            )

    def get_serializer_class(self):
        if self.action == "comment":
            return CommentCreateSerializer
        return PostSerializer

    @extend_schema(
        parameters=[
            OpenApiParameter(
                "username",
                type=OpenApiTypes.STR,
                description="Filter by username (ex. ?username=alex)",
                required=False,
            ),
            OpenApiParameter(
                "title",
                type=OpenApiTypes.STR,
                description="Filter by title (ex. ?title=forest)",
                required=False,
            ),
        ]
    )
    def list(self, request, *args, **kwargs):
        return super().list(request, *args, **kwargs)


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Comment.objects.select_related()
            .filter(user=self.request.user)
            .order_by("-created_at")
        )
