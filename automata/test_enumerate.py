"""Fast checks of enumerate_automata.py (seconds). The exhaustive checks are in crosscheck.py."""
import io, itertools, os
import numpy as np
import enumerate_automata as E
from normauto import Norm, encode, load

HERE = os.path.dirname(os.path.abspath(__file__))


def brute_force_codes(n):
    """All behaviour classes with exactly n reachable states, via the pure-Python encoder."""
    out = set()
    for good in itertools.product((False, True), repeat=n):
        for v in itertools.product(range(n), repeat=2 * n * n):
            d = tuple(tuple(tuple(v[q*2*n + a*n + r] for r in range(n)) for a in (0, 1)) for q in range(n))
            for q0 in range(n):
                c = encode(Norm(good, d, q0))
                if int(c.split(".")[0][1:]) == n:
                    out.add(c)
    return out


def test_n2_matches_brute_force():
    py = brute_force_codes(2)
    m = c = 0
    for s, k in E.chunks(2 ** 8):
        mi, cl, _ = E._full_chunk((2, s, k))
        m, c = m + mi, c + cl
    assert c == m == len(py) == 384
    buf = io.StringIO()
    E.emit_label(2, buf)
    assert {l.rsplit("/", 1)[0] for l in buf.getvalue().split()} == {x.rsplit("/", 1)[0] for x in py}


def test_known_norms_are_in_the_emitted_list():
    norms = load(os.path.join(HERE, "norms.json"))
    emitted = set()
    for n in (1, 2, 3):
        buf = io.StringIO()
        E.emit_label(n, buf)
        emitted |= set(buf.getvalue().split())
    inside = [k for k, m in norms.items() if encode(m) in emitted]
    outside = [k for k, m in norms.items() if encode(m) not in emitted]
    assert set(outside) == {"Kandori(T=3)", "GandhiB", "GandhiG"}, outside
    assert {f"L{i}" for i in range(1, 9)} | {"ALLC", "ALLD"} <= set(inside)


def test_label_counts():
    with E.Pool() as pool:
        assert E.count(3, False, pool) == (12_754_584, [2_238_876, 1_119_438])


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"): f(); print("ok", k)
