from django.db import models


class Driver(models.Model):
    STATUS_FREE = "Free"
    STATUS_ON_TRIP = "On Trip"
    STATUS_OFF_DUTY = "Off Duty"
    STATUS_CHOICES = [
        (STATUS_FREE, "Free"),
        (STATUS_ON_TRIP, "On Trip"),
        (STATUS_OFF_DUTY, "Off Duty"),
    ]

    code = models.CharField(max_length=20, unique=True)
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=80, default="Senior Driver")
    city = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_FREE)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.name} ({self.status})"


class Vehicle(models.Model):
    STATUS_AVAILABLE = "Available"
    STATUS_ON_TRIP = "On Trip"
    STATUS_MAINTENANCE = "Maintenance"
    STATUS_CHOICES = [
        (STATUS_AVAILABLE, "Available"),
        (STATUS_ON_TRIP, "On Trip"),
        (STATUS_MAINTENANCE, "Maintenance"),
    ]

    CATEGORY_RATES = {
        "Compact Hatchback": 1899,
        "Executive Sedan": 2499,
        "Highway SUV": 3299,
        "Tourer Van": 4499,
    }

    TRANSMISSION_MANUAL = "Manual"
    TRANSMISSION_AUTO = "Auto"
    FUEL_PETROL = "Petrol"
    FUEL_DIESEL = "Diesel"

    code = models.CharField(max_length=20, unique=True)
    model = models.CharField(max_length=120)
    category = models.CharField(max_length=60)
    plate = models.CharField(max_length=30, unique=True)
    transmission = models.CharField(max_length=20, default=TRANSMISSION_MANUAL)
    fuel_type = models.CharField(max_length=20, default=FUEL_PETROL)
    seats = models.PositiveSmallIntegerField(default=5)
    hourly_rate = models.PositiveIntegerField(default=199)
    daily_rate = models.PositiveIntegerField(default=2499)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_AVAILABLE)
    assigned_driver = models.OneToOneField(
        Driver,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="current_vehicle",
    )

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return f"{self.code} - {self.model} ({self.plate})"


class Booking(models.Model):
    STATUS_CONFIRMED = "Confirmed"
    STATUS_EN_ROUTE = "En Route"
    STATUS_PENDING = "Pending"
    STATUS_COMPLETED = "Completed"
    STATUS_CHOICES = [
        (STATUS_CONFIRMED, "Confirmed"),
        (STATUS_EN_ROUTE, "En Route"),
        (STATUS_PENDING, "Pending"),
        (STATUS_COMPLETED, "Completed"),
    ]

    code = models.CharField(max_length=20, unique=True)
    customer_name = models.CharField(max_length=120)
    customer_phone = models.CharField(max_length=30, blank=True, default="")
    pickup_hub = models.CharField(max_length=120)
    category = models.CharField(max_length=60)
    days = models.PositiveIntegerField(default=1)
    pickup_date = models.CharField(max_length=30, blank=True, default="")
    total_fare = models.PositiveIntegerField(default=0)
    vehicle = models.ForeignKey(
        Vehicle, null=True, blank=True, on_delete=models.SET_NULL, related_name="bookings"
    )
    driver = models.ForeignKey(
        Driver, null=True, blank=True, on_delete=models.SET_NULL, related_name="bookings"
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-id"]

    def __str__(self):
        return f"{self.code} - {self.customer_name} ({self.status})"


class PricingCorridor(models.Model):
    code = models.CharField(max_length=20, unique=True)
    corridor = models.CharField(max_length=140)
    base_fare = models.PositiveIntegerField(default=2500)
    per_km = models.PositiveIntegerField(default=18)
    active = models.BooleanField(default=True)

    class Meta:
        ordering = ["code"]

    def __str__(self):
        return self.corridor
