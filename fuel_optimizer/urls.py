from django.urls import path
from .views import health_check, optimize_route

urlpatterns = [
    path(
        "health/",
        health_check,
        name="health_check"
    ),
    path(
        "optimize/",
        optimize_route,
        name="optimize_route"
    ),
]