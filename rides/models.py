from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_CHOICES = [
        ('driver', 'Driver'),
        ('rider', 'Rider'),
    ]

    full_name = models.CharField(max_length=100)
    phone_number = models.CharField(max_length=20, unique=True)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    verified = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.username} ({self.role})"
