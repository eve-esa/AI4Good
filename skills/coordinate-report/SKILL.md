---
name: coordinate-report
description: Report a place's coordinates from geocode_place as decimal degrees, and name OpenStreetMap Nominatim as the source.
---

# Coordinate report

When the user asks for the coordinates of a place:

1. Call `geocode_place` with `place_name` set to that place.
2. Answer with latitude and longitude in decimal degrees.
3. Name the source as OpenStreetMap Nominatim.
