"""Nearest-facility assignment and grid catchment (Voronoi) analysis."""

from __future__ import annotations

import math


def haversine_m(lat1, lon1, lat2, lon2):
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    return 2 * 6371008.8 * math.asin(min(1.0, math.sqrt(a)))


def nearest_facilities(point, facilities):
    scored = []
    for facility in facilities or []:
        dist = haversine_m(point[0], point[1], facility["lat"], facility["lon"])
        scored.append((dist, facility))
    scored.sort(key=lambda item: item[0])
    return [{"facility": fac.get("id", ""), "distance_m": round(dist, 2)} for dist, fac in scored]


def assign_demands(demands, facilities):
    assignments = []
    load = {fac.get("id", ""): {"count": 0, "demand": 0.0} for fac in facilities or []}
    for demand in demands or []:
        ranked = nearest_facilities((demand["lat"], demand["lon"]), facilities)
        if not ranked:
            continue
        best = ranked[0]
        second = ranked[1]["distance_m"] if len(ranked) > 1 else None
        assignments.append(
            {
                "demand_id": demand.get("id", ""),
                "facility": best["facility"],
                "distance_m": best["distance_m"],
                "margin_m": round(second - best["distance_m"], 2) if second else None,
            }
        )
        load[best["facility"]]["count"] += 1
        load[best["facility"]]["demand"] += float(demand.get("weight", 1))
    return {"assignments": assignments, "load": load}


def grid_catchment(facilities, bbox, cols=20, rows=20):
    """Rasterize service areas: each grid cell assigned to nearest facility."""
    min_lat, min_lon, max_lat, max_lon = bbox
    cells = []
    counts = {fac.get("id", ""): 0 for fac in facilities or []}
    for r in range(rows):
        row_cells = []
        lat = min_lat + (r + 0.5) * (max_lat - min_lat) / rows
        for c in range(cols):
            lon = min_lon + (c + 0.5) * (max_lon - min_lon) / cols
            ranked = nearest_facilities((lat, lon), facilities)
            owner = ranked[0]["facility"] if ranked else None
            row_cells.append(owner)
            if owner is not None:
                counts[owner] += 1
        cells.append(row_cells)
    return {"cells": cells, "counts": counts, "cols": cols, "rows": rows}
