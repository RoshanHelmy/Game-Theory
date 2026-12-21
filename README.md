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

# Member 3: Agents, environment and simulation

- `agents.py` : `CarAgent`, `IntersectionAgent`, and adapters for M1 decisions and M2 beliefs/learning
- `env.py` : seeded arrivals, FIFO queues, signal phases, conflict resolution, departures, waiting time and payoff accounting
- `run_simulation.py` : runs `random`, `traffic_light`, `nash`, or `learning`; saves episode summaries to `results/`
- `results/m3_raw.json` : reproducible raw results and M4 handoff metrics
- `tests/test_m3_smoke.py` : determinism, adapter, belief guard and conflict checks
- `docs/m3_report.md` : M3 system design, simulation and results handoff

Run: `python -m unittest discover -s tests -v`; `python run_simulation.py --scenario all --seed 42 --output results/m3_raw.json`

