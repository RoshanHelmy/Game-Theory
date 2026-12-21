# Member 2 Report Sections: Extensive Form, Beliefs and Learning

## 7. Extensive Form: Sequential Arrival

Car 1 now reaches the intersection first. Car 2 sees Car 1's action and then chooses its own, using the same actions and payoffs as the normal-form game. This is a game of perfect information, so it can be solved by backward induction.

![Figure 2: Game tree with backward induction choices in red](results/fig_game_tree.png)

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

![Figure 3: Share of Aggressive play over time](results/fig_fictitious_play.png)

*Figure 3.* One example run for each setting.

With identical starting beliefs the cars at first move in lockstep (both Aggressive or both Cautious) until an exact tie, broken at random, separates them. In these runs the learners then settled into one car going and the other holding back. With random starting beliefs most runs also reach this convention. Compared with the mixed equilibrium (total payoff about -0.62, collision probability about 9.5%), learned behaviour is more efficient and safer in these experiments, although one car keeps the better payoff.
