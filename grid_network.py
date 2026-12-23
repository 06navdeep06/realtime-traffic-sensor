"""A synthetic road network, so the simulator and the RL controller can run with no
API key and no internet. `road_network.py` builds the real thing from OpenStreetMap;
this builds a grid with the same shape the simulation expects.

A node is an intersection; every street is two one-way edges (key 0) carrying `length`
and a `congestion` value in [0, 1] that the controller reads as its state.
"""

from __future__ import annotations

import networkx as nx


def build_grid(rows: int = 4, cols: int = 4, block: float = 120.0) -> nx.MultiDiGraph:
    """A rows x cols Manhattan grid. `block` is the length of one street, in metres."""
    if rows < 2 or cols < 2:
        raise ValueError(f"a grid needs at least 2x2, got {rows}x{cols}")
    graph = nx.MultiDiGraph(name=f"grid-{rows}x{cols}")
    for r in range(rows):
        for c in range(cols):
            graph.add_node(r * cols + c, x=float(c * block), y=float(r * block))

    def street(a: int, b: int) -> None:
        for u, v in ((a, b), (b, a)):  # one edge each way
            graph.add_edge(u, v, key=0, length=block, congestion=0.0)

    for r in range(rows):
        for c in range(cols):
            if c + 1 < cols:
                street(r * cols + c, r * cols + c + 1)
            if r + 1 < rows:
                street(r * cols + c, (r + 1) * cols + c)
    return graph


def apply_congestion(graph: nx.MultiDiGraph, edge_counts, capacity: float = 8.0) -> None:
    """Turn the vehicle counts a step returns into the congestion the next step reads,
    so load on a street feeds back into the signal's view of the world."""
    for u, v, key in graph.edges(keys=True):
        count = edge_counts.get((u, v, key), edge_counts.get((u, v), 0))
        graph[u][v][key]["congestion"] = min(1.0, count / capacity)
