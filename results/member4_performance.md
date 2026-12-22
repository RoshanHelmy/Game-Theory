# Member 4: Performance Analysis

Results aggregate 100 paired runs per policy. Each policy receives the same seed set, keeping demand comparable.

## Metrics

- **Mean waiting time:** accumulated queue steps divided by arrivals, including cars left queued at the horizon.
- **Throughput:** number of cars that departed during the episode.
- **Conflict rate:** aggressive/aggressive conflict events divided by selected two-car opportunities; zero opportunities yields zero by the simulator convention.
- **Total payoff:** sum of individual payoff-matrix values for departures.

## Aggregate results

Values are mean (standard deviation) across seeds.

| Policy | Wait (steps/car) | Throughput (cars) | Conflict rate | Total payoff |
|---|---:|---:|---:|---:|
| random | 0.54 (0.17) | 138.80 (9.76) | 0.055 (0.035) | -67.21 (37.39) |
| traffic_light | 15.00 (2.78) | 98.22 (1.37) | 0.000 (0.000) | 0.00 (0.00) |
| nash | 0.54 (0.17) | 138.80 (9.76) | 0.100 (0.044) | 126.28 (18.59) |
| learning | 0.54 (0.17) | 138.80 (9.76) | 0.073 (0.056) | 222.11 (31.11) |

![Policy comparison across repeated seeded episodes](fig_policy_comparison.png)

Across this configuration, the traffic light has the lowest conflict rate, but its one-group-per-step capacity reduces throughput and raises waiting time. Its zero conflicts come with zero paired opportunities, so this policy does not test how agents handle simultaneous crossing choices. Random, Nash, and learning have the same mean throughput and waiting time because they use the same service capacity; they differ in actions and resulting payoffs. Learning has a higher mean payoff than Nash in these runs, while its conflict rate is lower, though the standard deviations show variation across seeds. Random has the lowest mean payoff and fewer conflicts than Nash. Total payoff combines departure count with game outcomes and is not a per-car efficiency measure. These findings apply to the implemented payoff matrix, arrival rate, horizon, and policy mechanics.

## Single-seed reference

The committed M3 handoff (`results/m3_raw.json`, seed 42, 100 steps) is a reproducibility example, not an estimate across traffic conditions:

| Policy | Wait | Throughput | Conflict rate | Total payoff |
|---|---:|---:|---:|---:|
| random | 0.86 | 141 | 0.039 | -89.0 |
| traffic_light | 15.28 | 98 | 0.000 | 0.0 |
| nash | 0.86 | 141 | 0.118 | 125.0 |
| learning | 0.86 | 141 | 0.039 | 257.0 |
