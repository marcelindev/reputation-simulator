"""Generates norms.json (Leading Eight, Kandori T=1..3, GANDHI) from the published tables."""
import json, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))

def two_state(name, rule, vs_bad_C, vs_bad_D, aliases=()):
    """Leading Eight: vs. a good recipient C->good, D->bad. vs_bad_* in {good,bad,keep,flip}."""
    def target(op, q):
        return {"good": "good", "bad": "bad", "keep": q,
                "flip": "bad" if q == "good" else "good"}[op]
    delta = {q: {"C": {"good": "good", "bad": target(vs_bad_C, q)},
                 "D": {"good": "bad",  "bad": target(vs_bad_D, q)}}
             for q in ("good", "bad")}
    return {"name": name, "aliases": list(aliases), "states": ["good", "bad"],
            "good": ["good"], "initial": "good", "rule": rule,
            "recipient": "label", "delta": delta}

def kandori(T, initial):
    states = [str(-k) for k in range(T + 1)]          # "0", "-1", ..., "-T"
    delta = {}
    for s in states:
        up, reset = str(min(0, int(s) + 1)), str(-T)
        delta[s] = {"C": {"good": up, "bad": reset},  # compliant: C->good, D->bad
                    "D": {"good": reset, "bad": up}}
    return {"name": f"Kandori(T={T})", "states": states, "good": ["0"],
            "initial": initial, "rule": "DISC", "recipient": "label", "delta": delta}

def gandhi(name, initial):
    # state = (last action vs. good, last action vs. bad)
    names = {("C","D"): "ok", ("C","C"): "blindly_trust",
             ("D","D"): "always_defect", ("D","C"): "both"}
    delta = {n: {a: {"good": names[(a, y)], "bad": names[(x, a)]} for a in "CD"}
             for (x, y), n in names.items()}
    return {"name": name, "states": list(names.values()), "good": ["ok"],
            "initial": initial, "rule": "DISC", "recipient": "label", "delta": delta}

def constant(name, rule):
    """One-state norm in which everybody is always bad. With DISC everybody meets a bad
    recipient and defects (ALLD); with OR the donor is bad himself and cooperates (ALLC)."""
    return {"name": name, "states": ["bad"], "good": [], "initial": "bad", "rule": rule,
            "recipient": "label",
            "delta": {"bad": {"C": {"good": "bad", "bad": "bad"}, "D": {"good": "bad", "bad": "bad"}}}}

norms = [
    two_state("L1", "OR",   "good", "keep", ["Standing"]),
    two_state("L2", "OR",   "flip", "keep", ["Consistent standing"]),
    two_state("L3", "DISC", "good", "good", ["Simple standing"]),
    two_state("L4", "DISC", "keep", "good"),
    two_state("L5", "DISC", "flip", "good"),
    two_state("L6", "DISC", "bad",  "good", ["Stern judging"]),
    two_state("L7", "DISC", "keep", "keep", ["Strict standing", "Staying"]),
    two_state("L8", "DISC", "bad",  "keep", ["Judging"]),
    kandori(1, "-1"), kandori(2, "-2"), kandori(3, "-3"),
    gandhi("GandhiB", "blindly_trust"),
    gandhi("GandhiG", "ok"),
    constant("ALLD", "DISC"),
    constant("ALLC", "OR"),
]
with open("norms.json", "w") as f:
    json.dump({"format": "norm-automaton/1", "norms": norms}, f, indent=1)
