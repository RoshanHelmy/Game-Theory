"""Run reproducible M3 traffic policy episodes and save an M4 handoff JSON."""
import argparse
import json
from pathlib import Path

from env import STRATEGIES, run_episode


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scenario", choices=(*STRATEGIES, "all"), default="all")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--arrival-rate", type=float, default=.35)
    parser.add_argument("--output", default="results/m3_raw.json")
    parser.add_argument("--trace", action="store_true", help="include per-step trace")
    args = parser.parse_args(argv)
    strategies = STRATEGIES if args.scenario == "all" else (args.scenario,)
    episodes, traces = [], {}
    for strategy in strategies:
        result = run_episode(strategy, args.seed, args.steps, args.arrival_rate, args.trace)
        if args.trace:
            summary, trace = result
            traces[strategy] = trace
        else:
            summary = result
        episodes.append(summary)
    payload = {"schema_version": 1, "episodes": episodes,
               "metric_definitions": {
                   "mean_waiting_time": "sum of accumulated queue steps / arrived vehicles (including vehicles still queued)",
                   "throughput": "count of departed vehicles during the episode",
                   "conflict_rate": "conflicting pair events / max(1, pair_opportunities)",
                   "total_payoff": "sum of individual M1 payoff values for departures",
               }}
    if args.trace:
        payload["step_trace"] = traces
    path = Path(args.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(path), "episodes": episodes}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
