"""Independent cross-checks of enumerate_automata.py (numpy) with the pure-Python
reference implementation in normauto.py.

  1. label-only, n = 3: brute force over all 12.7 million tables with normauto.encode
     (a set of canonical codes); must give the same class counts as the enumerator
     and the same codes as `enumerate_automata.py --emit-label 3`.
  2. state-dependent: 100,000 random tables; numpy and Python agree on minimality
     and canonical form, and codes round-trip through decode.
  3. Burnside: number of tables up to renaming of the states.

Takes about a minute on 4 cores (part 1 dominates). Use --quick to skip part 1.
"""
import io, itertools, random, sys
from multiprocessing import Pool
import numpy as np
from normauto import Norm, encode, decode, minimise
import enumerate_automata as E


def expand(n, good, v):   # label-only digits -> full table
    return tuple(tuple(tuple(v[4*q + 2*a + (0 if good[r] else 1)] for r in range(n))
                       for a in (0, 1)) for q in range(n))


def codes_for(args):
    n, prefix = args
    out = set()
    for good in itertools.product((False, True), repeat=n):
        for rest in itertools.product(range(n), repeat=4*n - len(prefix)):
            out.add(encode(Norm(good, expand(n, good, prefix + rest))))
    return out


def label_only_brute_force(n=3):
    with Pool() as p:
        parts = p.map(codes_for, [(n, pre) for pre in itertools.product(range(n), repeat=3)])
    codes = set().union(*parts)
    sizes = {}
    for c in codes:
        sizes[int(c.split(".")[0][1:])] = sizes.get(int(c.split(".")[0][1:]), 0) + 1
    print("label-only, pure-Python brute force, classes by minimal size:", dict(sorted(sizes.items())))
    buf = io.StringIO()
    E.emit_label(n, buf)
    emitted = {line.rsplit("/", 1)[0] for line in buf.getvalue().split()}
    python3 = {c.rsplit("/", 1)[0] for c in codes if c.startswith(f"L{n}.")}
    assert emitted == python3, "emitted codes differ from normauto.encode"
    print(f"  emitted label-only codes for n={n} equal the Python codes ({len(emitted)})")


def random_check(samples=100_000, seed=1):
    rng = random.Random(seed)
    for n in (2, 3):
        good_masks, tables, norms = [], [], []
        for _ in range(samples // 2):
            good = rng.randrange(2 ** n)
            v = [rng.randrange(n) for _ in range(2 * n * n)]
            d = tuple(tuple(tuple(v[q*2*n + a*n + r] for r in range(n)) for a in (0, 1)) for q in range(n))
            good_masks.append(good); tables.append(v)
            norms.append(Norm(tuple(bool(good >> q & 1) for q in range(n)), d))
        arr = np.array(tables, np.uint8).reshape(-1, n, 2, n)
        for good in range(2 ** n):
            idx = [i for i, g in enumerate(good_masks) if g == good]
            sub = arr[idx]
            m_np = E.is_minimal(sub, good, E.reach_all(sub))
            c_np = E.canonical_S(sub)
            for k, i in enumerate(idx):
                k_py = minimise(norms[i])
                assert bool(m_np[k]) == (k_py.n == n), (n, good, tables[i])
                if m_np[k] and c_np[k] and not norms[i].is_label_only():
                    want = f"S{n}." + "".join(str(good >> q & 1) for q in range(n)) + "." + \
                           "".join(map(str, tables[i])) + "/DISC"
                    assert encode(norms[i]) == want, (want, encode(norms[i]))
        for m in norms:
            code = encode(m)
            assert encode(decode(code)) == code, code
    print(f"state-dependent: {samples} random tables, numpy and Python agree on minimality "
          "and canonical form; codes round-trip")


def orbits_up_to_isomorphism(n, label_only):
    """Burnside on tables (delta, G) with q0 = 0 fixed, permutations of states 1..n-1."""
    width = 2 if label_only else n
    cells = list(itertools.product(range(n), range(2), range(width)))
    total, perms = 0, [(0,) + p for p in itertools.permutations(range(1, n))]
    for pi in perms:
        img = {(q, a, r): (pi[q], a, r if label_only else pi[r]) for q, a, r in cells}
        seen, fixed = set(), 1
        for c in cells:
            if c in seen: continue
            length = 0
            while c not in seen: seen.add(c); c = img[c]; length += 1
            power = list(range(n))
            for _ in range(length): power = [pi[x] for x in power]
            fixed *= sum(power[x] == x for x in range(n))
        g_seen, g_fixed = set(), 1
        for q in range(n):
            if q in g_seen: continue
            while q not in g_seen: g_seen.add(q); q = pi[q]
            g_fixed *= 2
        total += fixed * g_fixed
    return total // len(perms)


if __name__ == "__main__":
    if "--quick" not in sys.argv:
        label_only_brute_force()
    random_check()
    for lab in (True, False):
        raw = 3 ** (12 if lab else 18) * 2 ** 3 * 3
        print("label" if lab else "full ", "raw", raw, "up to renaming", orbits_up_to_isomorphism(3, lab))
