import json
import urllib.request

from django.contrib import messages
from django.http import JsonResponse
from django.shortcuts import redirect, render

from fleet.models import Vehicle
from fleet.services import create_and_auto_assign_booking, ensure_seed_data


RATE_TO_CATEGORY = {
    "1899": "Compact Hatchback",
    "2499": "Executive Sedan",
    "3299": "Highway SUV",
    "4499": "Tourer Van",
}


def public_home(request):
    ensure_seed_data()
    booking_result = request.session.pop("last_booking_result", None)

    if request.method == "POST":
        hub = request.POST.get("pickup_hub", "").strip()
        if hub == "__other__":
            hub = request.POST.get("pickup_hub_other", "").strip() or "Custom Gujarat Hub"

        raw_category = request.POST.get("category", "2499").strip()
        category = RATE_TO_CATEGORY.get(raw_category, raw_category)
        if category not in Vehicle.CATEGORY_RATES:
            category = "Executive Sedan"

        try:
            days = max(1, min(30, int(request.POST.get("days", 1))))
        except ValueError:
            days = 1

        pickup_date = request.POST.get("pickup_date", "").strip()
        customer_name = request.POST.get("customer_name", "").strip() or "Guest Traveler"
        customer_phone = request.POST.get("customer_phone", "").strip()

        booking, assigned = create_and_auto_assign_booking(
            customer_name=customer_name,
            customer_phone=customer_phone,
            pickup_hub=hub,
            category=category,
            days=days,
            pickup_date=pickup_date,
        )

        if assigned:
            request.session["last_booking_result"] = {
                "assigned": True,
                "code": booking.code,
                "vehicle": f"{booking.vehicle.model} ({booking.vehicle.plate})",
                "driver": booking.driver.name,
                "pickup_hub": booking.pickup_hub,
                "total_fare": booking.total_fare,
            }
            messages.success(
                request,
                f"Booking {booking.code} confirmed! Auto-assigned {booking.vehicle.model} ({booking.vehicle.plate}) with driver {booking.driver.name}.",
            )
        else:
            request.session["last_booking_result"] = {
                "assigned": False,
                "code": booking.code,
                "pickup_hub": booking.pickup_hub,
                "total_fare": booking.total_fare,
            }
            messages.warning(
                request,
                f"Booking {booking.code} received (Pending). No free {category} or driver available right now—admin will assign shortly.",
            )
        return redirect("public_home")

    return render(request, "public_website/home.html", {"booking_result": booking_result})


def vehicle_listing(request):
    ensure_seed_data()
    vehicles = Vehicle.objects.all()

    transmission = request.GET.get("transmission", "All").strip()
    fuel = request.GET.get("fuel", "All").strip()
    seats = request.GET.get("seats", "All").strip()
    tariff = request.GET.get("tariff", "daily").strip().lower()
    if tariff not in ("hourly", "daily"):
        tariff = "daily"

    if transmission in (Vehicle.TRANSMISSION_MANUAL, Vehicle.TRANSMISSION_AUTO):
        vehicles = vehicles.filter(transmission=transmission)
    if fuel in (Vehicle.FUEL_PETROL, Vehicle.FUEL_DIESEL):
        vehicles = vehicles.filter(fuel_type=fuel)
    if seats in ("5", "7"):
        vehicles = vehicles.filter(seats=int(seats))

    return render(request, "public_website/vehicles.html", {
        "vehicles": vehicles,
        "selected_transmission": transmission,
        "selected_fuel": fuel,
        "selected_seats": seats,
        "selected_tariff": tariff,
    })


def hub_locations(request):
    hubs = [
        {
            "id": "raidurg",
            "name": "Raidurg Hub",
            "badge": "24/7 Flagship Yard",
            "lat": 17.4349,
            "lng": 78.3826,
            "phone": "+91 90004 78471",
            "tel": "+919000478471",
            "address": "Plot 14, Knowledge City Road, Raidurg, Hyderabad, Telangana 500081",
            "hours": "Open 24/7 (Instant Key Handover)",
        },
        {
            "id": "madhapur",
            "name": "Madhapur Hub",
            "badge": "IT Corridor Hub",
            "lat": 17.4486,
            "lng": 78.3908,
            "phone": "+91 90004 78472",
            "tel": "+919000478472",
            "address": "Survey 42, 100 Feet Road, Madhapur, Hyderabad, Telangana 500081",
            "hours": "06:00 AM - 11:30 PM (Daily)",
        },
        {
            "id": "kukatpally",
            "name": "Kukatpally Hub",
            "badge": "North-West Hub",
            "lat": 17.4948,
            "lng": 78.3996,
            "phone": "+91 90004 78473",
            "tel": "+919000478473",
            "address": "Phase 3, KPHB Main Road, Near JNTU Metro, Kukatpally, Hyderabad, Telangana 500072",
            "hours": "06:00 AM - 11:00 PM (Daily)",
        },
    ]
    return render(request, "public_website/hubs.html", {"hubs": hubs})


def locate_me_api(request):
    """Server-side IP geolocation fallback when browser GPS permission is blocked."""
    endpoints = [
        ("https://ipwho.is/", lambda d: (d.get("success"), d.get("latitude"), d.get("longitude"), d.get("city"))),
        ("http://ip-api.com/json/", lambda d: (d.get("status") == "success", d.get("lat"), d.get("lon"), d.get("city"))),
    ]
    for url, parser in endpoints:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "LongDriveGo/1.0"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                ok, lat, lng, city = parser(data)
                if ok and lat is not None and lng is not None:
                    return JsonResponse({
                        "success": True,
                        "lat": float(lat),
                        "lng": float(lng),
                        "city": city or "",
                    })
        except Exception:
            continue

    return JsonResponse({"success": False, "error": "Unable to detect location"}, status=502)
