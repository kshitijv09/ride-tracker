from django.conf import settings
from django.core.mail import send_mail

from ride.models import RideRequest


class NotificationService:
    """
    Simple notification service for email + SMS.
    """

    def send_email(self, to_email: str, subject: str, message: str) -> None:
        if not to_email:
            return
        from_email = getattr(settings, "DEFAULT_FROM_EMAIL", None)
        send_mail(subject, message, from_email, [to_email], fail_silently=True)

    def send_sms(self, to_phone: str, message: str) -> None:
        # Placeholder for real SMS integration.
        if not to_phone:
            return
        # Integrate with SMS provider here.
        print(f"SMS to {to_phone}: {message}")

    def notify_ride_request_created(self, ride_request: RideRequest) -> None:
        ride = ride_request.ride
        owner = ride.owner
        passenger = ride_request.passenger

        subject = "New ride request created"
        message = (
            f"A new ride request has been created.\n"
            f"Ride: {ride}\n"
            f"Date: {ride_request.ride_date}\n"
            f"Passenger: {passenger.get_full_name() or passenger.username}\n"
        )

        self.send_email(owner.email, subject, message)
        self.send_sms(owner.phone, message)

    def notify_payment_proof_uploaded(self, ride_request: RideRequest) -> None:
        ride = ride_request.ride
        owner = ride.owner
        passenger = ride_request.passenger

        subject = "Payment proof uploaded for ride request"
        message = (
            f"Payment proof has been uploaded for a ride request.\n"
            f"Ride: {ride}\n"
            f"Date: {ride_request.ride_date}\n"
            f"Passenger: {passenger.get_full_name() or passenger.username}\n"
        )

        self.send_email(owner.email, subject, message)
        self.send_sms(owner.phone, message)

    def notify_ride_request_approved(self, ride_request: RideRequest) -> None:
        ride = ride_request.ride
        passenger = ride_request.passenger

        subject = "Your ride request has been approved"
        message = (
            f"Your ride request has been approved.\n"
            f"Ride: {ride}\n"
            f"Date: {ride_request.ride_date}\n"
        )

        self.send_email(passenger.email, subject, message)
        self.send_sms(passenger.phone, message)

    def notify_ride_request_rejected(self, ride_request: RideRequest) -> None:
        ride = ride_request.ride
        passenger = ride_request.passenger

        subject = "Your ride request has been rejected"
        message = (
            f"Your ride request has been rejected.\n"
            f"Ride: {ride}\n"
            f"Date: {ride_request.ride_date}\n"
        )

        self.send_email(passenger.email, subject, message)
        self.send_sms(passenger.phone, message)

