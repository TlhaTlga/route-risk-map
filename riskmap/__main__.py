"""Command line: python -m riskmap --start 39.7405,37.0020 --goal 39.7600,37.0290"""
import argparse
import sys
from functools import partial
from pathlib import Path

import osmnx as ox

from .map import build_map
from .risk import add_risk, distance_m, edge_cost, load_hazards
from .routing import NoRoute, find_route

PROFILES = {"Shortest": 0, "Balanced": 3, "Safest": 20}  # name -> caution


def coordinate(text: str) -> tuple[float, float]:
    lat, lon = map(float, text.split(","))
    return lat, lon


def nearest_node(graph, lat: float, lon: float):
    return min(graph.nodes, key=lambda n: distance_m(lat, lon, graph.nodes[n]["y"], graph.nodes[n]["x"]))


def main() -> int:
    parser = argparse.ArgumentParser(prog="riskmap", description=__doc__)
    parser.add_argument("--start", type=coordinate, default=(39.7405, 37.0020))
    parser.add_argument("--goal", type=coordinate, default=(39.7600, 37.0290))
    parser.add_argument("--graph", type=Path, default=Path("data/sivas.graphml"))
    parser.add_argument("--hazards", type=Path, default=Path("data/hazards.yaml"))
    parser.add_argument("-o", "--output", type=Path, default=Path("route.html"))
    args = parser.parse_args()

    graph = ox.load_graphml(args.graph)
    hazards = load_hazards(args.hazards)
    add_risk(graph, hazards)
    start, goal = nearest_node(graph, *args.start), nearest_node(graph, *args.goal)

    routes = {}
    print(f"{'route':<10}{'length':>10}{'exposure':>12}")
    for name, caution in PROFILES.items():
        cost = partial(edge_cost, caution=caution)
        try:
            route = find_route(graph, start, goal, cost)
        except NoRoute as error:
            print(f"error: {error}", file=sys.stderr)
            return 1
        routes[name] = (route, cost)
        print(f"{name:<10}{route.length_m / 1000:>7.2f} km{route.exposure_m:>10.0f} m")

    build_map(graph, hazards, routes).save(args.output)
    print(f"map saved to {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
