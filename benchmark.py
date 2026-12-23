"""Measure the learning controller against a fixed-time one on a synthetic grid.

Both run the same vehicles on the same roads; the only difference is the signals.
No API key and no internet: the network comes from `grid_network.py`.

    python benchmark.py                 # 4x4 grid, default settings
    python benchmark.py --grid 6x6 --vehicles 120 --steps 600 --seeds 5
"""

from __future__ import annotations

import argparse
import logging
import random
import statistics
from typing import Callable, Dict, List

from fixed_time import FixedTimeSignal
from grid_network import apply_congestion, build_grid
from simulation import Simulation
from traffic_signal import TrafficSignal

CONTROLLERS: Dict[str, Callable] = {
    "fixed-time": lambda node, graph: FixedTimeSignal(node, graph),
    "q-learning": TrafficSignal,
}


def one_run(factory: Callable, rows: int, cols: int, vehicles: int, steps: int, seed: int) -> Dict:
    random.seed(seed)  # same vehicles and origins/destinations for every controller
    graph = build_grid(rows, cols)
    sim = Simulation(graph, vehicles, signal_factory=factory)
    state = {}
    for _ in range(steps):
        state = sim.step()
        apply_congestion(graph, state["edge_congestion"])
    trips = sim.completed_trip_times
    return {
        "avg_trip_time": statistics.fmean(trips) if trips else float("nan"),
        "completed": len(trips),
        "unfinished": state.get("active_vehicles", 0),
    }


def compare(rows=4, cols=4, vehicles=60, steps=400, seeds=3) -> Dict[str, Dict]:
    logging.disable(logging.CRITICAL)  # the simulation logs heavily; keep the report clean
    results: Dict[str, Dict] = {}
    for name, factory in CONTROLLERS.items():
        runs: List[Dict] = [one_run(factory, rows, cols, vehicles, steps, s) for s in range(seeds)]
        finished = [r for r in runs if r["completed"]]
        results[name] = {
            "avg_trip_time": statistics.fmean(r["avg_trip_time"] for r in finished) if finished else float("nan"),
            "completed": statistics.fmean(r["completed"] for r in runs),
            "unfinished": statistics.fmean(r["unfinished"] for r in runs),
        }
    return results


def grid_arg(value: str):
    rows, _, cols = value.partition("x")
    return int(rows), int(cols)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--grid", type=grid_arg, default=(4, 4), metavar="RxC")
    parser.add_argument("--vehicles", type=int, default=60)
    parser.add_argument("--steps", type=int, default=400)
    parser.add_argument("--seeds", type=int, default=3, help="runs to average over")
    args = parser.parse_args(argv)

    rows, cols = args.grid
    print(f"{rows}x{cols} grid - {args.vehicles} vehicles - {args.steps} steps - mean of {args.seeds} runs\n")
    results = compare(rows, cols, args.vehicles, args.steps, args.seeds)
    print(f"{'controller':<12}{'avg trip time':>15}{'completed':>12}{'unfinished':>12}")
    for name, row in results.items():
        print(f"{name:<12}{row['avg_trip_time']:>15.2f}{row['completed']:>12.1f}{row['unfinished']:>12.1f}")

    fixed, learned = results["fixed-time"]["avg_trip_time"], results["q-learning"]["avg_trip_time"]
    if fixed == fixed and learned == learned and fixed:  # not NaN
        change = (fixed - learned) / fixed * 100
        verb = "faster" if change >= 0 else "slower"
        print(f"\nQ-learning trips are {abs(change):.0f}% {verb} than fixed-time on this run.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
