import unittest

from grid_network import apply_congestion, build_grid


class Grid(unittest.TestCase):
    def test_shape_and_two_way_streets(self):
        g = build_grid(3, 4)
        self.assertEqual(g.number_of_nodes(), 12)
        self.assertEqual(g.number_of_edges(), 2 * (3 * 3 + 4 * 2))  # each street both ways
        for u, v in list(g.edges()):
            self.assertTrue(g.has_edge(v, u))
            self.assertEqual(g[u][v][0]["congestion"], 0.0)

    def test_interior_nodes_become_intersections(self):
        g = build_grid(3, 3)
        self.assertEqual(g.degree(4), 8)  # the middle node, four two-way streets

    def test_a_grid_needs_two_rows_and_columns(self):
        with self.assertRaises(ValueError):
            build_grid(1, 5)

    def test_congestion_feedback_is_clamped(self):
        g = build_grid(2, 2)
        apply_congestion(g, {(0, 1, 0): 100}, capacity=8.0)
        self.assertEqual(g[0][1][0]["congestion"], 1.0)
        self.assertEqual(g[1][0][0]["congestion"], 0.0)


if __name__ == "__main__":
    unittest.main()
