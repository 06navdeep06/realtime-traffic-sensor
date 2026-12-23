import math
import unittest

import benchmark


class Benchmark(unittest.TestCase):
    def test_compare_reports_both_controllers_with_finite_numbers(self):
        results = benchmark.compare(rows=3, cols=3, vehicles=20, steps=120, seeds=2)
        self.assertEqual(set(results), {"fixed-time", "q-learning"})
        for row in results.values():
            self.assertTrue(math.isfinite(row["avg_trip_time"]))
            self.assertGreater(row["completed"], 0)

    def test_cli_runs(self):
        self.assertEqual(benchmark.main(["--grid", "3x3", "--vehicles", "15", "--steps", "80", "--seeds", "1"]), 0)


if __name__ == "__main__":
    unittest.main()
