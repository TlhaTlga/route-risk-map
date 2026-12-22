"""Dijkstra's algorithm, written by hand to show how it works."""
from __future__ import annotations

import heapq
from collections.abc import Callable
from dataclasses import dataclass


class NoRoute(Exception):
    pass


@dataclass(frozen=True)
class Route:
    nodes: list
    length_m: float
    exposure_m: float  # sum of length x risk: "metres driven at full risk"


def cheapest_edge(graph, u, v, cost: Callable[[dict], float]) -> dict:
    """Two crossings can be connected by several roads. Use the cheapest one."""
    return min(graph[u][v].values(), key=cost)


def dijkstra(graph, start, goal, cost: Callable[[dict], float]) -> list:
    best = {start: 0.0}
    previous = {}
    done = set()
    queue = [(0.0, start)]
    while queue:
        total, node = heapq.heappop(queue)
        if node == goal:
            path = [node]
            while node != start:
                node = previous[node]
                path.append(node)
            return path[::-1]
        if node in done:  # an old, more expensive entry
            continue
        done.add(node)
        for neighbor in graph[node]:
            new_total = total + cost(cheapest_edge(graph, node, neighbor, cost))
            if new_total < best.get(neighbor, float("inf")):
                best[neighbor] = new_total
                previous[neighbor] = node
                heapq.heappush(queue, (new_total, neighbor))
    raise NoRoute(f"No route from {start} to {goal}")


def find_route(graph, start, goal, cost: Callable[[dict], float]) -> Route:
    nodes = dijkstra(graph, start, goal, cost)
    edges = [cheapest_edge(graph, u, v, cost) for u, v in zip(nodes, nodes[1:])]
    return Route(nodes, sum(e["length"] for e in edges), sum(e["length"] * e.get("risk", 0) for e in edges))
