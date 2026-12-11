"""
URL configuration for LongDriveGo project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path
from django.views.generic import RedirectView, TemplateView

from LongDriveGo import admin_views, public_views

urlpatterns = [
    path('', public_views.public_home, name='public_home'),
    path('vehicles/', public_views.vehicle_listing, name='vehicle_listing'),
    path('hubs/', public_views.hub_locations, name='hub_locations'),
    path('api/locate/', public_views.locate_me_api, name='locate_me_api'),
    path('public-website/', RedirectView.as_view(pattern_name='public_home', permanent=False)),
    path('user/', TemplateView.as_view(template_name='user_panel/dashboard.html'), name='user_panel'),
    path('user-panel/', RedirectView.as_view(pattern_name='user_panel', permanent=False)),
    path('staff/', TemplateView.as_view(template_name='staff_panel/dashboard.html'), name='staff_panel'),
    path('staff-panel/', RedirectView.as_view(pattern_name='staff_panel', permanent=False)),
    path('shared-ui/', TemplateView.as_view(template_name='shared_ui/index.html'), name='shared_ui'),
    path('shared-ui', RedirectView.as_view(url='/shared-ui/', permanent=False)),
    path('web-admin/', admin_views.admin_overview, name='web_admin'),
    path('web-admin/fleet/', admin_views.admin_fleet, name='web_admin_fleet'),
    path('web-admin/staff/', admin_views.admin_staff, name='web_admin_staff'),
    path('web-admin/trips/', admin_views.admin_trips, name='web_admin_trips'),
    path('web-admin/pricing/', admin_views.admin_pricing, name='web_admin_pricing'),
    path('web-admin/settings/', admin_views.admin_settings, name='web_admin_settings'),
]
