"""Draw the routes and hazards on an interactive map."""
import folium

from .routing import cheapest_edge

COLORS = {"Shortest": "#d62839", "Balanced": "#f4a300", "Safest": "#1a936f"}


def route_points(graph, route, cost) -> list[tuple[float, float]]:
    points = []
    for u, v in zip(route.nodes, route.nodes[1:]):
        edge = cheapest_edge(graph, u, v, cost)
        if "geometry" in edge:
            points += [(lat, lon) for lon, lat in edge["geometry"].coords]
        else:
            points += [(graph.nodes[n]["y"], graph.nodes[n]["x"]) for n in (u, v)]
    return points


def build_map(graph, hazards, routes: dict) -> folium.Map:
    """routes: name -> (Route, cost function)"""
    m = folium.Map(tiles=None, zoom_control=False)
    folium.TileLayer("Esri.WorldGrayCanvas", control=False).add_to(m)
    for hazard in hazards:
        for share in (1, 0.66, 0.33):  # darker towards the center, like the risk model
            folium.Circle((hazard.lat, hazard.lon), radius=hazard.radius_m * share, stroke=share == 1, weight=1,
                          color="#d62839", fill=True, fill_opacity=0.12 * hazard.level + 0.03,
                          tooltip=f"{hazard.name} (level {hazard.level})").add_to(m)
    everything = []
    for name, (route, cost) in routes.items():
        points = route_points(graph, route, cost)
        everything += points
        layer = folium.FeatureGroup(name=f"{name}: {route.length_m / 1000:.2f} km, exposure {route.exposure_m:.0f} m")
        folium.PolyLine(points, color=COLORS.get(name, "#3366cc"), weight=6, opacity=0.85, tooltip=name).add_to(layer)
        layer.add_to(m)
    folium.Marker(everything[0], tooltip="Start", icon=folium.Icon(color="blue", icon="play")).add_to(m)
    folium.Marker(everything[-1], tooltip="Goal", icon=folium.Icon(color="darkblue", icon="flag")).add_to(m)
    folium.LayerControl(position="topleft", collapsed=False).add_to(m)
    m.fit_bounds([[min(p[i] for p in everything) for i in (0, 1)], [max(p[i] for p in everything) for i in (0, 1)]])
    return m
