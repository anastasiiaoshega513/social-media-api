from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from social.models import Post, Comment, Like
from social.serializers import PostSerializer, CommentSerializer


class PostViewSet(viewsets.ModelViewSet):
    queryset = Post.objects.select_related()
    serializer_class = PostSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    def count_likes(self):
        return self.get_object().likes.count()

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


class CommentViewSet(viewsets.ModelViewSet):
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
