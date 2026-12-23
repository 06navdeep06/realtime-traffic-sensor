# AI traffic signal control

A traffic simulator whose junctions are controlled by reinforcement learning. Each signal is a
Q-learning agent that watches congestion on the roads feeding into it and learns which approach to
turn green, instead of following a fixed timetable. On a synthetic grid it clears traffic markedly
faster than fixed-time signals.

The road network can come from either place:

- **a synthetic grid** — no API key, no internet, used by the tests and the benchmark;
- **a real city** from OpenStreetMap via OSMnx, with live congestion from the TomTom API.

## See it work, with nothing to set up

Only `networkx` and `numpy` are needed for this part.

```bash
pip install networkx numpy
python benchmark.py
```

```
4x4 grid - 60 vehicles - 400 steps - mean of 3 runs

controller    avg trip time   completed  unfinished
fixed-time            31.54        60.0         0.0
q-learning             7.56        60.0         0.0

Q-learning trips are 76% faster than fixed-time on this run.
```

Both controllers drive the same vehicles over the same roads; only the signals differ. Try a bigger
map: `python benchmark.py --grid 6x6 --vehicles 120 --steps 600 --seeds 5`.

## How it works

| File | Role |
|------|------|
| `rl_agent.py` | Tabular Q-learning: epsilon-greedy choice, Bellman update, save/load. |
| `traffic_signal.py` | One signal = one agent. State is each approach's congestion, discretised; the reward is the negative queue on the red approaches. |
| `fixed_time.py` | The baseline: each approach gets a green turn in order, ignoring traffic. |
| `simulation.py` | Vehicles take shortest paths and stop at red lights; reports average trip time. |
| `grid_network.py` | The synthetic grid, and the feedback that turns vehicle load into congestion. |
| `benchmark.py` | Runs the two controllers head to head and reports the difference. |
| `road_network.py` | The real-city path: OpenStreetMap geometry plus live TomTom congestion. |
| `dashboard.py` | A Streamlit map of a real city, updating as the signals learn. |

The agent's state at a junction is the congestion on each incoming street, each bucketed into four
levels. It is rewarded for keeping the queues on the *other* approaches short, so over a run it
learns to favour the busy direction.

## A real city

This needs the full dependencies and a free TomTom key.

```bash
pip install -r requirements.txt
export TOMTOM_API_KEY=your_key        # Windows: set TOMTOM_API_KEY=your_key
streamlit run dashboard.py
```

The key is read from `TOMTOM_API_KEY` (see `.env.example`). It is never written in the source.
Train agents on a city from the command line with `python train.py`.

## Tests

The suite is offline and fast:

```bash
python -m unittest discover -s tests     # or: pytest tests/
```

It covers the Bellman update, the epsilon-greedy policy, the grid, the fixed-time baseline, a
simulation that gets its vehicles home, and the benchmark.

## Notes

- Earlier versions of these files contained a hard-coded TomTom key. It has been removed; if you
  cloned before that, treat the key as compromised and roll it.
- The scripts named `test_*.py` in the project root are manual checks against the live OSMnx and
  TomTom services, not part of the offline suite.
