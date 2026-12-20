# Norm automata: formalization, encoding, 3-state search space

Builds on the definition in "Social norms as automata" (companion page to Wild et al., *A House Divided*).

## 1. Definitions

Actions A = {C, D}. A **norm automaton** is N = (Q, δ, G, q₀) with finite Q, δ : Q × A × Q → Q, good states G ⊆ Q and q₀ ∈ Q. Player i carries M[i] ∈ Q, initially q₀, and is good iff M[i] ∈ G. When i plays a against j:

M[i] := δ(M[i], a, M[j])

Let λ(q) = g if q ∈ G, else b. N is **label-only** if δ(q, a, r) depends on r only through λ(r); we then write δ(q, a, λ(r)).

A **behaviour rule** is β : {g,b}² → A, taking (own label, recipient label):

| β | gg | gb | bg | bb |
|---|----|----|----|----|
| DISC | C | D | C | D |
| OR | C | D | C | **C** |

A **norm** is the pair (N, β).

## 2. The norms

### Leading Eight (Q = {g, b}, G = {g}, q₀ = g)

All eight share: δ(·, C, g) = g, δ(·, D, g) = b, δ(g, D, b) = g. They differ against a bad recipient. "keep" means δ(q,…) = q, "flip" means the other state.

| Norm | C vs. bad | D vs. bad | β |
|------|-----------|-----------|---|
| L1 (standing) | g | keep | OR |
| L2 (consistent standing) | flip | keep | OR |
| L3 (simple standing) | g | g | DISC |
| L4 | keep | g | DISC |
| L5 | flip | g | DISC |
| L6 (stern judging) | b | g | DISC |
| L7 (strict standing) | keep | keep | DISC |
| L8 (judging) | b | keep | DISC |

β follows Ohtsuki & Iwasa (2006): a bad donor cooperates with a bad recipient iff δ(b,C,b) = g and δ(b,D,b) = b.

### Kandori(T)

Q = {0, −1, …, −T}, G = {0}, β = DISC. Call a *compliant* if (a = C and λ(r) = g) or (a = D and λ(r) = b).

δ(s, a, r) = min(0, s+1) if compliant, else −T.

q₀ = −T, as in the simulator (`KandoriInitiallyGood`, q₀ = 0, is a separate variant). |Q| = T+1.

### GANDHI

Q = A × A, holding (last action vs. good, last action vs. bad). G = {(C,D)}, β = DISC.

δ((x,y), a, r) = (a, y) if λ(r) = g, and (x, a) if λ(r) = b.

State names: (C,D) `ok`, (C,C) `blindly_trust`, (D,D) `always_defect`, (D,C) `both`.
q₀: GandhiB = (C,C), GandhiG = (C,D).

### ALLC and ALLD

Not norms in the usual sense, but they fit the same format as the 1-state norm in which everybody is always bad: with DISC every recipient is bad, so the donor defects (ALLD); with OR the donor is bad as well and cooperates (ALLC). They are the opponents for the invasion-speed experiments.

### MAFIA

MAFIA is **not** a norm automaton: its update depends on group membership, not only on the public state (it "cheats"). It is left out on purpose, as agreed with Prof. Wild.

## 3. Machine-readable format

JSON, `"format": "norm-automaton/1"`; schema in `norm-automaton.schema.json`, all norms above in `norms.json`.

```json
{"name": "L6", "states": ["good", "bad"], "good": ["good"], "initial": "good",
 "rule": "DISC", "recipient": "label",
 "delta": {"good": {"C": {"good": "good", "bad": "bad"},  "D": {"good": "bad", "bad": "good"}},
           "bad":  {"C": {"good": "good", "bad": "bad"},  "D": {"good": "bad", "bad": "good"}}}}
```

`delta[q][a][x]`: x is `"good"`/`"bad"` if `recipient` is `"label"`, or a state name if it is `"state"`.
The schema checks shape; `normauto.from_json` (pure Python) checks that state references and keys are consistent.

## 4. Equivalence

Think of a player's history as a binary tree: leaf q₀, and an inner node `a(own history, recipient history)`. N is then a deterministic tree automaton, and the set of histories ending in G is what can be observed. Two automata are **equivalent** iff they give every history the same label. By Myhill–Nerode for tree languages there is a unique minimal automaton:

1. Keep the states reachable from q₀ (closure under δ, with reachable states as recipients).
2. Take the coarsest partition that respects λ and is a congruence in **both** arguments of δ: merged states must be indistinguishable as actor and as recipient.

Consequences:
- If only one label is reachable, N collapses to the 1-state "all good" or "all bad".
- For "all good", DISC and OR coincide. For "all bad" they differ (they act as AllD and AllC).
- With two labels, DISC and OR differ (on bb), so they stay distinct.

## 5. Canonical encoding

Minimise, then number states in order of first discovery from q₀ (so q₀ = 0 and is not written).

    L<n>.<good bits>.<4n digits>/<rule>     label-only
    S<n>.<good bits>.<2n² digits>/<rule>    depends on the recipient's state

- L digits: δ(q,a,x) for q = 0…n−1, a ∈ (C, D), x ∈ (g, b). Discovery scans in the same order.
- S digits: δ(q,a,r) for q = 0…n−1, a ∈ (C, D), r = 0…n−1. Discovery scans state pairs shell by shell, max(i,j) = k: (0,k), …, (k,k), (k,0), …, (k,k−1); for each pair C then D.
- Label-only automata always use L. For n = 1, the digits of the label that never occurs are 0.

Equal codes ⇔ equivalent automata with the same (normalised) rule. Digits are base 36.

| Norm | Code |
|------|------|
| L1 | `L2.10.00100011/OR` |
| L2 | `L2.10.01100011/OR` |
| L3 | `L2.10.00100010/DISC` |
| L4 | `L2.10.00100110/DISC` |
| L5 | `L2.10.01100010/DISC` |
| L6 | `L2.10.01100110/DISC` |
| L7 | `L2.10.00100111/DISC` |
| L8 | `L2.10.01100111/DISC` |
| Kandori(1) | `L2.01.10011001/DISC` |
| Kandori(2) | `L3.001.100120022002/DISC` |
| Kandori(3) | `L4.0001.1001200230033003/DISC` |
| GandhiB | `L4.0010.0012011320322133/DISC` |
| GandhiG | `L4.1000.0120113003221332/DISC` |
| ALLD | `L1.0.0000/DISC` |
| ALLC | `L1.0.0000/OR` |

## 6. Search space, up to 3 states

| | label-only | δ sees recipient state |
|---|---:|---:|
| Raw tables (δ, G, q₀) with 3 states | 12,754,584 | 9,298,091,736 |
| Up to renaming of states | 2,125,926 | 1,549,695,078 |
| Behaviour classes, minimal size 1 | 2 | 2 |
| Behaviour classes, minimal size 2 | 384 | 384 |
| Behaviour classes, minimal size 3 | 1,119,438 | 963,330,988 |
| **Behaviour classes, total** | **1,119,824** | **963,331,374** |
| **Norms (with DISC/OR)** | **2,239,647** | **1,926,662,747** |

The right column includes the left one. Norms = 2 × classes − 1.

**Coverage:** the space contains all of the Leading Eight and Kandori T ≤ 2. It does **not** contain GANDHI (minimal size 4) or Kandori T ≥ 3.

### Checks
- n = 3: minimal tables with q₀ = 0 number exactly 2 × the canonical ones, as required (no non-trivial automorphisms). `enumerate_automata.py` asserts this on every run.
- The label-only count 1,119,438 agrees between the label-only run, the label-only subset of the full run, and a pure-Python brute force with `normauto.encode` (`crosscheck.py`), which also produces exactly the same codes.
- numpy and pure Python agree on minimality and canonical form for 100,000 random state-dependent tables.
- The Burnside count reproduces the "up to renaming" row.
- The JSON norms reproduce the published tables and the update logic of `genericKandori` / `saferep`.

## 7. Assumptions and limits
- All players start in q₀ and only player histories feed δ. Heaven/hell contacts or a polarizing player in the simulator inject labels from outside, which would break the collapse of one-label automata.
- q₀ is part of a norm. q₀ = g for L2–L8 is a choice made here.
- Equivalence means identical labels in every run. Norms that merely behave alike statistically stay separate.
- Mafia and Gandhi++ use information other than the public state and are not norm automata of this form.

## 8. Run

Python 3 and numpy only (numpy is already a dependency of the simulator). Run from this folder.

    python3 build_norms.py                    # writes norms.json
    python3 normauto.py                       # minimal sizes and codes of the known norms
    python3 test_norms.py                     # norms vs. published tables and simulator rules
    python3 test_enumerate.py                 # fast checks of the enumerator (~15 s)
    python3 enumerate_automata.py --label-only   # label-only counts (~5 s)
    python3 enumerate_automata.py             # all counts (~6 min on 4 cores)
    python3 crosscheck.py                     # exhaustive pure-Python cross-check (~1 min on 4 cores)

The test files also run under pytest.

The enumerator counts classes without storing them. To feed a simulation, it can write the canonical codes:

    python3 enumerate_automata.py --emit-label 3 > label3.txt              # 2.2 million norms, ~50 MB
    python3 enumerate_automata.py --emit-full 3 --shard 0/729 > s3_000.txt # state-dependent, one shard

The full state-dependent list (about 1.9 billion norms, ~50 GB as text) is only practical shard by shard.
