"""Seeded traffic environment and episode loop for Member 3."""
import numpy as np

from agents import CarAgent, IntersectionAgent
from normal_form import TrafficGame

STRATEGIES = ("random", "traffic_light", "nash", "learning")


class TrafficEnvironment:
    def __init__(self, strategy, seed=0, steps=100, arrival_rate=0.35, phase_length=2):
        if strategy not in STRATEGIES:
            raise ValueError(f"strategy must be one of {STRATEGIES}")
        self.strategy, self.seed, self.steps = strategy, int(seed), int(steps)
        self.arrival_rate = float(arrival_rate)
        self.rng = np.random.default_rng(seed)
        # Keep traffic demand identical across policies even when their action
        # policies consume different numbers of random draws.
        self.arrival_rng = np.random.default_rng(seed)
        self.game = TrafficGame()
        self.intersection = IntersectionAgent(phase_length=phase_length)
        self.learners = {}
        if strategy == "learning":
            from learning import FictitiousPlayLearner
            self.learners = {a: FictitiousPlayLearner(game=self.game, rng=self.rng)
                             for a in self.intersection.approaches}
        self.next_id = 0
        self.total_arrivals = self.departures = self.conflicts = 0
        self.pair_opportunities = 0
        self.total_wait = self.total_payoff = 0.0
        self.trace = []

    def _arrive(self, step):
        # Draws for every approach are made in a fixed order, so a seed is reproducible.
        for approach in self.intersection.approaches:
            if self.arrival_rng.random() < self.arrival_rate:
                car = CarAgent(self.next_id, step, approach,
                               driver_type="aggressive" if self.arrival_rng.random() < .25 else "cautious",
                               priority=int(self.arrival_rng.integers(0, 2)))
                if self.strategy == "learning":
                    car.learner = self.learners[approach]
                self.intersection.enqueue(car)
                self.next_id += 1
                self.total_arrivals += 1

    def run(self):
        for step in range(self.steps):
            self.intersection.advance(step)
            self._arrive(step)
            for queue in self.intersection.queues.values():
                for car in queue:
                    if car.arrival_time < step:
                        car.wait_time += 1
            active = self.intersection.select(self.strategy)
            if not active:
                continue
            if len(active) == 2:
                self.pair_opportunities += 1
            # A signal phase grants right-of-way to one movement group. For other
            # strategies the phase remains metadata and does not force the policy.
            actions = [car.choose_action(self.strategy, self.game, self.rng,
                                         self.intersection.signal_allows(car)) for car in active]
            resolved, conflict = self.intersection.resolve_conflict(active, actions)
            if conflict:
                self.conflicts += 1
                self.intersection.conflicts += 1
            # Pairwise M1 payoff; a lone car faces a safe Yield/cautious background.
            if len(resolved) == 1:
                payoffs = [float(self.game.A[self.game.actions.index(resolved[0][1]),
                                               self.game.actions.index("Cautious")])]
            else:
                (car_a, act_a), (car_b, act_b) = resolved[:2]
                ia, ib = self.game.actions.index(act_a), self.game.actions.index(act_b)
                payoffs = [float(self.game.A[ia, ib]), float(self.game.B[ia, ib])]
                car_a.observe(act_b)
                car_b.observe(act_a)
            for (car, _), payoff in zip(resolved, payoffs):
                self.total_payoff += payoff
                self.total_wait += car.wait_time
                self.departures += 1
                self.intersection.queues[car.approach].pop(0)
            self.trace.append({"step": step, "phase": self.intersection.signal_state,
                               "cars": [c.car_id for c, _ in resolved],
                               "actions": [a for _, a in resolved], "conflict": conflict,
                               "payoffs": payoffs})
        waiting_cars = [c for q in self.intersection.queues.values() for c in q]
        waiting_total = self.total_wait + sum(c.wait_time for c in waiting_cars)
        served_or_waited = self.departures + len(waiting_cars)
        return {
            "strategy": self.strategy, "seed": self.seed, "steps": self.steps,
            "arrivals": self.total_arrivals, "departures": self.departures,
            "throughput": self.departures, "mean_waiting_time": waiting_total / max(1, served_or_waited),
            "conflicts": self.conflicts,
            "pair_opportunities": self.pair_opportunities,
            "conflict_rate": self.conflicts / max(1, self.pair_opportunities),
            "total_payoff": self.total_payoff,
            "units": {"waiting_time": "simulation steps per arrived vehicle",
                      "throughput": "departed vehicles", "payoff": "M1 payoff units",
                      "conflict_rate": "conflicting pair events / served pair opportunities"},
        }


def run_episode(strategy, seed=0, steps=100, arrival_rate=.35, trace=False):
    env = TrafficEnvironment(strategy, seed, steps, arrival_rate)
    summary = env.run()
    return (summary, env.trace) if trace else summary
