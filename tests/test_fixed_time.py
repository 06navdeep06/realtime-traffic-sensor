import unittest

from fixed_time import FixedTimeSignal
from grid_network import build_grid


class FixedTime(unittest.TestCase):
    def test_green_rotates_through_every_approach(self):
        graph = build_grid(3, 3)
        signal = FixedTimeSignal(4, graph, phase=2)  # the interior node, 4 approaches
        greens = set()
        for _ in range(16):
            greens.add(signal.green_lane_index)
            signal.update(graph, {})
        self.assertEqual(greens, set(range(len(signal.incoming_lanes))))

    def test_exactly_one_approach_is_green(self):
        graph = build_grid(3, 3)
        signal = FixedTimeSignal(4, graph)
        greens = [lane for lane in signal.incoming_lanes if signal.is_green(lane)]
        self.assertEqual(len(greens), 1)


if __name__ == "__main__":
    unittest.main()
