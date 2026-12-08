from django.contrib import messages
from django.shortcuts import redirect, render

DEFAULT_FLEET = [
    {"id": "LDG-V01", "model": "Toyota Innova Crysta", "category": "Highway SUV", "plate": "KA-01-MG-4421", "status": "Active"},
    {"id": "LDG-V02", "model": "Honda City ZX", "category": "Executive Sedan", "plate": "MH-12-PQ-8810", "status": "Active"},
    {"id": "LDG-V03", "model": "Force Urbania", "category": "Tourer Van", "plate": "DL-04-AB-1904", "status": "Maintenance"},
    {"id": "LDG-V04", "model": "Maruti Ciaz Alpha", "category": "Executive Sedan", "plate": "TN-09-CD-5520", "status": "Active"},
]

DEFAULT_STAFF = [
    {"id": "STF-101", "name": "Rajesh Sharma", "role": "Senior Driver", "city": "Delhi", "status": "On Duty"},
    {"id": "STF-102", "name": "Ananya Nair", "role": "Dispatch Lead", "city": "Bengaluru", "status": "On Duty"},
    {"id": "STF-103", "name": "Vikram Patel", "role": "Senior Driver", "city": "Pune", "status": "Off Duty"},
    {"id": "STF-104", "name": "Karthik Rao", "role": "Fleet Inspector", "city": "Chennai", "status": "On Duty"},
]

DEFAULT_TRIPS = [
    {"id": "TRP-402", "route": "Bengaluru -> Mysuru", "passenger": "Aarav Mehta", "driver": "Ananya Nair", "fare": 3200, "status": "Confirmed"},
    {"id": "TRP-403", "route": "Delhi -> Jaipur", "passenger": "Priya Verma", "driver": "Rajesh Sharma", "fare": 5400, "status": "En Route"},
    {"id": "TRP-404", "route": "Chennai -> Puducherry", "passenger": "Suresh Iyer", "driver": "Unassigned", "fare": 2900, "status": "Pending"},
]

DEFAULT_PRICING = [
    {"id": "ZON-01", "corridor": "Bengaluru <-> Mysuru", "base_fare": 2800, "per_km": 18, "active": True},
    {"id": "ZON-02", "corridor": "Delhi <-> Jaipur", "base_fare": 4900, "per_km": 20, "active": True},
    {"id": "ZON-03", "corridor": "Pune <-> Mumbai", "base_fare": 2600, "per_km": 19, "active": True},
]

DEFAULT_SETTINGS = {
    "brand_name": "LongDriveGo",
    "support_email": "support@longdrivego.com",
    "support_phone": "+91 80 4123 9000",
    "auto_assign": True,
    "maintenance_mode": False,
}


def _ensure_admin_state(request):
    """Initialize session-backed admin data on first visit."""
    if "ldg_fleet" not in request.session:
        request.session["ldg_fleet"] = [dict(item) for item in DEFAULT_FLEET]
    if "ldg_staff" not in request.session:
        request.session["ldg_staff"] = [dict(item) for item in DEFAULT_STAFF]
    if "ldg_trips" not in request.session:
        request.session["ldg_trips"] = [dict(item) for item in DEFAULT_TRIPS]
    if "ldg_pricing" not in request.session:
        request.session["ldg_pricing"] = [dict(item) for item in DEFAULT_PRICING]
    if "ldg_settings" not in request.session:
        request.session["ldg_settings"] = dict(DEFAULT_SETTINGS)


def admin_overview(request):
    _ensure_admin_state(request)
    fleet = request.session["ldg_fleet"]
    staff = request.session["ldg_staff"]
    trips = request.session["ldg_trips"]
    pricing = request.session["ldg_pricing"]

    active_vehicles = sum(1 for v in fleet if v["status"] == "Active")
    maintenance_vehicles = sum(1 for v in fleet if v["status"] == "Maintenance")
    on_duty_staff = sum(1 for s in staff if s["status"] == "On Duty")
    pending_trips = sum(1 for t in trips if t["status"] == "Pending")

    context = {
        "active_tab": "overview",
        "stats": {
            "total_fleet": len(fleet),
            "active_vehicles": active_vehicles,
            "maintenance_vehicles": maintenance_vehicles,
            "total_staff": len(staff),
            "on_duty_staff": on_duty_staff,
            "total_trips": len(trips),
            "pending_trips": pending_trips,
            "active_zones": sum(1 for z in pricing if z["active"]),
        },
        "recent_trips": trips[:5],
        "fleet_preview": fleet[:4],
    }
    return render(request, "web_admin/dashboard.html", context)


def admin_fleet(request):
    _ensure_admin_state(request)
    fleet = request.session["ldg_fleet"]

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add":
            model = request.POST.get("model", "").strip()
            category = request.POST.get("category", "Executive Sedan").strip()
            plate = request.POST.get("plate", "").strip().upper()
            if model and plate:
                next_num = len(fleet) + 1
                fleet.insert(0, {
                    "id": f"LDG-V{next_num:02d}",
                    "model": model,
                    "category": category,
                    "plate": plate,
                    "status": "Active",
                })
                request.session.modified = True
                messages.success(request, f"Vehicle {model} ({plate}) added to fleet.")
            else:
                messages.error(request, "Please provide both vehicle model and plate number.")
        elif action == "toggle":
            vid = request.POST.get("vehicle_id")
            for vehicle in fleet:
                if vehicle["id"] == vid:
                    vehicle["status"] = "Maintenance" if vehicle["status"] == "Active" else "Active"
                    request.session.modified = True
                    messages.success(request, f"Updated {vehicle['id']} status to {vehicle['status']}.")
                    break
        elif action == "delete":
            vid = request.POST.get("vehicle_id")
            request.session["ldg_fleet"] = [v for v in fleet if v["id"] != vid]
            request.session.modified = True
            messages.success(request, f"Removed vehicle {vid}.")
        return redirect("web_admin_fleet")

    query = request.GET.get("q", "").strip().lower()
    filtered = [
        v for v in fleet
        if not query or query in v["model"].lower() or query in v["plate"].lower() or query in v["category"].lower()
    ]
    return render(request, "web_admin/fleet.html", {
        "active_tab": "fleet",
        "fleet": filtered,
        "query": request.GET.get("q", ""),
    })


def admin_staff(request):
    _ensure_admin_state(request)
    staff = request.session["ldg_staff"]

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add":
            name = request.POST.get("name", "").strip()
            role = request.POST.get("role", "Senior Driver").strip()
            city = request.POST.get("city", "").strip()
            if name and city:
                next_num = 101 + len(staff)
                staff.insert(0, {
                    "id": f"STF-{next_num}",
                    "name": name,
                    "role": role,
                    "city": city,
                    "status": "On Duty",
                })
                request.session.modified = True
                messages.success(request, f"Added {name} to staff directory.")
            else:
                messages.error(request, "Please provide both name and city.")
        elif action == "toggle":
            sid = request.POST.get("staff_id")
            for member in staff:
                if member["id"] == sid:
                    member["status"] = "Off Duty" if member["status"] == "On Duty" else "On Duty"
                    request.session.modified = True
                    messages.success(request, f"{member['name']} is now {member['status']}.")
                    break
        return redirect("web_admin_staff")

    return render(request, "web_admin/staff.html", {
        "active_tab": "staff",
        "staff": staff,
    })


def admin_trips(request):
    _ensure_admin_state(request)
    trips = request.session["ldg_trips"]
    staff = request.session["ldg_staff"]

    if request.method == "POST":
        tid = request.POST.get("trip_id")
        new_status = request.POST.get("status")
        driver = request.POST.get("driver")
        for trip in trips:
            if trip["id"] == tid:
                if new_status:
                    trip["status"] = new_status
                if driver:
                    trip["driver"] = driver
                request.session.modified = True
                messages.success(request, f"Updated trip {tid}.")
                break
        return redirect("web_admin_trips")

    status_filter = request.GET.get("status", "All")
    filtered = trips if status_filter == "All" else [t for t in trips if t["status"] == status_filter]
    return render(request, "web_admin/trips.html", {
        "active_tab": "trips",
        "trips": filtered,
        "status_filter": status_filter,
        "drivers": [s["name"] for s in staff],
    })


def admin_pricing(request):
    _ensure_admin_state(request)
    pricing = request.session["ldg_pricing"]

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "add":
            corridor = request.POST.get("corridor", "").strip()
            base_fare = request.POST.get("base_fare", "0").strip()
            per_km = request.POST.get("per_km", "0").strip()
            if corridor and base_fare.isdigit() and per_km.isdigit():
                pricing.insert(0, {
                    "id": f"ZON-{len(pricing) + 1:02d}",
                    "corridor": corridor,
                    "base_fare": int(base_fare),
                    "per_km": int(per_km),
                    "active": True,
                })
                request.session.modified = True
                messages.success(request, f"Added corridor {corridor}.")
            else:
                messages.error(request, "Enter a corridor name and valid numeric fares.")
        elif action == "toggle":
            zid = request.POST.get("zone_id")
            for zone in pricing:
                if zone["id"] == zid:
                    zone["active"] = not zone["active"]
                    request.session.modified = True
                    messages.success(request, f"Updated {zone['corridor']} availability.")
                    break
        return redirect("web_admin_pricing")

    return render(request, "web_admin/pricing.html", {
        "active_tab": "pricing",
        "pricing": pricing,
    })


def admin_settings(request):
    _ensure_admin_state(request)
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
