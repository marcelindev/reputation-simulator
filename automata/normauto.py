"""Norm automata (Q, delta, G, q0) with behaviour rule: load, minimise, encode.

Internal form: states 0..n-1, q0 = 0 after canonicalisation,
  good: tuple[bool], delta[q][a][r] -> state, with a in (0=C, 1=D) and r a recipient STATE.
"""
import json, sys
from dataclasses import dataclass

ACTIONS = "CD"
DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"

@dataclass(frozen=True)
class Norm:
    good: tuple      # tuple[bool], length n
    delta: tuple     # delta[q][a][r]
    q0: int = 0
    rule: str = "DISC"

    @property
    def n(self): return len(self.good)

    def step(self, q, a, r):
        return self.delta[q][ACTIONS.index(a)][r]

    def action(self, q_self, q_other):
        """Behaviour rule of a discriminating player."""
        if self.good[q_other] or (self.rule == "OR" and not self.good[q_self]):
            return "C"
        return "D"

    def is_label_only(self):
        g = self.good
        return all(len({row[r] for r in range(self.n) if g[r] == lab}) <= 1
                   for q in self.delta for row in q for lab in (True, False))

def from_json(d):
    idx = {s: i for i, s in enumerate(d["states"])}
    n = len(idx)
    if n != len(d["states"]): raise ValueError("duplicate state name")
    good = tuple(s in d["good"] for s in d["states"])
    if set(d["good"]) - set(idx): raise ValueError("unknown good state")
    if set(d["delta"]) != set(idx): raise ValueError("delta must list every state")
    if d["rule"] not in ("DISC", "OR"): raise ValueError("rule must be DISC or OR")
    delta = []
    for s in d["states"]:
        per_action = []
        for a in ACTIONS:
            t = d["delta"][s][a]
            if d["recipient"] == "label":
                if set(t) != {"good", "bad"}: raise ValueError(f"{s}/{a}: need good and bad")
                per_action.append(tuple(idx[t["good" if good[r] else "bad"]] for r in range(n)))
            else:
                if set(t) != set(idx): raise ValueError(f"{s}/{a}: need every recipient state")
                per_action.append(tuple(idx[t[r]] for r in d["states"]))
        delta.append(tuple(per_action))
    return Norm(good, tuple(delta), idx[d["initial"]], d["rule"])

def load(path):
    with open(path) as f:
        data = json.load(f)
    if data.get("format") != "norm-automaton/1": raise ValueError("unknown format")
    return {d["name"]: from_json(d) for d in data["norms"]}

def reachable(m):
    """States some player can actually be in (closure of {q0}; recipients are reachable too)."""
    seen = {m.q0}
    while True:
        new = {m.delta[q][a][r] for q in seen for a in (0, 1) for r in seen} - seen
        if not new: return seen
        seen |= new

def minimise(m):
    """Coarsest congruence that respects the labels, on the reachable part.
    Two states are merged only if they are indistinguishable as actor AND as recipient."""
    R = sorted(reachable(m))
    block = {q: int(m.good[q]) for q in R}
    while True:
        sig = {q: (block[q],
                   tuple(block[m.delta[q][a][r]] for a in (0, 1) for r in R),
                   tuple(block[m.delta[s][a][q]] for a in (0, 1) for s in R))
               for q in R}
        ids = {}
        new = {q: ids.setdefault(sig[q], len(ids)) for q in R}
        if len(ids) == len(set(block.values())): break
        block = new
    ids = {}
    block = {q: ids.setdefault(block[q], len(ids)) for q in R}
    rep = [next(q for q in R if block[q] == b) for b in range(len(ids))]
    good = tuple(m.good[q] for q in rep)
    delta = tuple(tuple(tuple(block[m.delta[q][a][r]] for r in rep) for a in (0, 1)) for q in rep)
    rule = "DISC" if all(good) else m.rule    # nobody is ever bad: OR == DISC
    return Norm(good, delta, block[m.q0], rule)

def _bfs_order(m, label_only):
    """Canonical numbering of a minimal automaton: order of first discovery from q0."""
    order = [m.q0]
    def visit(t):
        if t not in order: order.append(t)
    k = 0
    while k < len(order):
        if label_only:
            q = order[k]
            for a in (0, 1):
                for lab in (True, False):
                    rs = [r for r in range(m.n) if m.good[r] == lab]
                    if rs: visit(m.delta[q][a][rs[0]])
        else:
            pairs = [(i, k) for i in range(k + 1)] + [(k, j) for j in range(k)]
            for i, j in pairs:
                for a in (0, 1):
                    visit(m.delta[order[i]][a][order[j]])
        k += 1
    assert len(order) == m.n, "automaton is not minimal"
    return order

def encode(m):
    """Canonical code. Equal codes <=> behaviourally equivalent norms.
      L<n>.<good bits>.<4n digits>/<rule>    digit order: q, a in (C,D), label in (good,bad)
      S<n>.<good bits>.<2n^2 digits>/<rule>  digit order: q, a in (C,D), recipient state 0..n-1
    """
    m = minimise(m)
    lab = m.is_label_only()
    order = _bfs_order(m, lab)
    new = {q: i for i, q in enumerate(order)}
    bits = "".join("1" if m.good[q] else "0" for q in order)
    out = []
    for q in order:
        for a in (0, 1):
            if lab:
                for l in (True, False):
                    rs = [r for r in range(m.n) if m.good[r] == l]
                    # label that never occurs (1-state norms only): write 0
                    out.append(new[m.delta[q][a][rs[0]]] if rs else 0)
            else:
                out += [new[m.delta[q][a][r]] for r in order]
    return f"{'L' if lab else 'S'}{m.n}.{bits}." + "".join(DIGITS[x] for x in out) + "/" + m.rule

def decode(code):
    body, rule = code.split("/")
    head, bits, digits = body.split(".")
    kind, n = head[0], int(head[1:])
    good = tuple(b == "1" for b in bits)
    v = [DIGITS.index(c) for c in digits]
    w = 2 if kind == "L" else n
    delta = tuple(tuple(tuple(
                v[q * 2 * w + a * w + ((0 if good[r] else 1) if kind == "L" else r)]
                for r in range(n)) for a in (0, 1)) for q in range(n))
    return Norm(good, delta, 0, rule)

if __name__ == "__main__":
    for name, m in load(sys.argv[1] if len(sys.argv) > 1 else "norms.json").items():
        k = minimise(m)
        print(f"{name:14s} states={m.n} minimal={k.n}  {encode(m)}")
