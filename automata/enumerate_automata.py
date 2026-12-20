"""Enumerates norm automata with n <= 3 states up to behavioural equivalence (Python + numpy).

Every equivalence class has exactly one canonical representative: minimal, q0 = 0,
states numbered in order of first discovery (see normauto._bfs_order). So we test
every table and count the canonical minimal ones; no deduplication storage is needed.

The tests are vectorised with numpy: a chunk of tables is one array of shape
(N, n, 2, n) with d[k, q, a, r] = delta(q, a, r) of table k.

Self-check: a minimal reachable automaton has no non-trivial automorphism, so the
number of minimal tables with q0 = 0 must be exactly (n-1)! * (number of classes).

usage:
  python3 enumerate_automata.py                 # label-only and full counts, n = 1..3
  python3 enumerate_automata.py --label-only    # only the label-only class (seconds)
  python3 enumerate_automata.py --emit-label 3 > label3.txt
        writes the canonical codes of all label-only classes of minimal size 3
  python3 enumerate_automata.py --emit-full 3 --shard 5/729 > s3_005.txt
        writes the canonical S-codes (state-dependent, not label-only) of one shard
"""
import argparse, math, sys, time
from multiprocessing import Pool
import numpy as np

DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


# --------------------------------------------------------------------------- tables
def digits(start, count, base, width):
    """Rows start..start+count-1 written in base `base`, least significant digit first."""
    x = np.arange(start, start + count, dtype=np.int64)
    out = np.empty((count, width), np.uint8)
    for k in range(width):
        x, out[:, k] = np.divmod(x, base)
    return out


def full_tables(n, start, count):
    """Tables with delta(q, a, r) = digit q*2n + a*n + r."""
    return digits(start, count, n, 2 * n * n).reshape(count, n, 2, n)


def label_tables(n, good, start, count):
    """Label-only tables: digit 4q + 2a + l, l = 0 for a good, 1 for a bad recipient."""
    v = digits(start, count, n, 4 * n).reshape(count, n, 2, 2)
    lab = np.array([0 if good >> r & 1 else 1 for r in range(n)])
    return v[:, :, :, lab]


def labels(n, good):
    return np.array([good >> q & 1 for q in range(n)], np.uint8)


# --------------------------------------------------------------------------- tests
def reach_all(d):
    """True where every state is reachable from q0 = 0 (recipients must be reachable too)."""
    N, n = d.shape[0], d.shape[1]
    seen = np.zeros((N, n), bool)
    seen[:, 0] = True
    states = np.arange(n)
    for _ in range(n - 1):
        new = seen.copy()
        for q in range(n):
            for r in range(n):
                both = seen[:, q] & seen[:, r]
                for a in range(2):
                    new |= both[:, None] & (d[:, q, a, r][:, None] == states)
        seen = new
    return seen.all(axis=1)


def is_minimal(d, good, reach):
    """Minimal = all states reachable and no two states can be merged.
    Coarsest partition that respects the labels and is a congruence in both
    arguments of delta (as actor AND as recipient)."""
    N, n = d.shape[0], d.shape[1]
    if n == 1:
        return np.ones(N, bool)
    if good == 0 or good == (1 << n) - 1:          # one label only: collapses to 1 state
        return np.zeros(N, bool)
    lab = labels(n, good)
    b = np.broadcast_to(lab, (N, n)).astype(np.int8)
    actor = d.reshape(N, n, 2 * n)                               # d[q, (a, r)]
    recip = d.transpose(0, 3, 1, 2).reshape(N, n, 2 * n)         # d[(s, a), q]
    for _ in range(n):
        sig = np.concatenate([b[:, :, None],
                              np.take_along_axis(b, actor.reshape(N, -1), 1).reshape(N, n, -1),
                              np.take_along_axis(b, recip.reshape(N, -1), 1).reshape(N, n, -1)],
                             axis=2)
        nb = np.empty_like(b)
        for q in range(n):
            nb[:, q] = q
            for p in reversed(range(q)):                         # first p with equal signature
                same = (sig[:, p] == sig[:, q]).all(axis=1)
                nb[:, q] = np.where(same, nb[:, p], nb[:, q])
        b = nb
    distinct = np.ones(N, bool)
    for q in range(n):
        for p in range(q):
            distinct &= b[:, p] != b[:, q]
    return reach & distinct


def scan(d, order_for_k):
    """Shared core of the canonical tests: walk the discovery scan, require that every
    new state number appears exactly when it is first discovered, and that all are found."""
    N, n = d.shape[0], d.shape[1]
    found = np.ones(N, np.int64)
    ok = np.ones(N, bool)
    for k in range(n):
        active = k < found
        for cell in order_for_k(k):
            t = cell(d).astype(np.int64)
            ok &= ~(active & (t > found))
            found += active & (t == found)
    return ok & (found == n)


def canonical_S(d):
    """Scan state pairs shell by shell, max(i, j) = k: (0,k)..(k,k), (k,0)..(k,k-1); C then D."""
    def order(k):
        pairs = [(i, k) for i in range(k + 1)] + [(k, j) for j in range(k)]
        return [lambda d, i=i, j=j, a=a: d[:, i, a, j] for i, j in pairs for a in (0, 1)]
    return scan(d, order)


def canonical_L(d, good):
    """Label-only: scan (state q, action C/D, recipient label good/bad)."""
    n = d.shape[1]
    rs = [r for l in (1, 0) for r in [next((r for r in range(n) if (good >> r & 1) == l), None)]
          if r is not None]
    return scan(d, lambda k: [lambda d, a=a, r=r: d[:, k, a, r] for a in (0, 1) for r in rs])


def is_label_only(d, good):
    n = d.shape[1]
    ok = np.ones(d.shape[0], bool)
    for r in range(n):
        for s in range(r):
            if (good >> r & 1) == (good >> s & 1):
                ok &= (d[:, :, :, r] == d[:, :, :, s]).all(axis=(1, 2))
    return ok


# --------------------------------------------------------------------------- counting
CHUNK = 3 ** 12


def chunks(total):
    return [(s, min(CHUNK, total - s)) for s in range(0, total, CHUNK)]


def _label_chunk(args):
    n, start, count = args
    minimal = classes = 0
    for good in range(1 << n):
        d = label_tables(n, good, start, count)
        m = is_minimal(d, good, reach_all(d))
        minimal += int(m.sum())
        classes += int((m & canonical_L(d, good)).sum())
    return minimal, classes


def _full_chunk(args):
    n, start, count = args
    d = full_tables(n, start, count)
    d = d[reach_all(d)]                 # unreachable states: never minimal
    canon = canonical_S(d)
    reach = np.ones(len(d), bool)
    minimal = classes = label_only = 0
    for good in range(1 << n):
        m = is_minimal(d, good, reach)
        minimal += int(m.sum())
        c = m & canon
        classes += int(c.sum())
        label_only += int((c & is_label_only(d, good)).sum())
    return minimal, classes, label_only


def count(n, full, pool):
    total = n ** (2 * n * n if full else 4 * n)
    parts = pool.map(_full_chunk if full else _label_chunk,
                     [(n, s, c) for s, c in chunks(total)])
    sums = [sum(p[i] for p in parts) for i in range(len(parts[0]))]
    raw = total * (1 << n) * n          # tables x good sets x initial state
    return raw, sums


# --------------------------------------------------------------------------- emitting codes
def _codes(prefix, n, good, rows):
    bits = "".join(str(good >> q & 1) for q in range(n))
    for row in rows:
        yield f"{prefix}{n}.{bits}." + "".join(DIGITS[x] for x in row)


def emit_label(n, out):
    for good in range(1 << n):
        rs = [r for l in (1, 0) for r in [next((r for r in range(n) if (good >> r & 1) == l), None)]]
        for s, c in chunks(n ** (4 * n)):
            d = label_tables(n, good, s, c)
            keep = is_minimal(d, good, reach_all(d)) & canonical_L(d, good)
            sel = d[keep]
            if not len(sel):
                continue
            rows = np.stack([sel[:, :, a, r] if r is not None else np.zeros_like(sel[:, :, 0, 0])
                             for a in (0, 1) for r in rs], axis=2).reshape(len(sel), -1)
            for code in _codes("L", n, good, rows):
                for rule in (("DISC",) if good == (1 << n) - 1 else ("DISC", "OR")):
                    out.write(f"{code}/{rule}\n")


def emit_full(n, shard, shards, out):
    """Only automata that are NOT label-only; the label-only ones come from emit_label."""
    allc = chunks(n ** (2 * n * n))
    for s, c in allc[shard::shards]:
        d = full_tables(n, s, c)
        reach, canon = reach_all(d), canonical_S(d)
        for good in range(1 << n):
            keep = is_minimal(d, good, reach) & canon & ~is_label_only(d, good)
            for code in _codes("S", n, good, d[keep].reshape(int(keep.sum()), -1)):
                out.write(f"{code}/DISC\n{code}/OR\n")


# --------------------------------------------------------------------------- main
def report(full_too):
    rows = {}
    with Pool() as pool:
        for full in ((False, True) if full_too else (False,)):
            name = "full" if full else "label"
            for n in (1, 2, 3):
                t = time.time()
                raw, sums = count(n, full, pool)
                minimal, classes = sums[0], sums[1]
                assert minimal == math.factorial(n - 1) * classes, "automorphism self-check failed"
                rows[name, n] = classes
                extra = f" label_only={sums[2]}" if full else ""
                print(f"{name} n={n}: raw={raw} minimal_q0_fixed={minimal} classes={classes}"
                      f"{extra}  ({time.time() - t:.1f}s)", flush=True)
    for name in ("label", "full"):
        if (name, 3) not in rows:
            continue
        cls = sum(rows[name, n] for n in (1, 2, 3))
        print(f"{name}: behaviour classes with <= 3 states = {cls}, "
              f"norms (with DISC/OR) = {2 * cls - 1}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--label-only", action="store_true", help="skip the state-dependent count")
    ap.add_argument("--emit-label", type=int, metavar="N")
    ap.add_argument("--emit-full", type=int, metavar="N")
    ap.add_argument("--shard", default="0/1", help="i/k: the i-th of k shards (with --emit-full)")
    args = ap.parse_args()
    if args.emit_label:
        emit_label(args.emit_label, sys.stdout)
    elif args.emit_full:
        i, k = map(int, args.shard.split("/"))
        emit_full(args.emit_full, i, k, sys.stdout)
    else:
        report(not args.label_only)
