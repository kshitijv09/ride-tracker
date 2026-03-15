from django.shortcuts import get_object_or_404
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from ride.models import Ride, RideDayStatus, RideRequest, RideRequestStatus, RideSubscription
from ride.serializers import (
    RideDayStatusSerializer,
    RideRequestSerializer,
    RideSerializer,
    RideSubscriptionSerializer,
)
from ride.services import (
    get_available_seats,
    get_available_subscription_slots,
    populate_day_status_for_subscription,
)
from utils.notifications import NotificationService


class RideListCreateView(generics.ListCreateAPIView):
    queryset = Ride.objects.all()
    serializer_class = RideSerializer


class RideDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Ride.objects.all()
    serializer_class = RideSerializer


class RideDayStatusUpdateView(generics.UpdateAPIView):
    """
    Update is_active/start_time/end_time for an existing RideDayStatus by id.
    """

    queryset = RideDayStatus.objects.all()
    serializer_class = RideDayStatusSerializer


class RideRequestCreateView(generics.CreateAPIView):
    queryset = RideRequest.objects.all()
    serializer_class = RideRequestSerializer
    notification_service_class = NotificationService

    def perform_create(self, serializer):
        ride_request = serializer.save()
        service = self.notification_service_class()
        service.notify_ride_request_created(ride_request)


class RideRequestUpdateView(generics.UpdateAPIView):
    queryset = RideRequest.objects.all()
    serializer_class = RideRequestSerializer
    notification_service_class = NotificationService

    def perform_update(self, serializer):
        instance: RideRequest = self.get_object()
        had_payment_before = bool(instance.payment_proof)

        ride_request = serializer.save()

        has_payment_now = bool(ride_request.payment_proof)
        if not had_payment_before and has_payment_now:
            service = self.notification_service_class()
            service.notify_payment_proof_uploaded(ride_request)


class RideRequestApproveView(APIView):
    notification_service_class = NotificationService

    def post(self, request, pk: int):
        ride_request = get_object_or_404(RideRequest, pk=pk)

        desired_status = request.data.get("status")
        if desired_status not in {RideRequestStatus.APPROVED.value, RideRequestStatus.REJECTED.value}:
            return Response(
                {"detail": "Invalid status. Use APPROVED or REJECTED."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        ride_request.status = desired_status
        ride_request.save()

        service = self.notification_service_class()

        if desired_status == RideRequestStatus.APPROVED.value:
            if ride_request.ride_date is None:
                return Response(
                    {"detail": "ride_date is not set for this request."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            available = get_available_seats(ride_request.ride, ride_request.ride_date)
            if available is not None and available <= 0:
                return Response(
                    {"detail": "No seats available for this ride on the selected date."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            day_status, _ = RideDayStatus.objects.get_or_create(
                ride=ride_request.ride,
                date=ride_request.ride_date,
            )
            day_status.passengers.add(ride_request.passenger)

            service.notify_ride_request_approved(ride_request)
        else:
            service.notify_ride_request_rejected(ride_request)

        serializer = RideRequestSerializer(ride_request)
        return Response(serializer.data)


class RideSubscriptionCreateView(APIView):
    """
    Create a RideSubscription (permanent member).
    - Checks availability overall.
    - Populates RideDayStatus for remaining days in the month.
    - If some days are full, returns them in the response.
    """

    def post(self, request):
        serializer = RideSubscriptionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        ride: Ride = serializer.validated_data["ride"]
        passenger = serializer.validated_data["passenger"]

        # Check overall subscription capacity on the ride
        slots = get_available_subscription_slots(ride)
        if slots is not None and slots <= 0:
            return Response(
                {"detail": "No subscription slots available for this ride."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Create or get subscription
        subscription, created = RideSubscription.objects.get_or_create(
            ride=ride,
            passenger=passenger,
            defaults={"is_active": True},
        )

        unavailable_dates = populate_day_status_for_subscription(ride, passenger)

        data = RideSubscriptionSerializer(subscription).data
        data["unavailable_dates"] = [d.isoformat() for d in unavailable_dates]

        # If ALL relevant days are unavailable, treat as error
        if unavailable_dates:
            return Response(
                {
                    "subscription": data,
                    "detail": "Subscription created, but no seats available on some days.",
                },
                status=status.HTTP_207_MULTI_STATUS,
            )

        return Response({"subscription": data}, status=status.HTTP_201_CREATED)
