# Smart Traffic Control: Game Theory Project

## Abstract

This project models two cars choosing actions at an intersection as a game, extends the analysis to sequential arrival and repeated learning, and simulates four control policies. The report combines the normal-form, extensive-form, belief and learning, simulation, and performance analyses. Member 4 compares random, traffic-light, Nash, and learning policies over 100 paired arrival seeds.

## Introduction

The project studies how strategic decisions affect safety, delay, throughput, and payoff at a traffic intersection. It uses a shared payoff model for agent decisions, then evaluates policy behavior in a seeded queueing simulation. All payoff values are model units, and simulation results depend on the stated assumptions and operating conditions.

# Member 1 Report Sections: Normal-Form Analysis and Decision Mechanism

## 1. Normal-Form Model of the Intersection Game

Two cars reach an uncontrolled intersection at the same time. Each car is an intelligent agent that chooses one action simultaneously, without communicating:

- **Aggressive (A):** accelerate through and claim the right of way.
- **Cautious Go (C):** slow down, check the conflict, then proceed.
- **Yield (Y):** stop and let the other car pass first.
- **Stall (S):** stop and wait a full signal cycle without a clear reason.

Payoffs are the negative of cost, where cost = delay + collision risk (higher is better). The game is symmetric, so the column player's payoff is the transpose of the row player's. Each cell shows (Car 1 payoff, Car 2 payoff):

| Car 1 \ Car 2 | Aggressive | Cautious | Yield | Stall |
|---|---|---|---|---|
| **Aggressive** | (-10, -10) | (4, -1) | (5, -2) | (6, -5) |
| **Cautious** | (-1, 4) | (0, 0) | (3, -1) | (1, -4) |
| **Yield** | (-2, 5) | (-1, 3) | (-4, -4) | (2, -6) |
| **Stall** | (-5, 6) | (-4, 1) | (-6, 2) | (-8, -8) |

Reading the payoffs: two aggressive cars collide (-10 each). Going while the other car holds back is rewarded (+4 to +6). Two yielding cars deadlock (-4 each). Stalling is always costly.

## 2. Best Response

A best response is the action that maximizes a car's expected payoff given what it expects the other car to do. Against each pure opponent action:

| Opponent plays | Best response | Payoff |
|---|---|---|
| Aggressive | Cautious | -1 |
| Cautious | Aggressive | 4 |
| Yield | Aggressive | 5 |
| Stall | Aggressive | 6 |

Against a mixed belief, let p be the probability that the opponent is Aggressive (opponent plays only A or C). Then E[Aggressive] = -10p + 4(1-p) and E[Cautious] = -p. Aggressive is the best response when p < 4/13 â‰ˆ 0.308, and Cautious is the best response when p > 4/13 (Figure 1, left).

## 3. Dominance and Iterated Elimination of Strictly Dominated Strategies (IESDS)

An action is strictly dominated if another action gives a strictly higher payoff against every opponent action.

- **Round 1:** *Stall* is strictly dominated (by Cautious and by Yield): it earns less than them against every opponent action (e.g. against Aggressive: -5 vs -1 or -2). A rational car never stalls, so Stall is eliminated for both cars.
- **Round 2:** With Stall removed, *Yield* becomes strictly dominated by Cautious (-1 > -2 against Aggressive, 0 > -1 against Cautious, 3 > -4 against Yield). Yield was not dominated in round 1, because against a stalled opponent Yield paid 2 versus 1 for Cautious. Removing Stall is what exposes it.
- **Round 3:** No further strictly dominated actions exist.

The game reduces to a 2x2 game on {Aggressive, Cautious}:

| | Aggressive | Cautious |
|---|---|---|
| **Aggressive** | (-10, -10) | (4, -1) |
| **Cautious** | (-1, 4) | (0, 0) |

This is a game of Chicken: each car wants to be the one that goes while the other holds back.

## 4. Pure-Strategy Nash Equilibria

A pure Nash equilibrium is a pair of actions where neither car can gain by changing its action alone. There are two, both asymmetric:

- **(Aggressive, Cautious):** payoffs (4, -1)
- **(Cautious, Aggressive):** payoffs (-1, 4)

(Aggressive, Aggressive) is not an equilibrium, because switching to Cautious improves a car's payoff from -10 to -1. (Cautious, Cautious) is not an equilibrium either, because switching to Aggressive improves it from 0 to 4. Both pure equilibria are stable but unfair, and the cars have no way to decide which one to play. That coordination problem motivates the mixed equilibrium and the learning component.

## 5. Mixed-Strategy Nash Equilibrium

In a mixed equilibrium each car randomizes so that the other car is indifferent between its actions. Let p = P(Aggressive). Indifference gives:

-10p + 4(1-p) = -p, which gives 4 = 13p, so **p = 4/13 â‰ˆ 0.308**.

Each car is Aggressive with probability 4/13 and Cautious with probability 9/13. Each car's expected payoff is **-4/13 â‰ˆ -0.308**. The probability of a collision (both Aggressive) is (4/13)^2 â‰ˆ 0.095. Support enumeration on the full 4x4 game (nashpy) finds exactly three equilibria: the two pure ones and this mixed one. Against the mixed strategy, Aggressive and Cautious both earn -0.308, while Yield earns -1.308 and Stall earns -4.308, so neither is a profitable deviation.

**Efficiency comparison (sum of both payoffs):** the pure equilibria give +3, the mixed equilibrium gives about -0.62, and both Aggressive gives -20. The mixed equilibrium is the symmetric, fair option but loses efficiency (and risks collisions), which is the gap that a smart controller or learned conventions can close (see the simulation and performance analysis).

## 6. Decision-Making Mechanism (`decision.py`)

Each car agent calls `get_action(game, beliefs, mode)`, which supports four modes:

| Mode | Behaviour |
|---|---|
| `best_response` | Computes the expected payoff of each action against the car's current belief about the opponent (from the belief module) and plays the maximizer. |
| `nash` | Samples from the equilibrium strategy: IESDS first, then the symmetric mixed Nash (A with prob. 4/13, C with prob. 9/13). |
| `maximin` | Plays the safest action (the best worst-case payoff), which is Cautious. |
| `random` | Uniform baseline for the performance comparison. |

Tests with 1000 draws per mode: a belief that the opponent is aggressive (90%) leads to Cautious every time, a belief that the opponent is cautious (90%) leads to Aggressive every time, and `nash` plays Aggressive about 32% of the time, matching 4/13 = 30.8% up to sampling noise.

![Figure 1: Expected payoff against belief, and best-response correspondences with the three equilibria](../results/fig_best_response_nash.png)

*Figure 1.* Left: expected payoffs cross at p* = 4/13. Right: the best-response correspondences of the two cars intersect at three points, the two pure equilibria (corners) and the mixed equilibrium (4/13, 4/13).

# Member 2 Report Sections: Extensive Form, Beliefs and Learning

## 7. Extensive Form: Sequential Arrival

Car 1 now reaches the intersection first. Car 2 sees Car 1's action and then chooses its own, using the same actions and payoffs as the normal-form game. This is a game of perfect information, so it can be solved by backward induction.

![Figure 2: Game tree with backward induction choices in red](../results/fig_game_tree.png)

*Figure 2.* Game tree. Each leaf shows (Car 1 payoff, Car 2 payoff).

**Step 1 (Car 2).** If Car 1 is Aggressive, Car 2's best reply is Cautious (-1). If Car 1 is Cautious, Yield or Stall, Car 2's best reply is Aggressive.

**Step 2 (Car 1).** Anticipating these replies, Car 1 earns 4 from Aggressive, -1 from Cautious, -2 from Yield and -5 from Stall, so it chooses Aggressive.

The subgame-perfect equilibrium is: Car 1 plays Aggressive; Car 2 plays Cautious after Aggressive and Aggressive after any other action. The outcome is (Aggressive, Cautious) with payoffs (4, -1), so the first car to arrive has an advantage.

The other pure equilibrium, (Cautious, Aggressive), would need Car 2 to threaten to be Aggressive whatever Car 1 does. That threat is not credible: after Car 1 is Aggressive, carrying it out gives Car 2 -10 instead of -1. Sequential timing therefore selects one of the two pure equilibria.

## 8. Beliefs About the Opponent

When a car cannot see the opponent's current move, it keeps a belief about the opponent's driver type, aggressive or cautious, and updates it with Bayes' rule after each observed action:

P(type | action) = P(action | type) P(type) / P(action)

The likelihoods are modelling assumptions:

| Type | Aggressive | Cautious | Yield | Stall |
|---|---|---|---|---|
| aggressive | 0.70 | 0.20 | 0.08 | 0.02 |
| cautious | 0.10 | 0.60 | 0.25 | 0.05 |

The belief gives a predicted probability for each action, which is passed to the decision module (Section 6). Starting from 0.5, two Aggressive observations raise P(aggressive type) to 0.980. Five Cautious observations then lower it to 0.168, and only at that point does the best response switch from Cautious to Aggressive. The car is slow to take risks after seeing aggressive behaviour. The model assumes the opponent's type stays fixed.

## 9. Learning: Fictitious Play

In repeated rounds each car counts the opponent's past actions, treats their frequencies as its belief and plays a best response. We ran 200 independent runs of 200 rounds and measured the last 50 rounds of each.

| Starting beliefs | Collision rate | Rounds at a pure equilibrium | Mean total payoff |
|---|---|---|---|
| Identical | 0.0% | 100% | 3.00 |
| Random | 1.55% | 95% | 2.54 |

![Figure 3: Share of Aggressive play over time](../results/fig_fictitious_play.png)

*Figure 3.* One example run for each setting.

With identical starting beliefs the cars at first move in lockstep (both Aggressive or both Cautious) until an exact tie, broken at random, separates them. In these runs the learners then settled into one car going and the other holding back. With random starting beliefs most runs also reach this convention. Compared with the mixed equilibrium (total payoff about -0.62, collision probability about 9.5%), learned behaviour is more efficient and safer in these experiments, although one car keeps the better payoff.

# Member 3: Agents, Environment, and Simulation

## System design

The M3 implementation models four FIFO approach queues (north, south, east,
west). A seeded NumPy generator creates independent arrivals for each approach
at each simulation step. The intersection selects the oldest waiting car from
each of the north/south and east/west movement groups, so at most two cars act
at once. Waiting time is measured in simulation steps.

## Agents and integration

`CarAgent` stores arrival time, approach/lane, priority, driver type, waiting
time, Bayesian belief state, and optional fictitious-play learner. M1's
`TrafficGame` and `get_action` remain the payoff and decision source for the
random and Nash policies. `safe_get_action` validates the returned label and
uses a valid game action as fallback. The learning policy delegates to M2's
`FictitiousPlayLearner`; paired cars observe each other's resolved actions.
`BeliefModel` is available per car and safely ignores unknown observations or
updates with zero likelihood mass.

The traffic-light policy uses a deterministic two-step alternating
north/south versus east/west phase and only serves the green movement group.
It selects at most one FIFO head per simulation step, so its capacity is lower
than the other three policies, which can serve one car from each movement group
(up to two cars per step). The observed 98 departures from 141 arrivals in the
100-step, seed-42 run are therefore an intentional capacity/phase effect, not a
lost-queue bug: 43 cars remain queued when the horizon ends. Each queue is
retained between phases. In the other policies, signal phase is recorded but
does not override the agent policy. M2's `backward_induction` remains available
for future sequential/priority experiments; the current four-policy benchmark
uses simultaneous pair decisions.

## Simulation and conflict accounting

At each step the phase advances, arrivals join their approach queues, and
waiting cars accrue one step. Selected cars choose actions simultaneously.
An Aggressive/Aggressive pair is recorded as one conflict event; the higher
priority car (then earlier arrival, then lower ID) proceeds and the other
resolves as Yield. Departures earn the corresponding M1 payoff-matrix value.
A lone departure is evaluated against a Cautious background action.

## Results handoff

Run `python run_simulation.py --scenario all --seed 42 --output
results/m3_raw.json`. Each item in `episodes` contains strategy, seed, steps,
arrivals, departures, throughput (departed vehicles), pair_opportunities,
mean_waiting_time
(queue steps per arrived vehicle, including cars still queued), conflicts,
conflict_rate (conflicting pair events divided by `max(1, pair_opportunities)`,
where a pair opportunity is a step where two cars were selected), and total_payoff
(sum of individual M1 payoff units). `--trace` adds per-step phases, IDs,
actions, conflict flags, and payoffs. The same seed is used for every scenario;
arrivals, driver types, and priorities use a separate seeded stream to keep
demand identical across policies. Policy actions use another seeded stream.

Member 4 should confirm the conflict-rate denominator before final plots. The
current denominator is an explicit M3 convention, not a pre-existing M4
contract. Raw output uses JSON with `schema_version` and an `episodes` list.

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

![Policy comparison across repeated seeded episodes](../results/fig_policy_comparison.png)

The traffic-light policy trades throughput for conflict avoidance because it serves only one movement group per step. Random and Nash policies serve both movement groups when available, but their risk and payoff differ with action selection. Learning can improve coordination through repeated observations; its measured effect should be read alongside the per-seed spread. Total payoff depends on both the number of departures and their game outcomes, so it is not a per-car efficiency measure.

## Single-seed reference

The committed M3 handoff (`results/m3_raw.json`, seed 42, 100 steps) is a reproducibility example, not an estimate across traffic conditions:

| Policy | Wait | Throughput | Conflict rate | Total payoff |
|---|---:|---:|---:|---:|
| random | 0.86 | 141 | 0.039 | -89.0 |
| traffic_light | 15.28 | 98 | 0.000 | 0.0 |
| nash | 0.86 | 141 | 0.118 | 125.0 |
| learning | 0.86 | 141 | 0.039 | 257.0 |

## Conclusion

The normal-form analysis exposes a coordination problem: aggressive play can earn a high payoff against a cautious opponent but creates conflict when both cars choose it. The sequential model gives the first mover an advantage, while repeated fictitious play can settle into asymmetric conventions. In the queue simulation, the traffic light prevents paired conflicts by restricting service, at the cost of throughput and waiting time. Across 100 paired seeds, the learning policy earns the highest average total payoff among the compared policies, with fewer conflicts than Nash play; random play has lower payoff and lower conflict rate than Nash. These comparisons describe this model and its assumptions, rather than guaranteeing field performance. Future work should examine more arrival rates, intersection geometry, and fairness measures such as per-car payoff.

## Reproducibility

Install dependencies with `pip install -r requirements.txt`, then run `python analysis.py --runs 100 --steps 100 --output-dir results`. The analysis stores the raw episodes, summary tables, plot, and Member 4 section under `results/`.

