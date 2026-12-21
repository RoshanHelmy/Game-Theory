# Member 1: Normal-form analysis and decision module
- normal_form.py : payoff matrix, dominance, IESDS, best response, pure + mixed Nash
- decision.py    : get_action(game, beliefs, mode)  (interface used by Member 3)
- run_member1.py : runs everything, writes results/ (figures + json)
- Member1_report_sections.md : report text for sections 1-6
Run: pip install numpy pandas matplotlib nashpy ; python run_member1.py

# Member 2: Extensive form, beliefs and learning
- extensive_form.py : game tree, backward induction, subgame-perfect equilibrium
- beliefs.py        : BeliefModel.update(action), .predict() -> pass to get_action
- learning.py       : FictitiousPlayLearner.choose(), .update(opponent_action)
- Member2_report_sections.md : report text for sections 7-9
Run: python extensive_form.py ; python beliefs.py ; python learning.py
