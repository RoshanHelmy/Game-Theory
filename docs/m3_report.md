# Member 3: Agents, Environment, and Simulation

## System design

The M3 implementation models four FIFO approach queues (north, south, east,
west). A seeded NumPy generator creates independent arrivals for each approach
at each simulation step. The intersection selects the oldest waiting car from
each of the north/south and east/west movement groups, so at most two cars act
at once. Waiting time is measured in simulation steps.

## Agents and integration

`CarAgent` stores arrival time, approach/lane, priority, driver type, waiting
time, Bayesian belief state, and optional fictitious-play learner. M1's
`TrafficGame` and `get_action` remain the payoff and decision source for the
random and Nash policies. `safe_get_action` validates the returned label and
uses a valid game action as fallback. The learning policy delegates to M2's
`FictitiousPlayLearner`; paired cars observe each other's resolved actions.
`BeliefModel` is available per car and safely ignores unknown observations or
updates with zero likelihood mass.

The traffic-light policy uses a deterministic two-step alternating
north/south versus east/west phase and only serves the green movement group.
It selects at most one FIFO head per simulation step, so its capacity is lower
than the other three policies, which can serve one car from each movement group
(up to two cars per step). The observed 98 departures from 141 arrivals in the
100-step, seed-42 run are therefore an intentional capacity/phase effect, not a
lost-queue bug: 43 cars remain queued when the horizon ends. Each queue is
retained between phases. In the other policies, signal phase is recorded but
does not override the agent policy. M2's `backward_induction` remains available
for future sequential/priority experiments; the current four-policy benchmark
uses simultaneous pair decisions.

## Simulation and conflict accounting

At each step the phase advances, arrivals join their approach queues, and
waiting cars accrue one step. Selected cars choose actions simultaneously.
An Aggressive/Aggressive pair is recorded as one conflict event; the higher
priority car (then earlier arrival, then lower ID) proceeds and the other
resolves as Yield. Departures earn the corresponding M1 payoff-matrix value.
A lone departure is evaluated against a Cautious background action.

## Results handoff

Run `python run_simulation.py --scenario all --seed 42 --output
results/m3_raw.json`. Each item in `episodes` contains strategy, seed, steps,
arrivals, departures, throughput (departed vehicles), pair_opportunities,
mean_waiting_time
(queue steps per arrived vehicle, including cars still queued), conflicts,
conflict_rate (conflicting pair events divided by `max(1, pair_opportunities)`,
where a pair opportunity is a step where two cars were selected), and total_payoff
(sum of individual M1 payoff units). `--trace` adds per-step phases, IDs,
actions, conflict flags, and payoffs. The same seed is used for every scenario;
arrivals, driver types, and priorities use a separate seeded stream to keep
demand identical across policies. Policy actions use another seeded stream.

Member 4 should confirm the conflict-rate denominator before final plots. The
current denominator is an explicit M3 convention, not a pre-existing M4
contract. Raw output uses JSON with `schema_version` and an `episodes` list.
