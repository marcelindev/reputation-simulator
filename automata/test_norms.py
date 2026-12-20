"""Checks norms.json against the published tables and the simulator's update rules."""
import random
from normauto import load, encode, decode

import os
N = load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "norms.json"))
G, B = True, False

# Santos et al. / companion page: new label for (recipient good?) x (C,good),(C,bad),(D,bad),(D,good)
SANTOS = {"L1": ("GGBB", "GGBG"), "L2": ("GGBB", "BGBG"), "L3": ("GGBB", "GGGG"),
          "L4": ("GGBB", "GBGG"), "L6": ("GGBB", "BBGG"), "L7": ("GGBB", "GBBG"),
          "L8": ("GGBB", "BBBG")}

def test_santos_tables():
    for name, rows in SANTOS.items():
        m = N[name]; idx = {True: m.good.index(True), False: m.good.index(False)}
        for r, row in zip((G, B), rows):
            for (a, me), want in zip((("C",G), ("C",B), ("D",B), ("D",G)), row):
                assert m.good[m.step(idx[me], a, idx[r])] == (want == "G"), (name, r, a, me)

def test_leading_eight_common_entries_and_rule():
    for i in range(1, 9):
        m = N[f"L{i}"]; g, b = m.good.index(True), m.good.index(False)
        lab = lambda me, a, r: m.good[m.step(me, a, r)]
        for me in (g, b):
            assert lab(me, "C", g) and not lab(me, "D", g)
        assert lab(g, "D", b)
        # Ohtsuki-Iwasa 2006: p(BB)=C iff d(BB,C)=G and d(BB,D)=B
        assert (m.action(b, b) == "C") == (lab(b, "C", b) and not lab(b, "D", b))
        assert (m.action(g, g), m.action(g, b), m.action(b, g)) == ("C", "D", "C")

def test_kandori_matches_simulator():
    rng = random.Random(0)
    for T in (1, 2, 3):
        m = N[f"Kandori(T={T})"]; q, h = m.q0, -T
        for _ in range(5000):
            a, rg = rng.choice("CD"), rng.choice((True, False))
            h = min(0, h + 1) if (a == "C") == rg else -T          # genericKandori
            q = m.step(q, a, m.good.index(rg))
            assert m.good[q] == (h == 0)

def test_gandhi_matches_simulator():
    rng = random.Random(0)
    for name, bad_init in (("GandhiB", "C"), ("GandhiG", "D")):
        m = N[name]; q, vg, vb = m.q0, "C", bad_init
        for _ in range(5000):
            a, rg = rng.choice("CD"), rng.choice((True, False))
            if rg: vg = a                                          # saferep
            else:  vb = a
            q = m.step(q, a, m.good.index(rg))
            assert m.good[q] == (vg == "C" and vb == "D")

def test_codes_round_trip_and_are_distinct():
    codes = {k: encode(m) for k, m in N.items()}
    assert all(encode(decode(c)) == c for c in codes.values())
    assert len(set(codes.values())) == len(codes)

def test_allc_alld():
    for name, act in (("ALLD", "D"), ("ALLC", "C")):
        m = N[name]
        assert m.n == 1 and m.action(0, 0) == act
    assert encode(N["ALLD"]) == "L1.0.0000/DISC" and encode(N["ALLC"]) == "L1.0.0000/OR"

if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"): f(); print("ok", k)
