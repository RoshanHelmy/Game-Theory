"""run_member1.py - runs the Member 1 analysis and saves results + figures to ./results"""
import os, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from normal_form import TrafficGame
from decision import equilibrium_strategy, get_action, expected_payoffs

os.makedirs("results", exist_ok=True)
g = TrafficGame()

print("=== 1. Payoff matrix (row payoff, column payoff) ===")
print(g.table().to_string())

print("\n=== 2. Best response to each opponent pure action ===")
for r in g.best_response_table():
    print(f"  opponent {r['opponent plays']:<10} -> best response {r['best response']:<10} (payoff {r['payoff']:g})")

print("\n=== 3. Strict dominance and IESDS ===")
print("  Round-0 dominated (pure):", g.strictly_dominated(0))
reduced, log = g.iesds()
for step in log:
    print(f"  Round {step['round']}: eliminate {step['eliminated']} (dominated by {step['dominated_by']})")
print("  Surviving actions:", reduced.actions)
print(reduced.table().to_string())

print("\n=== 4. Pure Nash equilibrium ===")
for e in g.pure_nash():
    print(f"  ({e[0]}, {e[1]}) payoffs ({e[2]:g}, {e[3]:g})")

print("\n=== 5. Mixed Nash equilibrium ===")
m = reduced.mixed_nash_2x2()
pA = m["row_probs"]["Aggressive"]
print(f"  P(Aggressive) = {pA:.4f} = 4/13, P(Cautious) = {1-pA:.4f} = 9/13")
print(f"  Expected payoff per car = {m['row_value']:.4f}")
print("  Collision probability P(A,A) =", round(pA**2, 4))
print("  Nashpy support enumeration on full 4x4 game:")
for s1, s2 in g.all_nash():
    print("   ", dict(zip(g.actions, s1)), "|", dict(zip(g.actions, s2)))

# Expected payoff comparison of all four actions against the equilibrium mix
eq = equilibrium_strategy(g)
print("\n  Equilibrium strategy:", {k: round(v, 4) for k, v in eq.items()})
print("  Expected payoff of each action VS Equilibrium Mix:",
      {a: round(float(p), 3) for a, p in zip(g.actions, expected_payoffs(g, eq))})

# Efficiency comparison of outcomes (sum of both payoffs)
print("\n=== 6. Social welfare (sum of payoffs) ===")
pa = np.array([pA, 1 - pA])
sub = reduced.A
mixed_welfare = 2 * float(pa @ sub @ pa)
print(f"  Pure NE (A,C) or (C,A): {4 + -1}")
print(f"  Mixed NE: {mixed_welfare:.3f}")
print(f"  Both Aggressive: {-20}  Both Cautious: 0")

print("\n=== 7. Decision module test (1000 draws each) ===")
rng = np.random.default_rng(42)
tests = {
    "best_response, belief 'opp aggressive 90%'": ("best_response", {"Aggressive": .9, "Cautious": .1}),
    "best_response, belief 'opp cautious 90%'": ("best_response", {"Aggressive": .1, "Cautious": .9}),
    "best_response, belief 'opp yields'": ("best_response", {"Yield": 1.0}),
    "nash": ("nash", None), "maximin": ("maximin", None),
}
results = {}
for name, (mode, b) in tests.items():
    draws = [get_action(g, b, mode, rng) for _ in range(1000)]
    freq = {a: draws.count(a) / 1000 for a in g.actions if draws.count(a)}
    results[name] = freq
    print(f"  {name}: {freq}")

# threshold belief at which Aggressive becomes the best response
# A vs C payoffs: Aggressive = -10p + 4(1-p); Cautious = -p ; equal at p = 4/13
print("\n  Threshold: Aggressive is a best response if P(opp Aggressive) < 4/13 =", round(4/13, 4))

# ---------- Figures ----------
# Fig 1: best-response correspondences in the reduced 2x2 game
p = np.linspace(0, 1, 400)        # P(opponent Aggressive)
u_agg = -10 * p + 4 * (1 - p)
u_cau = -1 * p + 0 * (1 - p)
fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
ax[0].plot(p, u_agg, label="Aggressive", color="#c0392b")
ax[0].plot(p, u_cau, label="Cautious", color="#2471a3")
ax[0].axvline(4 / 13, ls="--", color="gray")
ax[0].annotate("p* = 4/13", (4 / 13, -4 / 13), xytext=(0.4, 2), arrowprops=dict(arrowstyle="->"))
ax[0].set(xlabel="Belief: P(opponent Aggressive)", ylabel="Expected payoff",
          title="Expected Payoff VS Belief (indifference at p* = 4/13)")
ax[0].legend()
# BR graph: car 1's best response p1 as function of p2, and vice versa
br = np.where(p < 4 / 13, 1.0, np.where(p > 4 / 13, 0.0, np.nan))
ax[1].plot(p, br, color="#c0392b", lw=2, label="Car 1 best response")
ax[1].plot(br, p, color="#2471a3", lw=2, label="Car 2 best response")
ax[1].plot([4 / 13, 4 / 13], [0, 1], color="#c0392b", lw=2)
ax[1].plot([0, 1], [4 / 13, 4 / 13], color="#2471a3", lw=2)
for (x, y) in [(0, 1), (1, 0), (4 / 13, 4 / 13)]:
    ax[1].plot(x, y, "ko", ms=8)
ax[1].set(xlabel="P(Car 2 Aggressive)", ylabel="P(Car 1 Aggressive)", xlim=(-.03, 1.03), ylim=(-.03, 1.03),
          title="Best-response correspondences: 3 Nash equilibrium")
ax[1].legend(loc="upper right", fontsize=8)
plt.tight_layout(); plt.savefig("results/fig_best_response_nash.png", dpi=160); plt.close()

# Fig 2: payoff heatmap of full game
fig, ax = plt.subplots(figsize=(5.5, 4.5))
im = ax.imshow(g.A, cmap="RdYlGn", vmin=-10, vmax=6)
ax.set_xticks(range(4)); ax.set_xticklabels(g.actions, rotation=30)
ax.set_yticks(range(4)); ax.set_yticklabels(g.actions)
for i in range(4):
    for j in range(4):
        ax.text(j, i, f"{g.A[i, j]:g}", ha="center", va="center")
ax.set(xlabel="Opponent action", ylabel="Own action", title="Row-player payoff matrix")
plt.colorbar(im); plt.tight_layout(); plt.savefig("results/fig_payoff_heatmap.png", dpi=160); plt.close()

json.dump({"equilibrium_strategy": eq, "mixed_nash_value": m["row_value"],
           "decision_tests": results}, open("results/member1_results.json", "w"), indent=2)
print("\nSaved results/ (2 figures + json)")
