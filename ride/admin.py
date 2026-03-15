from django.contrib import admin

from ride.models import Ride, RideSubscription, Vehicle


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ["id", "number_plate", "type", "capacity"]
    search_fields = ["number_plate", "type"]


@admin.register(Ride)
class RideAdmin(admin.ModelAdmin):
    list_display = ["id", "origin", "destination", "vehicle", "proposed_fare", "is_active", "created_at"]
    list_filter = ["is_active", "origin", "destination"]
    search_fields = ["origin", "destination"]
    filter_horizontal = ["stops"]


@admin.register(RideSubscription)
class RideSubscriptionAdmin(admin.ModelAdmin):
    list_display = ["id", "ride", "passenger", "is_active", "created_at"]
    list_filter = ["is_active", "ride"]
    search_fields = ["ride__origin", "ride__destination", "passenger__username", "passenger__email"]
