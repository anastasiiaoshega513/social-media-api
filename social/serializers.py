from rest_framework import serializers

from social.models import Post, Comment


class PostSerializer(serializers.ModelSerializer):
    likes = serializers.IntegerField(source="likes.count", read_only=True)
    user = serializers.CharField(source="user.username", read_only=True)
    comments = serializers.IntegerField(source="comments.count", read_only=True)
    scheduled_time = serializers.DateTimeField(required=False, allow_null=True)

    class Meta:
        model = Post
        fields = (
            "id",
            "user",
            "title",
            "description",
            "image",
            "created_at",
            "updated_at",
            "scheduled_time",
            "likes",
            "comments",
        )


class CommentSerializer(serializers.ModelSerializer):
    post = serializers.CharField(source="post.title", read_only=True)

    class Meta:
        model = Comment
        fields = ("id", "post", "text", "created_at")


class CommentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Comment
        fields = ("id", "text")
