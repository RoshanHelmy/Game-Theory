import unittest

from agents import CarAgent, IntersectionAgent, safe_get_action
from beliefs import BeliefModel
from decision import get_action
from env import STRATEGIES, run_episode
from normal_form import TrafficGame


class M3SmokeTests(unittest.TestCase):
    def test_seeded_policies_are_deterministic_and_complete(self):
        arrivals = []
        for strategy in STRATEGIES:
            first = run_episode(strategy, seed=19, steps=25)
            second = run_episode(strategy, seed=19, steps=25)
            self.assertEqual(first, second)
            self.assertEqual(first["arrivals"] >= first["departures"], True)
            self.assertEqual(first["throughput"], first["departures"])
            arrivals.append(first["arrivals"])
        self.assertEqual(len(set(arrivals)), 1)

    def test_adapter_falls_back_to_game_action(self):
        game = TrafficGame()
        self.assertIn(safe_get_action(game, mode="random"), game.actions)
        self.assertIn(get_action(game, mode="nash"), game.actions)

    def test_belief_ignores_unknown_action(self):
        belief = BeliefModel()
        before = belief.predict()
        self.assertFalse(belief.update("unknown"))
        self.assertEqual(before, belief.predict())

    def test_conflict_counts_one_event_and_yields_loser(self):
        crossing = IntersectionAgent()
        a = CarAgent(1, 0, "north", priority=0)
        b = CarAgent(2, 1, "east", priority=1)
        resolved, conflict = crossing.resolve_conflict([a, b], ["Aggressive", "Aggressive"])
        self.assertTrue(conflict)
        by_id = {car.car_id: action for car, action in resolved}
        self.assertEqual(by_id[2], "Aggressive")
        self.assertEqual(by_id[1], "Yield")


if __name__ == "__main__":
    unittest.main()
