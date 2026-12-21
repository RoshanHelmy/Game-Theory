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

Against a mixed belief, let p be the probability that the opponent is Aggressive (opponent plays only A or C). Then E[Aggressive] = -10p + 4(1-p) and E[Cautious] = -p. Aggressive is the best response when p < 4/13 ≈ 0.308, and Cautious is the best response when p > 4/13 (Figure 1, left).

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

-10p + 4(1-p) = -p, which gives 4 = 13p, so **p = 4/13 ≈ 0.308**.

Each car is Aggressive with probability 4/13 and Cautious with probability 9/13. Each car's expected payoff is **-4/13 ≈ -0.308**. The probability of a collision (both Aggressive) is (4/13)^2 ≈ 0.095. Support enumeration on the full 4x4 game (nashpy) finds exactly three equilibria: the two pure ones and this mixed one. Against the mixed strategy, Aggressive and Cautious both earn -0.308, while Yield earns -1.308 and Stall earns -4.308, so neither is a profitable deviation.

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

![Figure 1: Expected payoff against belief, and best-response correspondences with the three equilibria](results/fig_best_response_nash.png)

*Figure 1.* Left: expected payoffs cross at p* = 4/13. Right: the best-response correspondences of the two cars intersect at three points, the two pure equilibria (corners) and the mixed equilibrium (4/13, 4/13).
