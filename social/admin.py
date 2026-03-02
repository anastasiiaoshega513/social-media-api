from django.contrib import admin

from social.models import Like, Comment, Post, Follow

admin.site.register(Post)
admin.site.register(Like)
admin.site.register(Comment)
admin.site.register(Follow)
