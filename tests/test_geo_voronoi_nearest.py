import json

from geo_voronoi_nearest import assign_demands, grid_catchment, nearest_facilities
from geo_voronoi_nearest.cli import main

FACILITIES = [
    {"id": "north", "lat": 48.9, "lon": 2.35},
    {"id": "south", "lat": 48.8, "lon": 2.35},
]
DEMANDS = [
    {"id": "d1", "lat": 48.89, "lon": 2.35, "weight": 2},
    {"id": "d2", "lat": 48.81, "lon": 2.35, "weight": 3},
]


def test_assignment_and_margins():
    result = assign_demands(DEMANDS, FACILITIES)
    by_id = {a["demand_id"]: a["facility"] for a in result["assignments"]}
    assert by_id == {"d1": "north", "d2": "south"}
    assert result["load"]["south"]["demand"] == 3
    ranked = nearest_facilities((48.9, 2.35), FACILITIES)
    assert ranked[0]["facility"] == "north"


def test_grid_catchment():
    grid = grid_catchment(FACILITIES, (48.75, 2.25, 48.95, 2.45), cols=4, rows=4)
    assert grid["counts"]["north"] > 0 and grid["counts"]["south"] > 0
    assert sum(grid["counts"].values()) == 16


def test_cli(tmp_path, capsys):
    facilities = tmp_path / "fac.json"
    demands = tmp_path / "dem.jsonl"
    facilities.write_text(json.dumps(FACILITIES))
    demands.write_text("\n".join(json.dumps(d) for d in DEMANDS))
    assert main([str(demands), "--facilities", str(facilities), "--json"]) == 0
    assert '"north"' in capsys.readouterr().out
