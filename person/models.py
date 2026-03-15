from django.contrib.auth.models import AbstractUser
from django.db import models


class RoleType(models.TextChoices):
    ADMIN = "ADMIN", "Admin"
    RIDE_OWNER = "RIDE_OWNER", "Ride owner"
    DRIVER = "DRIVER", "Driver"
    PASSENGER = "PASSENGER", "Passenger"


class Role(models.Model):
    name = models.CharField(max_length=20, choices=RoleType.choices, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.get_name_display()


class Person(AbstractUser):
    first_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100, blank=True)
    email = models.EmailField(max_length=254, unique=True)
    phone = models.CharField(max_length=20, blank=True)
    role = models.ForeignKey(
        Role,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="persons",
    )
