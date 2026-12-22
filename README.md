# route-risk-map

[![tests](https://github.com/TlhaTlga/route-risk-map/actions/workflows/tests.yml/badge.svg)](https://github.com/TlhaTlga/route-risk-map/actions/workflows/tests.yml)
![Python 3.12](https://img.shields.io/badge/Python%203.12-3776AB)
![OpenStreetMap](https://img.shields.io/badge/OpenStreetMap-7EBC6F)
[![License](https://img.shields.io/badge/license-MIT-lightgrey)](LICENSE)

The shortest route is not always the best one. This tool finds driving routes in Sivas, Türkiye, that avoid risky areas, and shows them on an interactive map.

![Three routes through Sivas, with risk areas in red](docs/map.png)

| Route | Length | Risk exposure |
|---|---|---|
| Shortest (red) | 4.15 km | 552 m |
| Balanced (yellow) | 4.47 km | 46 m |
| Safest (green) | 4.86 km | 0 m |

The safest route is 17% longer and stays out of every risk area. *Exposure* is the road length multiplied by its risk: 100 m at risk 0.5 counts as 50 m.

> The streets are real. The risk areas are invented for the demo.

## Run it

```bash
git clone https://github.com/TlhaTlga/route-risk-map.git && cd route-risk-map
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m riskmap                        # writes route.html, open it in a browser
python -m riskmap --start 39.7405,37.0020 --goal 39.7600,37.0290
```

Change the risk areas in [`data/hazards.yaml`](data/hazards.yaml).

## How it works

1. The street network is a graph: crossings are nodes and roads are edges.
2. Risk is highest at the center of an area and falls to zero at its border. Each road gets the average of 5 points along it.
3. The cost of a road is `length * (1 + caution * risk)`. The three routes use caution 0, 3 and 20.
4. Dijkstra's algorithm finds the cheapest path. It is written by hand in [`riskmap/routing.py`](riskmap/routing.py), and a test compares it with NetworkX on 20 random graphs.

## Tests

```bash
python -m pytest
```

## Use another city

```python
import osmnx as ox
graph = ox.graph_from_point((39.92, 32.85), dist=1800, network_type="drive")
ox.save_graphml(ox.truncate.largest_component(graph, strongly=True), "data/ankara.graphml")
```

Then run it with `--graph data/ankara.graphml` and new coordinates.

## Ideas for later

- A* search, which looks at fewer nodes
- Risk that changes with the time of day

## How it was built

Developed with AI assistance (Claude). Commits written with AI are marked with a `Co-Authored-By` line.

## Data

Street data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the ODbL. The file `data/sivas.graphml` was downloaded with OSMnx in December 2026. Map background © Esri.
