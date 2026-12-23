import logging
import random
import unittest

from grid_network import apply_congestion, build_grid
from simulation import Simulation
from traffic_signal import TrafficSignal

logging.disable(logging.CRITICAL)


class SimulationRuns(unittest.TestCase):
    def setUp(self):
        random.seed(0)

    def test_vehicles_reach_their_destination(self):
        graph = build_grid(4, 4)
        sim = Simulation(graph, num_vehicles=40)
        last = {}
        for _ in range(300):
            last = sim.step()
            apply_congestion(graph, last["edge_congestion"])
        self.assertGreater(len(sim.completed_trip_times), 0)
        self.assertTrue(all(t > 0 for t in sim.completed_trip_times))
        self.assertGreaterEqual(last["avg_trip_time"], 0)

    def test_signals_are_created_at_intersections(self):
        graph = build_grid(3, 3)
        sim = Simulation(graph, num_vehicles=5)
        self.assertTrue(sim.traffic_signals)
        self.assertTrue(all(isinstance(s, TrafficSignal) for s in sim.traffic_signals.values()))

    def test_rejects_impossible_requests(self):
        with self.assertRaises(ValueError):
            Simulation(build_grid(2, 2), num_vehicles=0)


if __name__ == "__main__":
    unittest.main()
