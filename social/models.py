import os
import uuid

from django.contrib.auth import get_user_model
from django.db import models
from django.db.models import Q, F
from django.utils.text import slugify


def post_path(instance, filename):
    _, extension = os.path.splitext(filename)
    return os.path.join(
        "uploads/post_images/",
        f"{slugify(instance.title)}-{uuid.uuid4()}{extension}",
    )


class Follow(models.Model):
    follower = models.ForeignKey(
        get_user_model(), on_delete=models.CASCADE, related_name="outgoing_follows"
    )
    following = models.ForeignKey(
        get_user_model(), on_delete=models.CASCADE, related_name="incoming_follows"
    )

    class Meta:
        unique_together = ("follower", "following")
        constraints = [
            models.CheckConstraint(
                condition=~Q(follower=F("following")), name="no_self_follow"
            ),
        ]


class Post(models.Model):
    title = models.CharField(max_length=255)
    user = models.ForeignKey(
        get_user_model(), on_delete=models.CASCADE, related_name="posts"
    )
    description = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    image = models.ImageField(null=True, upload_to=post_path)
    scheduled_time = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.title


class Like(models.Model):
    user = models.ForeignKey(
        get_user_model(), on_delete=models.CASCADE, related_name="likes"
    )
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="likes")

    class Meta:
        unique_together = ("user", "post")


class Comment(models.Model):
    user = models.ForeignKey(
        get_user_model(), on_delete=models.CASCADE, related_name="comments"
    )
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments")
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Comment to post "{self.post.title}" by {self.user.username}'
