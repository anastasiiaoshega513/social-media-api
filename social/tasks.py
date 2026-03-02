from celery import shared_task
from django.utils import timezone
from social.models import Post


@shared_task
def publish_scheduled_post(post_id: int):
    post = Post.objects.get(id=post_id)

    if post.scheduled_time is None or post.scheduled_time > timezone.now():
        return

    post.scheduled_time = None
    post.save(update_fields=["scheduled_time"])
