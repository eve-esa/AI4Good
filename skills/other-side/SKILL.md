---
name: other-side
description: Find the point on the opposite side of Earth from a place, the distance through the planet, and what is there. Use when the user asks for an antipode, the other side of the world, or where a tunnel through Earth would come out.
license: Apache-2.0
compatibility: Requires python3 on PATH, geocode_place, and reverse_geocode_place. The execute tool runs commands in the project root.
metadata:
  author: eve-onboarding
  version: "1.0"
---

# Other side of Earth

## Overview

Find where a straight tunnel through Earth comes out. `scripts/antipode.py` computes the opposite point and the two distances. Do not invent those numbers. Then look up what is at that point.

## When to use

Use this skill when the user asks what is on the other side of the world, the antipode of a place, or where a tunnel through Earth would come out.

## Available scripts

- `scripts/antipode.py` — prints `antipode_lat`, `antipode_lon`, `through_earth_km`, and `surface_km`. Standard library only. Exits 2 when latitude or longitude is out of range.

The antipode of `(lat, lon)` is `(-lat, lon + 180°)`, with longitude wrapped into `(-180, 180]`. Distances use the conventional mean Earth radius, 6371 km. The through-Earth distance is the diameter `2R`. The surface distance is the great-circle half-circumference `πR`.

## Instructions

1. Call `geocode_place` with `{"place_name": "<the place the user named>"}`.
2. From `top_result`, take `lat` and `lon`.
3. Run the script with `execute`. The skill list shows the absolute path of this file. It ends in `SKILL.md`. Replace that ending with `scripts/antipode.py`. Pass that absolute path to `python3`, with `--lat` and `--lon` from `top_result`.

4. If the command exits non-zero, show the error text and stop.
5. Call `reverse_geocode_place` with `{"latitude": ANTIPODE_LAT, "longitude": ANTIPODE_LON}` from the script's `antipode_lat` and `antipode_lon`.
6. Reply with the start place, the antipode coordinates, the reverse-geocode name, `through_earth_km`, and `surface_km`. If the reverse lookup is ocean, say so. Quote the script's numbers. Do not recompute them.
