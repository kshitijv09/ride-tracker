from rest_framework import serializers

from ride.models import Ride, RideDayStatus, RideRequest, RideSubscription, Stop, Vehicle
from ride.services import get_available_seats


class StopSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stop
        fields = ["id", "name", "district", "lat", "long"]


class VehicleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicle
        fields = ["id", "number_plate", "model", "capacity"]


class RideSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ride
        fields = [
            "id",
            "origin",
            "destination",
            "stops",
            "vehicle",
            "days_of_week",
            "driver_details",
            "seat_price",
            "is_active",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["created_at", "updated_at"]


class RideDayStatusSerializer(serializers.ModelSerializer):
    booked_seats = serializers.IntegerField(read_only=True)
    empty_seats = serializers.SerializerMethodField()

    class Meta:
        model = RideDayStatus
        fields = [
            "id",
            "ride",
            "date",
            "start_time",
            "end_time",
            "is_active",
            "booked_seats",
            "empty_seats",
        ]
        read_only_fields = ["id", "ride", "date", "booked_seats", "empty_seats"]

    def validate(self, attrs):
        start = attrs.get("start_time", getattr(self.instance, "start_time", None))
        end = attrs.get("end_time", getattr(self.instance, "end_time", None))
        if start and end and end <= start:
            raise serializers.ValidationError("end_time must be after start_time.")
        return attrs

    def get_empty_seats(self, obj: RideDayStatus):
        return get_available_seats(obj.ride, obj.date)


class RideRequestSerializer(serializers.ModelSerializer):
    ride = serializers.PrimaryKeyRelatedField(queryset=Ride.objects.all(), write_only=True)
    date = serializers.DateField(write_only=True)

    class Meta:
        model = RideRequest
        fields = [
            "id",
            "ride",
            "date",
            "ride_date",
            "passenger",
            "payment_proof",
            "status",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "created_at", "ride_date", "status"]

    def create(self, validated_data):
        ride = validated_data.pop("ride")
        date = validated_data.pop("date")
        available = get_available_seats(ride, date)
        if available is not None and available <= 0:
            raise serializers.ValidationError(
                {"non_field_errors": ["No seats available for this ride on the selected date."]}
            )
        return RideRequest.objects.create(ride=ride, ride_date=date, **validated_data)


class RideSubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = RideSubscription
        fields = ["id", "ride", "passenger", "is_active", "created_at"]
        read_only_fields = ["id", "created_at"]
