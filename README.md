# geo-voronoi-nearest

Nearest-facility assignment and service-area catchment analyzer for delivery/store grids (grid-rasterized Voronoi). Built with Python for geospatial geometry, spatial indexing, and routing, it is designed to run locally and be exercised entirely offline in tests.

## Problem

Catchment analysis answers which facility serves each customer. This analyzer assigns demands by haversine distance with margins and rasterizes service areas on a grid.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Assign demands:

```bash
geo-voronoi-nearest demands.jsonl --facilities facilities.json --json
```

3. Include grid catchments:

```bash
geo-voronoi-nearest demands.jsonl --facilities facilities.json --grid --bbox "48.75,2.25,48.95,2.45"
```

## Architecture

Assignments rank all facilities by haversine distance; margins quantify second-choice gaps. Grid catchment assigns each cell center to its nearest facility, approximating Voronoi areas with counts per facility.

## Usage

```python
from geo_voronoi_nearest import assign_demands

result = assign_demands(demands, facilities)
print(result["load"])
```

CLI flags: positional `demands` (or `-`), required `--facilities PATH`, `--grid`, `--bbox`, and `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
