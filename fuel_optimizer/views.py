from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from requests.exceptions import RequestException

from .serializers import RouteRequestSerializer
from .services.routing import get_route
from .services.station_locator import find_nearby_stations
from .services.fuel_optimizer import optimize_fuel_stops


@api_view(["GET"])
def health_check(request):
    return Response({
        "status": "success",
        "message": "FuelRoute API is running",
        "vehicle_range_miles": 500,
        "fuel_efficiency_mpg": 10
    })


@api_view(["POST"])
def optimize_route(request):

    serializer = RouteRequestSerializer(
        data=request.data
    )

    if not serializer.is_valid():
        return Response({
            "status": "error",
            "errors": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

    start = serializer.validated_data["start_location"]
    end = serializer.validated_data["end_location"]

    try:

        route = get_route(start, end)

        stations = find_nearby_stations(route, 25)

        result = optimize_fuel_stops(route, stations)

        return Response({
            "status": "success",
            "start_location": start,
            "end_location": end,
            "route": {
                "distance_miles": route["distance_miles"],
                "duration_hours": route["duration_hours"],
                "geometry": route["geometry"]
            },
            "available_stations": len(stations),
            "fuel_optimization": result
        }, status=status.HTTP_200_OK)

    except ValueError as error:

        return Response({
            "status": "error",
            "message": str(error)
        }, status=status.HTTP_400_BAD_REQUEST)

    except RequestException:

        return Response({
            "status": "error",
            "message": "External routing service unavailable."
        }, status=status.HTTP_503_SERVICE_UNAVAILABLE)