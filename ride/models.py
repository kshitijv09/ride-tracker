from enum import Enum

from django.db import models


class Weekday(Enum):
    MONDAY = 0
    TUESDAY = 1
    WEDNESDAY = 2
    THURSDAY = 3
    FRIDAY = 4
    SATURDAY = 5
    SUNDAY = 6


class Stop(models.Model):
    name = models.CharField(max_length=200)
    district = models.CharField(max_length=100, blank=True)
    lat = models.FloatField(null=True, blank=True)
    long = models.FloatField(null=True, blank=True)

    class Meta:
        ordering = ["district", "name"]

    def __str__(self):
        if self.district:
            return f"{self.name} ({self.district})"
        return self.name


class Vehicle(models.Model):
    number_plate = models.CharField(max_length=32, unique=True)
    type = models.CharField(max_length=50, blank=True)
    capacity = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        ordering = ["number_plate"]

    def __str__(self):
        return self.number_plate


class Ride(models.Model):
    name = models.CharField(max_length=100, null=True, blank=True)
    origin = models.CharField(max_length=100,null=True, blank=True)
    destination = models.CharField(max_length=100,null=True, blank=True)
    stops = models.ManyToManyField(
        Stop,
        related_name="rides",
        blank=True,
    )
    vehicle = models.ForeignKey(
        Vehicle,
        on_delete=models.PROTECT,
        related_name="rides",
        null=True,
        blank=True,
    )
    days_of_week = models.JSONField(default=list)
    owner = models.ForeignKey(
        "person.Person",
        on_delete=models.CASCADE,
        related_name="owned_rides",
        null=True,
    )
    driver = models.ForeignKey(
        "person.Person",
        on_delete=models.CASCADE,
        related_name="driven_rides",
        null=True,
        blank=True,
    )
    proposed_fare = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.origin} → {self.destination}"


class RideDayStatus(models.Model):
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, related_name="day_statuses")
    date = models.DateField()
    start_time = models.TimeField(null=True, blank=True)
    end_time = models.TimeField(null=True, blank=True)
    passengers = models.ManyToManyField(
        "person.Person",
        related_name="ride_day_statuses",
        blank=True,
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = [["ride", "date"]]
        ordering = ["-date"]

    def __str__(self):
        return f"{self.ride} on {self.date}"

    @property
    def booked_seats(self) -> int:
        return self.passengers.count()

    @property
    def empty_seats(self):
        if not self.ride.vehicle or self.ride.vehicle.capacity is None:
            return None
        return max(self.ride.vehicle.capacity - self.booked_seats, 0)


class RideSubscription(models.Model):
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, related_name="subscriptions")
    passenger = models.ForeignKey(
        "person.Person",
        on_delete=models.CASCADE,
        related_name="ride_subscriptions",
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["ride", "passenger"]]
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.passenger} subscribed to {self.ride}"


class RideRequestStatus(Enum):
    PENDING = "PENDING"
    APPROVED = "APPROVED"
    REJECTED = "REJECTED"


class RideRequest(models.Model):
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, related_name="requests")
    passenger = models.ForeignKey(
        "person.Person",
        on_delete=models.CASCADE,
        related_name="ride_requests",
    )
    payment_proof = models.FileField(upload_to="payment_proofs/", null=True, blank=True)
    ride_date = models.DateField()
    status = models.CharField(
        max_length=20,
        default=RideRequestStatus.PENDING.value,
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["ride", "passenger", "ride_date"]]
        ordering = ["-created_at"]