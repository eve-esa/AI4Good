#!/usr/bin/env python3
"""Print the antipode of a WGS84 point and the two distances to it.

The antipode of (lat, lon) is (-lat, lon + 180 degrees), with longitude
wrapped into (-180, 180]. The through-Earth distance is the diameter 2R.
The surface distance is the great-circle half-circumference pi*R.
R = 6371 km, the conventional mean Earth radius.

References:
- https://en.wikipedia.org/wiki/Antipodes
- https://en.wikipedia.org/wiki/Earth_radius
"""

from __future__ import annotations

import argparse
import math
import sys

# Conventional mean Earth radius (IUGG), kilometres.
MEAN_EARTH_RADIUS_KM = 6371.0


def antipode(lat: float, lon: float) -> tuple[float, float]:
    """Return the antipodal latitude and longitude in degrees."""
    opposite_lon = lon + 180.0
    if opposite_lon > 180.0:
        opposite_lon -= 360.0
    return -lat, opposite_lon


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compute the antipode of a latitude and longitude."
    )
    parser.add_argument("--lat", required=True, type=float, help="Latitude in degrees")
    parser.add_argument("--lon", required=True, type=float, help="Longitude in degrees")
    args = parser.parse_args()

    if not -90 <= args.lat <= 90:
        print(f"error: latitude {args.lat} is outside [-90, 90]", file=sys.stderr)
        return 2
    if not -180 <= args.lon <= 180:
        print(f"error: longitude {args.lon} is outside [-180, 180]", file=sys.stderr)
        return 2

    lat, lon = antipode(args.lat, args.lon)
    through_earth_km = 2.0 * MEAN_EARTH_RADIUS_KM
    surface_km = math.pi * MEAN_EARTH_RADIUS_KM
    print(f"antipode_lat: {lat:.6f}")
    print(f"antipode_lon: {lon:.6f}")
    print(f"through_earth_km: {through_earth_km:.1f}")
    print(f"surface_km: {surface_km:.1f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
