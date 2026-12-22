"""Fair balancing under the doubling rule: exact small-scale analysis.

Model (reconstructed from the abstract of arXiv:2612.34504 only):
N tokens sit on k fields, at least one per field initially.  A move
picks a donor field i and a receiver field j != i with a_i >= a_j > 0,
takes a_j tokens from i and puts them on j, so the receiver doubles:
a_i -= a_j, a_j *= 2.  The goal is a fair distribution, where any two
fields differ by at most one token.

The abstract states two obstructions carry the whole analysis for
k >= 3: the odd part of gcd(a_1, ..., a_k) never changes, and the
number of fields with an odd count never increases.  This module
checks that characterisation exactly by reverse BFS from the fair
states over the full directed state graph (including states with a
zero field, which a move can create when donor == receiver), and
measures distances, traps, greedy behaviour and edge dynamics.
Everything is exact integer arithmetic; no floats in any verdict.
"""

from collections import Counter, deque
from math import gcd
import random
import statistics


# ---------------------------------------------------------------- states

def compositions(n, k, allow_zero=False):
    """Ordered compositions of n into k parts (positive unless allow_zero)."""
    if k == 1:
        if n >= (0 if allow_zero else 1):
            yield (n,)
        return
    lo = 0 if allow_zero else 1
    hi = n - (k - 1) * lo
    for first in range(lo, hi + 1):
        for rest in compositions(n - first, k - 1, allow_zero):
            yield (first,) + rest


def moves(state):
    """All legal moves as (donor, receiver, new_state).

    A receiver holding 0 can never grow (doubling 0 is 0) and taking
    0 from a donor changes nothing, so zero receivers are excluded:
    a zero field is dead forever.
    """
    k = len(state)
    out = []
    for i in range(k):
        for j in range(k):
            if i != j and state[j] > 0 and state[i] >= state[j]:
                t = list(state)
                t[i] -= state[j]
                t[j] *= 2
                out.append((i, j, tuple(t)))
    return out


def successors(state):
    return [t for _, _, t in moves(state)]


def is_fair(state):
    return max(state) - min(state) <= 1


def fair_values(n, k):
    """Sorted multiset of a fair distribution: r fields q+1, k-r fields q."""
    q, r = divmod(n, k)
    return tuple(sorted([q + 1] * r + [q] * (k - r)))


def fair_states(n, k):
    return [s for s in compositions(n, k, allow_zero=True) if is_fair(s)]


# ------------------------------------------------------------ obstructions

def odd_part(m):
    """m with all factors of 2 removed (odd_part(0) = 0 by convention)."""
    if m == 0:
        return 0
    while m % 2 == 0:
        m //= 2
    return m


def state_gcd(state):
    g = 0
    for x in state:
        g = gcd(g, x)
    return g


def odd_count(state):
    return sum(x % 2 for x in state)


def fair_gcd(n, k):
    q, r = divmod(n, k)
    return q if r == 0 else 1  # gcd(q, q+1) = 1 when both values occur


def fair_odd_count(n, k):
    q, r = divmod(n, k)
    return r if q % 2 == 0 else k - r


def obstructions(state):
    """The two abstract obstructions, evaluated against the fair target."""
    n, k = sum(state), len(state)
    return {
        "gcd_odd_part": odd_part(state_gcd(state)),
        "fair_gcd_odd_part": odd_part(fair_gcd(n, k)),
        "gcd_ok": odd_part(state_gcd(state)) == odd_part(fair_gcd(n, k)),
        "odd_count": odd_count(state),
        "fair_odd_count": fair_odd_count(n, k),
        "odd_ok": odd_count(state) >= fair_odd_count(n, k),
    }


def predicted_feasible(state):
    o = obstructions(state)
    return o["gcd_ok"] and o["odd_ok"]


def prime_factors(n):
    out = set()
    d = 2
    while d * d <= n:
        if n % d == 0:
            out.add(d)
            while n % d == 0:
                n //= d
        d += 1
    if n > 1:
        out.add(n)
    return out


def universal_formula(n, k):
    """Abstract's criterion for *every* initial distribution to be fair-able
    (stated for k >= 3): every odd prime factor p of N has p*k > N, and
    N < 2k or N differs by at most one from a multiple of 2k."""
    if any(p * k <= n for p in prime_factors(n) if p % 2 == 1):
        return False
    if n < 2 * k:
        return True
    m = round(n / (2 * k))
    return abs(n - m * 2 * k) <= 1


# ------------------------------------------------------------------- BFS

def distances_to_fair(n, k):
    """Exact directed distance to the fair set for every state (zeros
    included), by reverse BFS from all fair states."""
    rev = {s: [] for s in compositions(n, k, allow_zero=True)}
    for s in rev:
        for t in successors(s):
            rev[t].append(s)
    dist = {}
    dq = deque()
    for s in fair_states(n, k):
        dist[s] = 0
        dq.append(s)
    while dq:
        s = dq.popleft()
        for p in rev[s]:
            if p not in dist:
                dist[p] = dist[s] + 1
                dq.append(p)
    return dist


def shortest_path(state, dist):
    """One shortest move sequence to a fair state, or None if infeasible."""
    if state not in dist:
        return None
    path = [state]
    while dist[path[-1]] > 0:
        cur = path[-1]
        nxt = min((t for t in successors(cur) if dist.get(t, 10 ** 9) == dist[cur] - 1),
                  key=lambda t: t)
        path.append(nxt)
    return path


def census(n, k):
    """Full exact census over positive initial distributions."""
    dist = distances_to_fair(n, k)
    pos = list(compositions(n, k))
    feas = [s for s in pos if s in dist]
    mismatch = [s for s in pos if (s in dist) != predicted_feasible(s)]
    ds = [dist[s] for s in feas]
    return {
        "n": n, "k": k, "states": len(pos), "feasible": len(feas),
        "feasible_frac": len(feas) / len(pos) if pos else 0.0,
        "mismatch": len(mismatch), "mismatch_examples": mismatch[:5],
        "max_dist": max(ds) if ds else 0,
        "mean_dist": statistics.mean(ds) if ds else 0.0,
        "hardest": [s for s in feas if dist[s] == max(ds)][:5] if ds else [],
        "all_feasible": len(feas) == len(pos),
        "dist": dist,
    }


def obstruction_decomposition(n, k):
    """Count positive states by (gcd_ok, odd_ok, actually feasible)."""
    dist = distances_to_fair(n, k)
    c = Counter()
    for s in compositions(n, k):
        o = obstructions(s)
        c[(o["gcd_ok"], o["odd_ok"], s in dist)] += 1
    return c


def edge_dynamics(n, k):
    """Invariants checked on every directed edge of the full state graph."""
    states = list(compositions(n, k, allow_zero=True))
    odd_drop = Counter()
    edges = 0
    zero_creating = 0
    invariant_violations = 0
    for s in states:
        for t in successors(s):
            edges += 1
            odd_drop[odd_count(s) - odd_count(t)] += 1
            if 0 in t and 0 not in s:
                zero_creating += 1
            if (sum(t) != n
                    or odd_part(state_gcd(t)) != odd_part(state_gcd(s))
                    or odd_count(t) > odd_count(s)):
                invariant_violations += 1
    return {"states": len(states), "edges": edges, "odd_drop": dict(odd_drop),
            "zero_creating": zero_creating,
            "invariant_violations": invariant_violations}


def trap_stats(n, k):
    """Among feasible non-fair states: how many have a move that destroys
    feasibility, or a move that creates a dead zero field."""
    dist = distances_to_fair(n, k)
    pos = [s for s in compositions(n, k) if s in dist and dist[s] > 0]
    has_bad = sum(1 for s in pos if any(t not in dist for t in successors(s)))
    has_zero = sum(1 for s in pos if any(0 in t for t in successors(s)))
    return {"feasible_nonfair": len(pos), "has_infeasible_move": has_bad,
            "has_zero_move": has_zero}


# ----------------------------------------------------------------- greedy

def l1_to_fair(state):
    n, k = sum(state), len(state)
    return sum(abs(a - b) for a, b in zip(sorted(state), fair_values(n, k)))


def greedy(state, max_steps=100000):
    """Steepest-descent on L1 distance to the fair multiset.
    Returns (reached_fair, steps, final_state)."""
    s = tuple(state)
    seen = {s}
    steps = 0
    while not is_fair(s) and steps < max_steps:
        cand = successors(s)
        if not cand:
            return False, steps, s
        cand.sort(key=lambda t: (l1_to_fair(t), max(t) - min(t), t))
        s = cand[0]
        steps += 1
        if s in seen:
            return False, steps, s
        seen.add(s)
    return is_fair(s), steps, s


def anneal(state, rng, max_steps=20000, restarts=20):
    """Randomised L1 descent with random tie-breaking and occasional
    random moves; restarts from the initial state.  For large N where
    BFS is impossible.  Returns (reached_fair, total_steps)."""
    start = tuple(state)
    total = 0
    for _ in range(restarts):
        s = start
        seen = {s}
        for step in range(max_steps):
            if is_fair(s):
                return True, total + step
            cand = successors(s)
            if not cand:
                break
            cand.sort(key=lambda t: l1_to_fair(t))
            best = l1_to_fair(cand[0])
            pool = [t for t in cand if l1_to_fair(t) <= best + 2]
            s = rng.choice(pool) if rng.random() < 0.3 else rng.choice(
                [t for t in cand if l1_to_fair(t) == best])
            if s in seen and rng.random() < 0.5:
                break
            seen.add(s)
        total += max_steps
    return is_fair(s), total


def random_feasible_state(n, k, rng, reverse_steps=200):
    """A guaranteed-feasible positive state, built by random reverse
    moves from a fair state.  Reverse of a move: pick an even field
    2x (the doubled receiver), halve it back to x and give x tokens
    to another field (the donor being repaid).  Positivity is kept,
    so the forward path back to fair never creates a zero."""
    s = list(fair_values(n, k))
    rng.shuffle(s)
    for _ in range(reverse_steps):
        evens = [j for j in range(k) if s[j] >= 2 and s[j] % 2 == 0]
        if not evens:
            break
        j = rng.choice(evens)
        i = rng.choice([x for x in range(k) if x != j])
        x = s[j] // 2
        s[j] = x
        s[i] += x
    return tuple(s)


def random_composition(n, k, rng):
    cuts = sorted(rng.sample(range(1, n), k - 1))
    parts = [cuts[0]] + [cuts[i] - cuts[i - 1] for i in range(1, k - 1)] \
        + [n - cuts[-1]]
    return tuple(parts)
