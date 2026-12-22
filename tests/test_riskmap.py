import random
from functools import partial

import networkx as nx
import pytest

from riskmap.risk import Hazard, add_risk, distance_m, edge_cost, point_risk
from riskmap.routing import NoRoute, dijkstra, find_route

HAZARD = Hazard("fire", 39.75, 37.01, 500, 0.8)


def test_distance_of_one_degree_latitude():
    assert distance_m(39, 37, 40, 37) == pytest.approx(111_195, rel=0.001)


def test_risk_falls_from_center_to_border():
    assert point_risk(39.75, 37.01, [HAZARD]) == pytest.approx(0.8)
    assert 0 < point_risk(39.752, 37.01, [HAZARD]) < 0.8
    assert point_risk(39.76, 37.01, [HAZARD]) == 0


def test_overlapping_risks_stay_below_one():
    assert point_risk(39.75, 37.01, [HAZARD, HAZARD]) == pytest.approx(0.96)


def test_dijkstra_agrees_with_networkx_on_random_graphs():
    rng = random.Random(1)
    for seed in range(20):
        graph = nx.MultiDiGraph(nx.gnp_random_graph(40, 0.12, seed=seed, directed=True))
        for _, _, edge in graph.edges(data=True):
            edge["length"] = rng.randint(1, 100)
        cost = partial(edge_cost, caution=0)
        try:
            expected = nx.shortest_path_length(graph, 0, 39, weight="length")
        except nx.NetworkXNoPath:
            with pytest.raises(NoRoute):
                dijkstra(graph, 0, 39, cost)
            continue
        assert find_route(graph, 0, 39, cost).length_m == expected


def test_cautious_route_takes_the_detour():
    #  a -- m -- b   short, but m is inside the hazard
    #   \-- d --/    longer and safe
    graph = nx.MultiDiGraph()
    for name, lat, lon in [("a", 39.75, 37.0), ("m", 39.75, 37.01), ("b", 39.75, 37.02), ("d", 39.76, 37.01)]:
        graph.add_node(name, y=lat, x=lon)
    for u, v, length in [("a", "m", 850), ("m", "b", 850), ("a", "d", 1400), ("d", "b", 1400)]:
        graph.add_edge(u, v, length=length)
    add_risk(graph, [HAZARD])
    assert find_route(graph, "a", "b", partial(edge_cost, caution=0)).nodes == ["a", "m", "b"]
    safe = find_route(graph, "a", "b", partial(edge_cost, caution=20))
    assert safe.nodes == ["a", "d", "b"] and safe.exposure_m == 0
