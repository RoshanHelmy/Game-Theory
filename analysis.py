"""Run and summarize the four traffic policies for Member 4's evaluation."""
import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from env import STRATEGIES, run_episode

METRICS = ("mean_waiting_time", "throughput", "conflict_rate", "total_payoff")
LABELS = {
    "mean_waiting_time": "Mean waiting time (steps / arrived car)",
    "throughput": "Throughput (departed cars)",
    "conflict_rate": "Conflict rate (events / paired opportunities)",
    "total_payoff": "Total payoff (M1 units)",
}


def collect(seeds, steps=100, arrival_rate=.35):
    """Run every policy on the same seeds to pair demand across comparisons."""
    return [run_episode(strategy, seed, steps, arrival_rate)
            for seed in seeds for strategy in STRATEGIES]


def summarize(episodes):
    rows = []
    for strategy in STRATEGIES:
        group = [item for item in episodes if item["strategy"] == strategy]
        if not group:
            continue
        row = {"strategy": strategy, "runs": len(group)}
        for metric in METRICS:
            values = np.asarray([item[metric] for item in group], dtype=float)
            row[metric] = float(values.mean())
            row[metric + "_std"] = float(values.std(ddof=1)) if len(values) > 1 else 0.0
        rows.append(row)
    return rows


def write_outputs(episodes, output_dir):
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    rows = summarize(episodes)
    (output_dir / "m4_summary.json").write_text(
        json.dumps({"episodes": episodes, "summary": rows}, indent=2), encoding="utf-8")
    with (output_dir / "m4_summary.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    fig, axes = plt.subplots(2, 2, figsize=(11, 7))
    for ax, metric in zip(axes.flat, METRICS):
        data = [[e[metric] for e in episodes if e["strategy"] == strategy]
                for strategy in STRATEGIES]
        ax.boxplot(data, tick_labels=STRATEGIES, showmeans=True)
        ax.set_title(LABELS[metric])
        ax.grid(axis="y", alpha=.25)
    fig.tight_layout()
    fig.savefig(output_dir / "fig_policy_comparison.png", dpi=180)
    plt.close(fig)

    lines = ["# Member 4: Performance Analysis", "",
             f"Results aggregate {rows[0]['runs']} paired runs per policy. "
             "Each policy receives the same seed set, keeping demand comparable.", "",
             "## Metrics", "",
             "- **Mean waiting time:** accumulated queue steps divided by arrivals, including cars left queued at the horizon.",
             "- **Throughput:** number of cars that departed during the episode.",
             "- **Conflict rate:** aggressive/aggressive conflict events divided by selected two-car opportunities; zero opportunities yields zero by the simulator convention.",
             "- **Total payoff:** sum of individual payoff-matrix values for departures.", "",
             "## Aggregate results", "",
             "Values are mean (standard deviation) across seeds.", "",
             "| Policy | Wait (steps/car) | Throughput (cars) | Conflict rate | Total payoff |",
             "|---|---:|---:|---:|---:|"]
    for r in rows:
        lines.append(f"| {r['strategy']} | {r['mean_waiting_time']:.2f} ({r['mean_waiting_time_std']:.2f}) | "
                     f"{r['throughput']:.2f} ({r['throughput_std']:.2f}) | "
                     f"{r['conflict_rate']:.3f} ({r['conflict_rate_std']:.3f}) | "
                     f"{r['total_payoff']:.2f} ({r['total_payoff_std']:.2f}) |")
    lines += ["", "![Policy comparison across repeated seeded episodes](fig_policy_comparison.png)", "",
              "Across this configuration, the traffic light has the lowest conflict rate, but its one-group-per-step capacity reduces throughput and raises waiting time. Its zero conflicts come with zero paired opportunities, so this policy does not test how agents handle simultaneous crossing choices. Random, Nash, and learning have the same mean throughput and waiting time because they use the same service capacity; they differ in actions and resulting payoffs. Learning has a higher mean payoff than Nash in these runs, while its conflict rate is lower, though the standard deviations show variation across seeds. Random has the lowest mean payoff and fewer conflicts than Nash. Total payoff combines departure count with game outcomes and is not a per-car efficiency measure. These findings apply to the implemented payoff matrix, arrival rate, horizon, and policy mechanics.", "",
              "## Single-seed reference", "",
              "The committed M3 handoff (`results/m3_raw.json`, seed 42, 100 steps) is a reproducibility example, not an estimate across traffic conditions:", "",
              "| Policy | Wait | Throughput | Conflict rate | Total payoff |", "|---|---:|---:|---:|---:|"]
    one = {e["strategy"]: e for e in episodes if e["seed"] == 42}
    for strategy in STRATEGIES:
        if strategy in one:
            e = one[strategy]
            lines.append(f"| {strategy} | {e['mean_waiting_time']:.2f} | {e['throughput']} | {e['conflict_rate']:.3f} | {e['total_payoff']:.1f} |")
    (output_dir / "member4_performance.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return rows


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=int, default=100)
    parser.add_argument("--steps", type=int, default=100)
    parser.add_argument("--arrival-rate", type=float, default=.35)
    parser.add_argument("--output-dir", default="results")
    args = parser.parse_args(argv)
    if args.runs < 1:
        parser.error("--runs must be at least 1")
    seeds = range(args.runs)
    episodes = collect(seeds, args.steps, args.arrival_rate)
    rows = write_outputs(episodes, args.output_dir)
    print(json.dumps(rows, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
