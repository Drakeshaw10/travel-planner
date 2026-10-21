"""Distances on the Earth's surface. Used by the data build and by pricing."""

from math import asin, cos, radians, sin, sqrt

EARTH_RADIUS_KM = 6371.0

# Roads and railways don't run in straight lines. LLD.md estimates real travel
# distance as straight-line distance x 1.3.
ROUTE_FACTOR = 1.3


def straight_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle ("as the crow flies") distance in km, by the haversine formula."""
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * EARTH_RADIUS_KM * asin(sqrt(a))


def route_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Estimated road or rail distance in km."""
    return straight_km(lat1, lon1, lat2, lon2) * ROUTE_FACTOR
