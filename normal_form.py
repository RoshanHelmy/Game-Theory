"""
normal_form.py  (Member 1)
Normal-form model of the Smart Traffic Control intersection game.

Two cars approach an intersection at the same time and each picks one action:
    A = Aggressive  (accelerate through, claim right of way)
    C = Cautious Go (slow down, check, then go)
    Y = Yield       (stop and let the other car pass first)
    S = Stall       (stop and wait a full signal cycle, pure waste)

Payoff = -(delay cost) - (collision-risk cost). Higher is better.
The game is symmetric, so we store only the row player's payoff matrix R;
the column player's matrix is R transposed.
"""
import numpy as np
import nashpy as nash

ACTIONS = ["Aggressive", "Cautious", "Yield", "Stall"]

# Row player's payoff. Rows = own action, columns = opponent action.
#                 A    C    Y    S
R = np.array([
    [-10,  4,  5,  6],   # Aggressive
    [ -1,  0,  3,  1],   # Cautious
    [ -2, -1, -4,  2],   # Yield
    [ -5, -4, -6, -8],   # Stall
], dtype=float)


class TrafficGame:
    """Two-player normal-form game with named actions."""

    def __init__(self, A=None, B=None, actions=None):
        self.A = np.array(R if A is None else A, dtype=float)       # row player payoffs
        self.B = self.A.T.copy() if B is None else np.array(B, dtype=float)  # column player payoffs
        self.actions = list(ACTIONS if actions is None else actions)

    # ---------- display ----------
    def table(self):
        import pandas as pd
        cells = [[f"({self.A[i, j]:g}, {self.B[i, j]:g})" for j in range(self.A.shape[1])]
                 for i in range(self.A.shape[0])]
        return pd.DataFrame(cells, index=self.actions, columns=self.actions)

    # ---------- dominance ----------
    def strictly_dominated(self, player=0):
        """Return {dominated_action: dominating_action} using pure strategies."""
        M = self.A if player == 0 else self.B.T      # M[own, opp]
        out = {}
        n = M.shape[0]
        for i in range(n):
            for k in range(n):
                if i != k and np.all(M[k] > M[i]):
                    out[self.actions[i]] = self.actions[k]
                    break
        return out

    def restrict(self, drop_rows=(), drop_cols=()):
        """Return a new game with the named row/column actions removed."""
        rn = getattr(self, "row_actions", self.actions)
        cn = getattr(self, "col_actions", self.actions)
        rows = [i for i, a in enumerate(rn) if a not in drop_rows]
        cols = [j for j, a in enumerate(cn) if a not in drop_cols]
        g = TrafficGame.__new__(TrafficGame)
        g.A = self.A[np.ix_(rows, cols)]
        g.B = self.B[np.ix_(rows, cols)]
        g.row_actions = [rn[i] for i in rows]
        g.col_actions = [cn[j] for j in cols]
        g.actions = g.row_actions          # symmetric game: same action set for both
        return g

    def iesds(self):
        """Iterated Elimination of Strictly Dominated Strategies (pure dominance).
        Returns (reduced_game, log); log has one entry per elimination round."""
        game, log = self, []
        while True:
            d_row = game.strictly_dominated(0)
            d_col = game.strictly_dominated(1)
            if not d_row and not d_col:
                return game, log
            log.append({"round": len(log) + 1,
                        "eliminated": sorted(set(d_row) | set(d_col)),
                        "dominated_by": {**d_row}})
            game = game.restrict(d_row, d_col)

    # ---------- best response ----------
    def best_response(self, player, opp_mixed):
        """Best response(s) of `player` (0=row, 1=col) to the opponent's mixed strategy."""
        opp = np.asarray(opp_mixed, dtype=float)
        payoffs = self.A @ opp if player == 0 else self.B.T @ opp
        best = np.flatnonzero(np.isclose(payoffs, payoffs.max()))
        names = self.actions if player == 0 else getattr(self, "col_actions", self.actions)
        return [names[i] for i in best], payoffs

    def best_response_table(self):
        """Best response to each opponent PURE action (row player)."""
        rows = []
        for j, opp in enumerate(getattr(self, "col_actions", self.actions)):
            e = np.zeros(self.A.shape[1]); e[j] = 1
            br, pay = self.best_response(0, e)
            rows.append({"opponent plays": opp, "best response": ", ".join(br),
                         "payoff": float(pay.max())})
        return rows

    # ---------- equilibria ----------
    def pure_nash(self):
        """All pure-strategy Nash equilibria (cell is a best response for both)."""
        rn = self.row_actions if hasattr(self, "row_actions") else self.actions
        cn = self.col_actions if hasattr(self, "col_actions") else self.actions
        eq = []
        for i in range(self.A.shape[0]):
            for j in range(self.A.shape[1]):
                if self.A[i, j] >= self.A[:, j].max() and self.B[i, j] >= self.B[i, :].max():
                    eq.append((rn[i], cn[j], float(self.A[i, j]), float(self.B[i, j])))
        return eq

    def all_nash(self):
        """All Nash equilibria (pure and mixed) by support enumeration (nashpy)."""
        g = nash.Game(self.A, self.B)
        return [(np.round(s1, 4), np.round(s2, 4)) for s1, s2 in g.support_enumeration()]

    def mixed_nash_2x2(self):
        """Closed-form fully mixed NE for a 2x2 game via the indifference principle.
        p = P(row plays action 0), q = P(col plays action 0)."""
        A, B = self.A, self.B
        # column mixes q so the ROW player is indifferent between rows
        q = (A[1, 1] - A[0, 1]) / (A[0, 0] - A[0, 1] - A[1, 0] + A[1, 1])
        # row mixes p so the COLUMN player is indifferent between columns
        p = (B[1, 1] - B[1, 0]) / (B[0, 0] - B[1, 0] - B[0, 1] + B[1, 1])
        names = self.actions
        value_row = float(A[0] @ np.array([q, 1 - q]))
        value_col = float(np.array([p, 1 - p]) @ B[:, 0])
        return {"row_probs": {names[0]: p, names[1]: 1 - p},
                "col_probs": {names[0]: q, names[1]: 1 - q},
                "row_value": value_row, "col_value": value_col}
