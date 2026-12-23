"""A fixed-time traffic signal: it gives each approach a green turn in order, for a set
number of steps, taking no notice of traffic. It is the baseline the learning
controller in `traffic_signal.py` is measured against, and it shares that class's
interface so the simulation can run either one."""

from __future__ import annotations

import networkx as nx


class FixedTimeSignal:
    def __init__(self, intersection_id: int, graph: nx.MultiDiGraph, phase: int = 10):
        self.id = intersection_id
        self.incoming_lanes = list(graph.in_edges(intersection_id))
        self.phase = max(1, phase)
        self.green_lane_index = 0
        self._steps = 0

    def update(self, graph, vehicle_queues) -> None:
        self._steps += 1
        if self._steps % self.phase == 0 and self.incoming_lanes:
            self.green_lane_index = (self.green_lane_index + 1) % len(self.incoming_lanes)

    def is_green(self, lane) -> bool:
        if not self.incoming_lanes:
            return True
        if not isinstance(lane, tuple) or len(lane) < 2:
            return False
        green = self.incoming_lanes[self.green_lane_index % len(self.incoming_lanes)]
        return green[:2] == lane[:2]
