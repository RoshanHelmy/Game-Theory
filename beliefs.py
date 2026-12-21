"""beliefs.py (Member 2): Bayesian beliefs about the opponent's driver type."""
from normal_form import ACTIONS

# P(action | driver type): assumed values
LIKELIHOOD = {
    "aggressive": {"Aggressive": 0.70, "Cautious": 0.20, "Yield": 0.08, "Stall": 0.02},
    "cautious":   {"Aggressive": 0.10, "Cautious": 0.60, "Yield": 0.25, "Stall": 0.05},
}


class BeliefModel:
    def __init__(self, prior_aggressive=0.5):
        self.belief = {"aggressive": prior_aggressive, "cautious": 1 - prior_aggressive}

    def update(self, observed_action):
        """Bayes' rule: posterior is proportional to likelihood times prior."""
        post = {t: LIKELIHOOD[t][observed_action] * p for t, p in self.belief.items()}
        total = sum(post.values())
        self.belief = {t: v / total for t, v in post.items()}

    def predict(self):
        """{action: probability}, ready to pass to decision.get_action as beliefs."""
        return {a: sum(self.belief[t] * LIKELIHOOD[t][a] for t in self.belief) for a in ACTIONS}


if __name__ == "__main__":
    from normal_form import TrafficGame
    from decision import get_action
    game, model = TrafficGame(), BeliefModel()
    for seen in [None, "Aggressive", "Aggressive", "Cautious", "Cautious", "Cautious", "Cautious", "Cautious"]:
        if seen:
            model.update(seen)
        print(f"saw {str(seen):<11} P(aggressive type)={model.belief['aggressive']:.3f}  "
              f"best response: {get_action(game, model.predict())}")
