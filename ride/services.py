import datetime
from dataclasses import dataclass
from typing import Iterable, Optional

from ride.models import Ride, RideDayStatus, RideSubscription


@dataclass
class DateRange:
    start: datetime.date
    end: datetime.date

    def __iter__(self):
        current = self.start
        while current <= self.end:
            yield current
            current += datetime.timedelta(days=1)


class RideDayStatusGenerator:
    def __init__(self, date_range: DateRange):
        self.date_range = date_range

    def generate_for_all_rides(self) -> None:
        rides = Ride.objects.filter(is_active=True).select_related("vehicle")
        for ride in rides:
            self.generate_for_ride(ride)

    def generate_for_ride(self, ride: Ride) -> None:
        subscriptions = (
            RideSubscription.objects.filter(ride=ride, is_active=True)
            .select_related("passenger")
        )
        subscribed_passengers = [sub.passenger for sub in subscriptions]

        for day in self._iter_matching_days(ride, self.date_range):
            status, _ = RideDayStatus.objects.get_or_create(ride=ride, date=day)
            if subscribed_passengers:
                status.passengers.add(*subscribed_passengers)

    def _iter_matching_days(self, ride: Ride, date_range: DateRange) -> Iterable[datetime.date]:
        active_weekdays = set(ride.days_of_week or [])
        if not active_weekdays:
            return []

        for day in date_range:
            if day.weekday() in active_weekdays:
                yield day


def month_date_range(reference: Optional[datetime.date] = None) -> DateRange:
    if reference is None:
        reference = datetime.date.today()
    start = reference.replace(day=1)
    if start.month == 12:
        end = start.replace(year=start.year + 1, month=1, day=1) - datetime.timedelta(days=1)
    else:
        end = start.replace(month=start.month + 1, day=1) - datetime.timedelta(days=1)
    return DateRange(start=start, end=end)


def get_available_seats(ride: Ride, date: datetime.date) -> Optional[int]:
    """
    Return number of free seats for a ride on a specific date.
    - Returns None if capacity is not configured (treated as unlimited).
    - Returns 0 or a positive integer otherwise.
    """
    vehicle = ride.vehicle
    if vehicle is None or vehicle.capacity is None:
        return None

    day_status = RideDayStatus.objects.filter(ride=ride, date=date).first()
    occupied = day_status.passengers.count() if day_status else 0
    return max(vehicle.capacity - occupied, 0)


def get_available_subscription_slots(ride: Ride) -> Optional[int]:
    """
    Return how many more permanent subscribers a ride can have.
    - Returns None if capacity is not configured (treated as unlimited).
    - Returns 0 or a positive integer otherwise.
    """
    vehicle = ride.vehicle
    if vehicle is None or vehicle.capacity is None:
        return None

    active_subs = RideSubscription.objects.filter(ride=ride, is_active=True).count()
    return max(vehicle.capacity - active_subs, 0)


def populate_day_status_for_subscription(
    ride: Ride,
    passenger,
    reference_date: Optional[datetime.date] = None,
) -> list[datetime.date]:
    """
    For a given ride and passenger, attempt to add them as a passenger
    on all remaining matching days in the current month.

    Returns a list of dates where it was NOT possible due to lack of capacity.
    """
    if reference_date is None:
        reference_date = datetime.date.today()

    drange = month_date_range(reference_date)
    unavailable: list[datetime.date] = []

    active_weekdays = set(ride.days_of_week or [])

    for day in drange:
        if day < reference_date:
            continue
        if active_weekdays and day.weekday() not in active_weekdays:
            continue

        # If passenger already present for that day, skip capacity check
        day_status = RideDayStatus.objects.filter(ride=ride, date=day).first()
        if day_status and day_status.passengers.filter(pk=passenger.pk).exists():
            continue

        available = get_available_seats(ride, day)
        if available is not None and available <= 0:
            unavailable.append(day)
            continue

        # Create or update day status and add passenger
        day_status, _ = RideDayStatus.objects.get_or_create(ride=ride, date=day)
        day_status.passengers.add(passenger)

    return unavailable

