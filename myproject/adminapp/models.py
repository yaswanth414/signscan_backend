from django.conf import settings
from django.db import models

class AdminActivity(models.Model):
    admin = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        limit_choices_to={'is_staff': True}
    )
    action = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
