from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from fleet.models import Booking, Driver, PricingCorridor, Vehicle
from fleet.services import (
    auto_assign_pending_booking,
    complete_booking_and_release,
    ensure_seed_data,
)


DEFAULT_SETTINGS = {
    "brand_name": "LongDriveGo",
    "support_email": "support@longdrivego.com",
    "support_phone": "+91 90004 78478",
    "auto_assign": True,
    "maintenance_mode": False,
}


def admin_overview(request):
    ensure_seed_data()
    fleet = Vehicle.objects.select_related("assigned_driver").all()
    drivers = Driver.objects.select_related("current_vehicle").all()
    trips = Booking.objects.select_related("vehicle", "driver").all()

    available_cars = [v for v in fleet if v.status == Vehicle.STATUS_AVAILABLE]
    on_trip_cars = [v for v in fleet if v.status == Vehicle.STATUS_ON_TRIP]
    maintenance_cars = [v for v in fleet if v.status == Vehicle.STATUS_MAINTENANCE]
    free_drivers = [d for d in drivers if d.status == Driver.STATUS_FREE]
    on_trip_drivers = [d for d in drivers if d.status == Driver.STATUS_ON_TRIP]
    pending_trips = [t for t in trips if t.status == Booking.STATUS_PENDING]

    total_fleet = fleet.count()
    avail_pct = round((len(available_cars) / total_fleet) * 100) if total_fleet else 0
    trip_pct = round((len(on_trip_cars) / total_fleet) * 100) if total_fleet else 0
    maint_pct = max(0, 100 - avail_pct - trip_pct) if total_fleet else 0
    total_revenue = sum(t.total_fare for t in trips)

    context = {
        "active_tab": "overview",
        "stats": {
            "total_fleet": total_fleet,
            "available_cars": len(available_cars),
            "on_trip_cars": len(on_trip_cars),
            "maintenance_cars": len(maintenance_cars),
            "total_drivers": drivers.count(),
            "free_drivers": len(free_drivers),
            "on_trip_drivers": len(on_trip_drivers),
            "pending_trips": len(pending_trips),
            "total_revenue": f"{total_revenue:,}",
            "avail_pct": avail_pct,
            "trip_pct": trip_pct,
            "maint_pct": maint_pct,
        },
        "on_trip_cars": on_trip_cars,
        "free_drivers": free_drivers,
        "maintenance_cars": maintenance_cars,
        "recent_trips": trips[:6],
    }
    return render(request, "web_admin/dashboard.html", context)


def admin_fleet(request):
    ensure_seed_data()

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add":
            model = request.POST.get("model", "").strip()
            category = request.POST.get("category", "Executive Sedan").strip()
            plate = request.POST.get("plate", "").strip().upper()
            transmission = request.POST.get("transmission", Vehicle.TRANSMISSION_MANUAL).strip()
            fuel_type = request.POST.get("fuel_type", Vehicle.FUEL_PETROL).strip()
            try:
                seats = int(request.POST.get("seats", 5))
            except ValueError:
                seats = 5
            try:
                daily_rate = int(request.POST.get("daily_rate") or Vehicle.CATEGORY_RATES.get(category, 2499))
            except ValueError:
                daily_rate = Vehicle.CATEGORY_RATES.get(category, 2499)
            try:
                hourly_rate = int(request.POST.get("hourly_rate") or max(149, daily_rate // 10))
            except ValueError:
                hourly_rate = max(149, daily_rate // 10)

            if model and plate:
                if Vehicle.objects.filter(plate=plate).exists():
                    messages.error(request, f"Plate {plate} is already registered.")
                else:
                    next_num = Vehicle.objects.count() + 1
                    code = f"LDG-V{next_num:02d}"
                    while Vehicle.objects.filter(code=code).exists():
                        next_num += 1
                        code = f"LDG-V{next_num:02d}"
                    Vehicle.objects.create(
                        code=code,
                        model=model,
                        category=category,
                        plate=plate,
                        transmission=transmission,
                        fuel_type=fuel_type,
                        seats=seats,
                        daily_rate=daily_rate,
                        hourly_rate=hourly_rate,
                        status=Vehicle.STATUS_AVAILABLE,
                    )
                    messages.success(request, f"Vehicle {model} ({plate}) added as Available.")
            else:
                messages.error(request, "Please provide both vehicle model and plate number.")
        elif action == "toggle":
            vehicle = get_object_or_404(Vehicle, code=request.POST.get("vehicle_id"))
            if vehicle.status == Vehicle.STATUS_ON_TRIP:
                messages.warning(request, f"{vehicle.code} is currently On Trip. Complete the trip first.")
            else:
                vehicle.status = (
                    Vehicle.STATUS_MAINTENANCE
                    if vehicle.status == Vehicle.STATUS_AVAILABLE
                    else Vehicle.STATUS_AVAILABLE
                )
                vehicle.save(update_fields=["status"])
                messages.success(request, f"Updated {vehicle.code} status to {vehicle.status}.")
        elif action == "delete":
            vehicle = get_object_or_404(Vehicle, code=request.POST.get("vehicle_id"))
            if vehicle.status == Vehicle.STATUS_ON_TRIP:
                messages.warning(request, f"Cannot remove {vehicle.code} while On Trip.")
            else:
                code = vehicle.code
                vehicle.delete()
                messages.success(request, f"Removed vehicle {code}.")
        return redirect("web_admin_fleet")

    query = request.GET.get("q", "").strip().lower()
    status_filter = request.GET.get("status", "All")
    fleet = Vehicle.objects.select_related("assigned_driver").all()
    if status_filter != "All":
        fleet = fleet.filter(status=status_filter)
    if query:
        fleet = [
            v for v in fleet
            if query in v.model.lower() or query in v.plate.lower() or query in v.category.lower()
        ]
    return render(request, "web_admin/fleet.html", {
        "active_tab": "fleet",
        "fleet": fleet,
        "query": request.GET.get("q", ""),
        "status_filter": status_filter,
    })


def admin_staff(request):
    ensure_seed_data()

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add":
            name = request.POST.get("name", "").strip()
            role = request.POST.get("role", "Senior Driver").strip()
            city = request.POST.get("city", "").strip()
            if name and city:
                next_num = 101 + Driver.objects.count()
                code = f"STF-{next_num}"
                while Driver.objects.filter(code=code).exists():
                    next_num += 1
                    code = f"STF-{next_num}"
                Driver.objects.create(code=code, name=name, role=role, city=city, status=Driver.STATUS_FREE)
                messages.success(request, f"Added {name} as Free driver.")
            else:
                messages.error(request, "Please provide both name and city.")
        elif action == "toggle":
            driver = get_object_or_404(Driver, code=request.POST.get("staff_id"))
            if driver.status == Driver.STATUS_ON_TRIP:
                messages.warning(request, f"{driver.name} is currently On Trip.")
            else:
                driver.status = (
                    Driver.STATUS_OFF_DUTY
                    if driver.status == Driver.STATUS_FREE
                    else Driver.STATUS_FREE
                )
                driver.save(update_fields=["status"])
                messages.success(request, f"{driver.name} is now {driver.status}.")
        return redirect("web_admin_staff")

    status_filter = request.GET.get("status", "All")
    staff = Driver.objects.select_related("current_vehicle").all()
    if status_filter != "All":
        staff = staff.filter(status=status_filter)
    return render(request, "web_admin/staff.html", {
        "active_tab": "staff",
        "staff": staff,
        "status_filter": status_filter,
    })


def admin_trips(request):
    ensure_seed_data()

    if request.method == "POST":
        action = request.POST.get("action", "update")
        trip = get_object_or_404(Booking, code=request.POST.get("trip_id"))

        if action == "complete":
            complete_booking_and_release(trip)
            messages.success(request, f"Trip {trip.code} completed. Car & driver are now Free/Available.")
        elif action == "auto_assign":
            if auto_assign_pending_booking(trip):
                messages.success(
                    request,
                    f"Auto-assigned {trip.vehicle.model} ({trip.vehicle.plate}) & {trip.driver.name} to {trip.code}.",
                )
            else:
                messages.warning(
                    request,
                    f"No free {trip.category} or free driver available right now for {trip.code}.",
                )
        elif action == "en_route":
            trip.status = Booking.STATUS_EN_ROUTE
            trip.save(update_fields=["status"])
            messages.success(request, f"Trip {trip.code} marked En Route.")
        else:
            new_status = request.POST.get("status")
            if new_status:
                trip.status = new_status
                trip.save(update_fields=["status"])
                messages.success(request, f"Updated trip {trip.code} to {new_status}.")
        return redirect("web_admin_trips")

    status_filter = request.GET.get("status", "All")
    all_trips = Booking.objects.select_related("vehicle", "driver").all()
    trips = all_trips if status_filter == "All" else all_trips.filter(status=status_filter)

    return render(request, "web_admin/trips.html", {
        "active_tab": "trips",
        "trips": trips,
        "status_filter": status_filter,
        "total_revenue": sum(t.total_fare for t in all_trips),
        "pending_count": sum(1 for t in all_trips if t.status == Booking.STATUS_PENDING),
        "active_count": sum(1 for t in all_trips if t.status in (Booking.STATUS_CONFIRMED, Booking.STATUS_EN_ROUTE)),
    })


def admin_pricing(request):
    ensure_seed_data()

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add":
            corridor = request.POST.get("corridor", "").strip()
            base_fare = request.POST.get("base_fare", "0").strip()
            per_km = request.POST.get("per_km", "0").strip()
            if corridor and base_fare.isdigit() and per_km.isdigit():
                next_num = PricingCorridor.objects.count() + 1
                code = f"ZON-{next_num:02d}"
                while PricingCorridor.objects.filter(code=code).exists():
                    next_num += 1
                    code = f"ZON-{next_num:02d}"
                PricingCorridor.objects.create(
                    code=code,
                    corridor=corridor,
                    base_fare=int(base_fare),
                    per_km=int(per_km),
                    active=True,
                )
                messages.success(request, f"Added corridor {corridor}.")
            else:
                messages.error(request, "Enter a corridor name and valid numeric fares.")
        elif action == "toggle":
            zone = get_object_or_404(PricingCorridor, code=request.POST.get("zone_id"))
            zone.active = not zone.active
            zone.save(update_fields=["active"])
            messages.success(request, f"Updated {zone.corridor} availability.")
        elif action == "delete":
            zone = get_object_or_404(PricingCorridor, code=request.POST.get("zone_id"))
            name = zone.corridor
            zone.delete()
            messages.success(request, f"Removed corridor {name}.")
        return redirect("web_admin_pricing")

    return render(request, "web_admin/pricing.html", {
        "active_tab": "pricing",
        "pricing": PricingCorridor.objects.all(),
    })


def admin_settings(request):
    if "ldg_settings" not in request.session:
        request.session["ldg_settings"] = dict(DEFAULT_SETTINGS)
    cfg = request.session["ldg_settings"]

    if request.method == "POST":
        cfg["brand_name"] = request.POST.get("brand_name", cfg["brand_name"]).strip() or "LongDriveGo"
        cfg["support_email"] = request.POST.get("support_email", cfg["support_email"]).strip()
        cfg["support_phone"] = request.POST.get("support_phone", cfg["support_phone"]).strip()
        cfg["auto_assign"] = request.POST.get("auto_assign") == "on"
        cfg["maintenance_mode"] = request.POST.get("maintenance_mode") == "on"
        request.session.modified = True
        messages.success(request, "Platform settings saved.")
        return redirect("web_admin_settings")

    return render(request, "web_admin/settings.html", {
        "active_tab": "settings",
        "cfg": cfg,
    })
