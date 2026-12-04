from django.db import models
from django.contrib.auth.models import User


def user_avatar_path(instance, filename):
    extension = filename.split('.')[-1]
    return f'avatars/user_{instance.user.pk}/avatar.{extension}'


class Profile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    avatar = models.ImageField(
        upload_to=user_avatar_path,
        blank=True,
        null=True
    )

    bio = models.TextField(blank=True)

    def __str__(self):
        return self.user.username
