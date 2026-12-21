"""learning.py (Member 2): fictitious play over repeated rounds."""
import json
import os
import matplotlib.pyplot as plt
import numpy as np
from normal_form import TrafficGame
from decision import get_action


class FictitiousPlayLearner:
    """Believes the opponent follows its past action frequencies and best responds."""

    def __init__(self, game=None, prior_counts=None, rng=None):
        self.game = game or TrafficGame()
        self.rng = rng or np.random.default_rng()
        n = len(self.game.actions)
        self.counts = np.ones(n) if prior_counts is None else np.array(prior_counts, float)

    def beliefs(self):
        return self.counts / self.counts.sum()

    def choose(self):
        return get_action(self.game, self.beliefs(), "best_response", self.rng)

    def update(self, opponent_action):
        self.counts[self.game.actions.index(opponent_action)] += 1


def play(rounds=200, seed=0, random_priors=True):
    """Two learners play repeatedly. Returns a list of (action 1, action 2)."""
    rng = np.random.default_rng(seed)
    cars = [FictitiousPlayLearner(prior_counts=rng.uniform(0.1, 2, 4) if random_priors else None,
                                  rng=rng) for _ in range(2)]
    history = []
    for _ in range(rounds):
        a, b = cars[0].choose(), cars[1].choose()
        cars[0].update(b)
        cars[1].update(a)
        history.append((a, b))
    return history


def summarise(random_priors, runs=200, rounds=200):
    """Outcome shares over the last 50 rounds of many independent runs."""
    game = TrafficGame()
    last = []
    for seed in range(runs):
        last += play(rounds, seed, random_priors)[-50:]
    idx = game.actions.index
    return {
        "conflict_rate": float(np.mean([p == ("Aggressive", "Aggressive") for p in last])),
        "pure_nash_rate": float(np.mean([sorted(p) == ["Aggressive", "Cautious"] for p in last])),
        "mean_total_payoff": float(np.mean([game.A[idx(a), idx(b)] + game.A[idx(b), idx(a)]
                                            for a, b in last])),
    }


if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)
    results = {"identical_priors": summarise(False), "random_priors": summarise(True)}
    print(json.dumps(results, indent=2))
    with open("results/member2_results.json", "w") as f:
        json.dump(results, f, indent=2)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    for ax, random_priors, title in zip(axes, [False, True], ["Identical priors", "Random priors"]):
        history = play(200, seed=1, random_priors=random_priors)
        for car in (0, 1):
            share = np.cumsum([h[car] == "Aggressive" for h in history]) / np.arange(1, 201)
            ax.plot(share, label=f"Car {car + 1}")
        ax.axhline(4 / 13, ls="--", color="gray", label="mixed NE 4/13")
        ax.set(title=title, xlabel="Round", ylabel="Share of Aggressive play")
        ax.legend()
    plt.tight_layout()
    plt.savefig("results/fig_fictitious_play.png", dpi=150)
