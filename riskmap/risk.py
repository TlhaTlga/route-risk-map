"""Risk model: how dangerous is a point, and how expensive is a road?"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import yaml

EARTH_RADIUS_M = 6_371_000


@dataclass(frozen=True)
class Hazard:
    name: str
    lat: float
    lon: float
    radius_m: float
    level: float  # 0 = harmless, 1 = most dangerous


def load_hazards(path: Path) -> list[Hazard]:
    return [Hazard(**item) for item in yaml.safe_load(path.read_text(encoding="utf-8"))["hazards"]]


def distance_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance (haversine)."""
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2
         + math.cos(p1) * math.cos(p2) * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 2 * EARTH_RADIUS_M * math.asin(math.sqrt(a))


def point_risk(lat: float, lon: float, hazards: list[Hazard]) -> float:
    """Risk from 0 to 1. Highest at the center of a hazard, zero at its border.

    Overlapping hazards combine like independent probabilities: 1 - (1-a)(1-b).
    """
    safe = 1.0
    for hazard in hazards:
        distance = distance_m(lat, lon, hazard.lat, hazard.lon)
        if distance < hazard.radius_m:
            safe *= 1 - hazard.level * (1 - distance / hazard.radius_m)
    return 1 - safe


def add_risk(graph, hazards: list[Hazard], samples: int = 5) -> None:
    """Store the average risk of each road as edge['risk']."""
    for u, v, edge in graph.edges(data=True):
        if "geometry" in edge:  # curved road
            points = [edge["geometry"].interpolate(i / (samples - 1), normalized=True) for i in range(samples)]
            coordinates = [(p.y, p.x) for p in points]
        else:
            a, b = graph.nodes[u], graph.nodes[v]
            coordinates = [(a["y"] + (b["y"] - a["y"]) * i / (samples - 1),
                            a["x"] + (b["x"] - a["x"]) * i / (samples - 1)) for i in range(samples)]
        edge["risk"] = sum(point_risk(lat, lon, hazards) for lat, lon in coordinates) / samples


def edge_cost(edge: dict, caution: float) -> float:
    """caution=0 is the shortest route. Higher values accept longer detours."""
    return edge["length"] * (1 + caution * edge.get("risk", 0))
