"""extensive_form.py (Member 2): Car 1 arrives first, Car 2 observes its action, then moves."""
import os
import matplotlib.pyplot as plt
from normal_form import TrafficGame


def backward_induction(game=None):
    """Return (Car 1's action, Car 2's reply to every Car 1 action, equilibrium payoffs)."""
    game = game or TrafficGame()
    acts, n = game.actions, len(game.actions)
    reply = [int(game.B[i].argmax()) for i in range(n)]         # solve Car 2's nodes first
    first = max(range(n), key=lambda i: game.A[i, reply[i]])    # then Car 1 anticipates them
    j = reply[first]
    return (acts[first], {acts[i]: acts[reply[i]] for i in range(n)},
            (float(game.A[first, j]), float(game.B[first, j])))


def draw_tree(game=None, filename="results/fig_game_tree.png"):
    """Thick red branches are the choices found by backward induction."""
    game = game or TrafficGame()
    first, replies, _ = backward_induction(game)
    acts, n = game.actions, len(game.actions)
    fig, ax = plt.subplots(figsize=(18, 6))

    def branch(p, q, label, best, t):
        ax.plot([p[0], q[0]], [p[1], q[1]], color="crimson" if best else "gray",
                lw=3 if best else 1)
        ax.text(p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]), label, ha="center",
                fontsize=8, bbox=dict(fc="white", ec="none", pad=1))

    root = ((n * n - 1) / 2, 2)
    ax.text(root[0], 2.08, "Car 1", ha="center", weight="bold")
    for i, a in enumerate(acts):
        node = (n * i + (n - 1) / 2, 1)
        branch(root, node, a, a == first, 0.5)
        ax.text(node[0] - 0.2, 1.02, "Car 2", ha="right", weight="bold")
        for j, b in enumerate(acts):
            x = n * i + j
            branch(node, (x, 0), b, replies[a] == b, 0.55 if j % 2 else 0.75)
            ax.text(x, -0.12, f"{game.A[i, j]:g}, {game.B[i, j]:g}", ha="center", fontsize=9)
    ax.set_ylim(-0.25, 2.25)
    ax.axis("off")
    fig.savefig(filename, dpi=150, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    os.makedirs("results", exist_ok=True)
    first, replies, value = backward_induction()
    print("Car 2 best replies:", replies)
    print(f"Subgame-perfect outcome: ({first}, {replies[first]}), payoffs {value}")
    draw_tree()
