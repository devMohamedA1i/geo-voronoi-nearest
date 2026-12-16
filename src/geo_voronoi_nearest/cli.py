"""CLI for geo-voronoi-nearest."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import assign_demands, grid_catchment

DEMO_FACILITIES = [
    {"id": "north", "lat": 48.9, "lon": 2.35},
    {"id": "south", "lat": 48.8, "lon": 2.35},
]


def build_parser():
    p = argparse.ArgumentParser(
        prog="geo-voronoi-nearest", description="Assign demands to nearest facilities."
    )
    p.add_argument(
        "demands", nargs="?", default="-", type=Path, help="JSONL {id, lat, lon, weight}"
    )
    p.add_argument("--facilities", type=Path, required=True)
    p.add_argument("--grid", action="store_true", help="also rasterize catchments")
    p.add_argument("--bbox", default="48.75,2.25,48.95,2.45")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        facilities = json.loads(args.facilities.read_text(encoding="utf-8"))
        if isinstance(facilities, dict):
            facilities = facilities.get("facilities", [])
        text = (
            sys.stdin.read()
            if str(args.demands) == "-"
            else args.demands.read_text(encoding="utf-8")
        )
        demands = (
            [json.loads(line) for line in text.splitlines() if line.strip()]
            if text.strip()
            else [{"id": "d1", "lat": 48.87, "lon": 2.35, "weight": 2}]
        )
        result = assign_demands(demands, facilities)
        if args.grid:
            bbox = [float(v) for v in args.bbox.split(",")]
            result["grid"] = grid_catchment(facilities, bbox)
        print(json.dumps(result, indent=2) if args.json else f"load={result['load']}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
