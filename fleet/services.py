from django.db import transaction

from fleet.models import Booking, Driver, PricingCorridor, Vehicle


def ensure_seed_data():
    """Populate initial Gujarat fleet, drivers, trips, and corridors if empty."""
    if Driver.objects.exists() or Vehicle.objects.exists():
        return

    d1 = Driver.objects.create(code="STF-101", name="Rajesh Sharma", role="Senior Driver", city="Ahmedabad", status=Driver.STATUS_ON_TRIP)
    d2 = Driver.objects.create(code="STF-102", name="Ananya Nair", role="Senior Driver", city="Surat", status=Driver.STATUS_FREE)
    d3 = Driver.objects.create(code="STF-103", name="Vikram Patel", role="Senior Driver", city="Vadodara", status=Driver.STATUS_FREE)
    d4 = Driver.objects.create(code="STF-104", name="Karthik Rao", role="Senior Driver", city="Rajkot", status=Driver.STATUS_OFF_DUTY)

    v1 = Vehicle.objects.create(
        code="LDG-V01",
        model="Toyota Innova Crysta",
        category="Highway SUV",
        plate="GJ-01-MG-4421",
        transmission=Vehicle.TRANSMISSION_AUTO,
        fuel_type=Vehicle.FUEL_DIESEL,
        seats=7,
        hourly_rate=349,
        daily_rate=3299,
        status=Vehicle.STATUS_ON_TRIP,
        assigned_driver=d1,
    )
    Vehicle.objects.create(
        code="LDG-V02",
        model="Honda City ZX",
        category="Executive Sedan",
        plate="GJ-05-PQ-8810",
        transmission=Vehicle.TRANSMISSION_AUTO,
        fuel_type=Vehicle.FUEL_PETROL,
        seats=5,
        hourly_rate=249,
        daily_rate=2499,
        status=Vehicle.STATUS_AVAILABLE,
    )
    Vehicle.objects.create(
        code="LDG-V03",
        model="Force Urbania",
        category="Tourer Van",
        plate="GJ-06-AB-1904",
        transmission=Vehicle.TRANSMISSION_MANUAL,
        fuel_type=Vehicle.FUEL_DIESEL,
        seats=7,
        hourly_rate=449,
        daily_rate=4499,
        status=Vehicle.STATUS_MAINTENANCE,
    )
    Vehicle.objects.create(
        code="LDG-V04",
        model="Maruti Swift ZXi",
        category="Compact Hatchback",
        plate="GJ-03-CD-5520",
        transmission=Vehicle.TRANSMISSION_MANUAL,
        fuel_type=Vehicle.FUEL_PETROL,
        seats=5,
        hourly_rate=179,
        daily_rate=1899,
        status=Vehicle.STATUS_AVAILABLE,
    )
    Vehicle.objects.create(
        code="LDG-V05",
        model="Hyundai Verna SX",
        category="Executive Sedan",
        plate="GJ-18-XY-7712",
        transmission=Vehicle.TRANSMISSION_MANUAL,
        fuel_type=Vehicle.FUEL_DIESEL,
        seats=5,
        hourly_rate=239,
        daily_rate=2499,
        status=Vehicle.STATUS_AVAILABLE,
    )
    Vehicle.objects.create(
        code="LDG-V06",
        model="Mahindra XUV700",
        category="Highway SUV",
        plate="GJ-01-KL-9090",
        transmission=Vehicle.TRANSMISSION_AUTO,
        fuel_type=Vehicle.FUEL_DIESEL,
        seats=7,
        hourly_rate=369,
        daily_rate=3499,
        status=Vehicle.STATUS_AVAILABLE,
    )

    Booking.objects.create(
        code="TRP-401",
        customer_name="Aarav Mehta",
        customer_phone="+91 98250 11223",
        pickup_hub="Ahmedabad",
        category="Highway SUV",
        days=2,
        pickup_date="2026-12-10",
        total_fare=6598,
        vehicle=v1,
        driver=d1,
        status=Booking.STATUS_EN_ROUTE,
    )

    PricingCorridor.objects.create(code="ZON-01", corridor="Ahmedabad <-> Surat", base_fare=2800, per_km=18, active=True)
    PricingCorridor.objects.create(code="ZON-02", corridor="Ahmedabad <-> Rajkot", base_fare=2600, per_km=18, active=True)
    PricingCorridor.objects.create(code="ZON-03", corridor="Vadodara <-> Bhavnagar", base_fare=2900, per_km=19, active=True)


@transaction.atomic
def create_and_auto_assign_booking(*, customer_name, customer_phone, pickup_hub, category, days, pickup_date):
    """Create a booking and automatically assign an Available car + Free driver if possible."""
    ensure_seed_data()

    daily_rate = Vehicle.CATEGORY_RATES.get(category, 2499)
    total_fare = daily_rate * max(1, days)

    next_num = 401 + Booking.objects.count()
    code = f"TRP-{next_num}"
    while Booking.objects.filter(code=code).exists():
        next_num += 1
        code = f"TRP-{next_num}"

    # Find an Available vehicle of the requested category
    vehicle = Vehicle.objects.filter(category=category, status=Vehicle.STATUS_AVAILABLE).first()

    # Find a Free driver (prefer matching city, fallback to any Free driver)
    driver = (
        Driver.objects.filter(status=Driver.STATUS_FREE, city__iexact=pickup_hub).first()
        or Driver.objects.filter(status=Driver.STATUS_FREE).first()
    )

    if vehicle and driver:
        vehicle.status = Vehicle.STATUS_ON_TRIP
        vehicle.assigned_driver = driver
        vehicle.save(update_fields=["status", "assigned_driver"])

        driver.status = Driver.STATUS_ON_TRIP
        driver.save(update_fields=["status"])

        booking = Booking.objects.create(
            code=code,
            customer_name=customer_name,
            customer_phone=customer_phone,
            pickup_hub=pickup_hub,
            category=category,
            days=days,
            pickup_date=pickup_date,
            total_fare=total_fare,
            vehicle=vehicle,
            driver=driver,
            status=Booking.STATUS_CONFIRMED,
        )
        return booking, True

    booking = Booking.objects.create(
        code=code,
        customer_name=customer_name,
        customer_phone=customer_phone,
        pickup_hub=pickup_hub,
        category=category,
        days=days,
        pickup_date=pickup_date,
        total_fare=total_fare,
        vehicle=None,
        driver=None,
        status=Booking.STATUS_PENDING,
    )
    return booking, False


@transaction.atomic
def complete_booking_and_release(booking):
    """Mark a booking Completed and release its vehicle & driver back to Available/Free."""
    if booking.vehicle:
        booking.vehicle.status = Vehicle.STATUS_AVAILABLE
        booking.vehicle.assigned_driver = None
        booking.vehicle.save(update_fields=["status", "assigned_driver"])
    if booking.driver:
        booking.driver.status = Driver.STATUS_FREE
        booking.driver.save(update_fields=["status"])
    booking.status = Booking.STATUS_COMPLETED
    booking.save(update_fields=["status"])


@transaction.atomic
def auto_assign_pending_booking(booking):
    """Try to auto-assign an Available vehicle + Free driver to a Pending booking."""
    if booking.status == Booking.STATUS_COMPLETED:
        return False

    vehicle = booking.vehicle or Vehicle.objects.filter(
        category=booking.category, status=Vehicle.STATUS_AVAILABLE
    ).first()
    driver = booking.driver or (
        Driver.objects.filter(status=Driver.STATUS_FREE, city__iexact=booking.pickup_hub).first()
        or Driver.objects.filter(status=Driver.STATUS_FREE).first()
    )

    if not (vehicle and driver):
        return False

    vehicle.status = Vehicle.STATUS_ON_TRIP
    vehicle.assigned_driver = driver
    vehicle.save(update_fields=["status", "assigned_driver"])

    driver.status = Driver.STATUS_ON_TRIP
    driver.save(update_fields=["status"])

    booking.vehicle = vehicle
    booking.driver = driver
    booking.status = Booking.STATUS_CONFIRMED
    booking.save(update_fields=["vehicle", "driver", "status"])
    return True
