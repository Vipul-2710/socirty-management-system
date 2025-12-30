from django.db import models
from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    ROLE_RESIDENT = 'resident'
    ROLE_ADMIN = 'admin'
    ROLE_SECURITY = 'security'

    ROLE_CHOICES = [
        (ROLE_RESIDENT, 'Resident'),
        (ROLE_ADMIN, 'Admin'),
        (ROLE_SECURITY, 'Security'),
    ]

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_RESIDENT)
    flat_number = models.CharField(max_length=20, blank=True, null=True)
    phone_number = models.CharField(max_length=30, blank=True)

    def is_resident(self):
        return self.role == self.ROLE_RESIDENT

    def is_admin(self):
        return self.role == self.ROLE_ADMIN

    def is_security(self):
        return self.role == self.ROLE_SECURITY

    def __str__(self):
        parts = [self.username, f"({self.get_role_display()})"]
        if self.flat_number:
            parts.insert(1, f"Flat: {self.flat_number}")
        return " ".join(parts)
