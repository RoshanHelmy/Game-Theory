"""M3 agent classes and adapters for the existing M1/M2 modules."""
from dataclasses import dataclass, field
from typing import Optional

import numpy as np

from beliefs import BeliefModel
from decision import get_action
from learning import FictitiousPlayLearner
from normal_form import ACTIONS, TrafficGame


def safe_get_action(game, beliefs=None, mode="best_response", rng=None):
    """Call M1 and repair an invalid/missing action label to a valid fallback."""
    try:
        action = get_action(game, beliefs=beliefs, mode=mode, rng=rng)
    except (KeyError, IndexError, ValueError, ZeroDivisionError):
        action = None
    if action not in game.actions:
        action = game.actions[0] if game.actions else "Cautious"
    return action


@dataclass
class CarAgent:
    car_id: int
    arrival_time: int
    approach: str
    driver_type: str = "cautious"
    priority: int = 0
    wait_time: int = 0
    action: Optional[str] = None
    belief_model: BeliefModel = field(default_factory=BeliefModel)
    learner: Optional[FictitiousPlayLearner] = None

    @property
    def lane(self):
        """Alias used by report terminology; approaches are the simulated lanes."""
        return self.approach

    def observe(self, action):
        if action in ACTIONS:
            self.belief_model.update(action)
            if self.learner is not None:
                self.learner.update(action)

    def choose_action(self, strategy, game, rng, signal_allows=True):
        if strategy == "traffic_light":
            self.action = "Cautious" if signal_allows else "Yield"
        elif strategy == "learning":
            if self.learner is None:
                self.learner = FictitiousPlayLearner(game=game, rng=rng)
            self.action = self.learner.choose()
        elif strategy == "nash":
            self.action = safe_get_action(game, mode="nash", rng=rng)
        elif strategy == "random":
            self.action = safe_get_action(game, mode="random", rng=rng)
        else:
            raise ValueError(f"unknown strategy: {strategy}")
        return self.action


class IntersectionAgent:
    """Owns per-approach FIFO queues and a deterministic two-phase signal."""

    def __init__(self, approaches=("north", "south", "east", "west"), phase_length=2):
        self.approaches = tuple(approaches)
        self.queues = {a: [] for a in self.approaches}
        self.phase_length = max(1, int(phase_length))
        self.phase = 0
        self.signal_state = "north_south"
        self.conflicts = 0

    def enqueue(self, car):
        self.queues[car.approach].append(car)

    def advance(self, step):
        self.phase = (step // self.phase_length) % 2
        self.signal_state = "north_south" if self.phase == 0 else "east_west"

    def signal_allows(self, car):
        ns = car.approach in ("north", "south")
        return ns == (self.phase == 0)

    def select(self, strategy=None):
        """Select FIFO heads; traffic-light service is limited to the green group."""
        ns = [a for a in self.approaches[:2] if self.queues[a]]
        ew = [a for a in self.approaches[2:] if self.queues[a]]
        chosen = []
        if strategy == "traffic_light":
            groups = (ns,) if self.phase == 0 else (ew,)
        else:
            groups = (ns, ew)
        for group in groups:
            if group:
                approach = min(group, key=lambda a: (self.queues[a][0].arrival_time,
                                                       -self.queues[a][0].priority,
                                                       self.queues[a][0].car_id))
                chosen.append(self.queues[approach][0])
        return chosen

    def resolve_conflict(self, cars, actions):
        """Crossing opposing actions conflict; retain one deterministic winner."""
        if len(cars) < 2 or len(actions) < 2:
            return list(zip(cars, actions)), False
        conflict = actions[0] == actions[1] == "Aggressive"
        if not conflict:
            return list(zip(cars, actions)), False
        winner = max(range(2), key=lambda i: (cars[i].priority, -cars[i].arrival_time, -cars[i].car_id))
        return [(cars[winner], "Aggressive"), (cars[1 - winner], "Yield")], True
