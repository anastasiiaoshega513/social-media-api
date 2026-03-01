import os
import uuid

from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils.text import slugify


def avatar_path(instance, filename):
    _, extension = os.path.splitext(filename)
    return os.path.join(
        "media/uploads/avatars/",
        f"{slugify(instance.user_id)}-{uuid.uuid4()}{extension}",
    )


class User(AbstractUser):
    email = models.EmailField(unique=True)
    bio = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    avatar = models.ImageField(null=True, upload_to=avatar_path)
