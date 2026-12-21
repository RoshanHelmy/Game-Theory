"""
decision.py  (Member 1)
Decision-making mechanism used by the car agents in the simulation.

Agreed interface for the team:
    get_action(game, beliefs=None, mode="best_response", rng=None) -> str

    game    : normal_form.TrafficGame (own payoffs are game.A, rows = own action)
    beliefs : opponent action probabilities, either a dict {action: prob}
              or an array in the order of game.actions (from Member 2's belief module)
    mode    : "best_response" - maximize expected payoff against beliefs
              "nash"          - sample from the symmetric equilibrium mixed strategy
              "maximin"       - safest action (maximize the worst-case payoff)
              "random"        - uniform baseline for comparison
"""
import numpy as np
from normal_form import TrafficGame


def _as_vector(game, beliefs):
    n = len(game.actions)
    if beliefs is None:
        return np.ones(n) / n
    if isinstance(beliefs, dict):
        v = np.array([beliefs.get(a, 0.0) for a in game.actions], dtype=float)
    else:
        v = np.asarray(beliefs, dtype=float)
    return v / v.sum()


def expected_payoffs(game, beliefs):
    """Expected payoff of each own action against the believed opponent mix."""
    return game.A @ _as_vector(game, beliefs)


def equilibrium_strategy(game):
    """Symmetric equilibrium mixed strategy as {action: prob}.
    Steps: IESDS -> reduced game -> mixed Nash (indifference principle for 2x2,
    support enumeration otherwise). Eliminated actions get probability 0."""
    reduced, _ = game.iesds()
    names = reduced.actions
    if reduced.A.shape == (2, 2):
        mix = reduced.mixed_nash_2x2()["row_probs"]
        strat = {a: float(mix[a]) for a in names}
    elif reduced.A.shape == (1, 1):
        strat = {names[0]: 1.0}
    else:
        import nashpy as nash
        sols = list(nash.Game(reduced.A, reduced.B).support_enumeration())
        sym = [s for s in sols if np.allclose(s[0], s[1])]
        s = (sym or sols)[0][0]
        strat = {a: float(p) for a, p in zip(names, s)}
    return {a: strat.get(a, 0.0) for a in game.actions}


def get_action(game, beliefs=None, mode="best_response", rng=None):
    rng = rng or np.random.default_rng()
    acts = game.actions
    if mode == "best_response":
        pay = expected_payoffs(game, beliefs)
        best = np.flatnonzero(np.isclose(pay, pay.max()))
        return acts[int(rng.choice(best))]
    if mode == "nash":
        strat = equilibrium_strategy(game)
        return acts[int(rng.choice(len(acts), p=[strat[a] for a in acts]))]
    if mode == "maximin":
        return acts[int(np.argmax(game.A.min(axis=1)))]
    if mode == "random":
        return acts[int(rng.integers(len(acts)))]
    raise ValueError(f"unknown mode: {mode}")
