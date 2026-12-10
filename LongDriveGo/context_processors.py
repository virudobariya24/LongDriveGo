from fleet.models import Booking, Driver, Vehicle


def admin_sidebar_counts(request):
    """Expose live separated car, driver, and trip counts for the Web Admin sidebar."""
    if not request.path.startswith("/web-admin"):
        return {}
    return {
        "sidebar_counts": {
            "fleet_total": Vehicle.objects.count(),
            "fleet_available": Vehicle.objects.filter(status=Vehicle.STATUS_AVAILABLE).count(),
            "fleet_on_trip": Vehicle.objects.filter(status=Vehicle.STATUS_ON_TRIP).count(),
            "fleet_maintenance": Vehicle.objects.filter(status=Vehicle.STATUS_MAINTENANCE).count(),
            "drivers_total": Driver.objects.count(),
            "drivers_free": Driver.objects.filter(status=Driver.STATUS_FREE).count(),
            "drivers_on_trip": Driver.objects.filter(status=Driver.STATUS_ON_TRIP).count(),
            "trips": Booking.objects.count(),
        }
    }
