"""Benchmark tables for fairbalance-lab. Run: python3 -m benchmarks.bench"""
import random
import statistics
import time

from fairbalance import (
    anneal,
    census as _census,
    compositions,
    distances_to_fair,
    edge_dynamics,
    greedy,
    obstruction_decomposition,
    predicted_feasible,
    random_composition,
    random_feasible_state,
    trap_stats,
    universal_formula,
)


_CACHE = {}


def census(n, k):  # memoised wrapper over fairbalance.census
    if (n, k) not in _CACHE:
        _CACHE[(n, k)] = _census(n, k)
    return _CACHE[(n, k)]


def table1():
    print("== 1. Characterisation census: two obstructions vs exact BFS ==")
    for k, nmax in [(3, 36), (4, 28), (5, 22), (6, 18), (8, 16)]:
        tot = feas = mism = 0
        worst = None
        for n in range(k, nmax + 1):
            c = census(n, k)
            tot += c["states"]; feas += c["feasible"]; mism += c["mismatch"]
            if worst is None or c["feasible_frac"] < worst[1]:
                worst = (n, c["feasible_frac"])
        print(f"k={k} N<={nmax}: states={tot} feasible={feas} "
              f"({feas/tot:.3f}) mismatch={mism} scarcest N={worst[0]} "
              f"frac={worst[1]:.4f}")


def table2():
    print("\n== 2. Which obstruction binds? (gcd_ok, odd_ok, feasible) ==")
    for n, k in [(12, 3), (14, 3), (11, 4), (19, 4), (14, 5), (16, 5),
                 (20, 3), (24, 4), (15, 5), (21, 4)]:
        c = obstruction_decomposition(n, k)
        parts = {key: v for key, v in sorted(c.items()) if v}
        print(f"N={n} k={k}: {parts}")


def table3():
    print("\n== 3. Universal (N,k): formula vs census ==")
    for k, nmax in [(3, 36), (4, 28), (5, 22), (6, 18)]:
        bad = [n for n in range(k, nmax + 1)
               if census(n, k)["all_feasible"] != universal_formula(n, k)]
        univ = [n for n in range(k, 81) if universal_formula(n, k)]
        print(f"k={k}: census mismatches N<={nmax}: {bad}; "
              f"universal N<=80 by formula: {univ}")


def table4():
    print("\n== 4. k=2: where sufficiency breaks ==")
    for n in range(2, 33):
        c = census(n, 2)
        if c["mismatch"] or n in (12, 16):
            print(f"N={n}: states={c['states']} feasible={c['feasible']} "
                  f"mismatch={c['mismatch']} examples={c['mismatch_examples'][:3]}")


def table5():
    print("\n== 5. Distance to fair: growth with N and k ==")
    for k, ns in [(3, [23, 40, 80, 160]), (4, [23, 40, 60]),
                  (5, [20, 30]), (6, [24]), (8, [20])]:
        for n in ns:
            c = census(n, k)
            print(f"k={k} N={n}: states={c['states']} "
                  f"feasible_frac={c['feasible_frac']:.4f} "
                  f"max_dist={c['max_dist']} mean_dist={c['mean_dist']:.2f} "
                  f"hardest={c['hardest'][:2]}")


def table6():
    print("\n== 6. Edge dynamics and traps ==")
    for n, k in [(20, 3), (21, 4), (18, 5), (16, 4), (14, 4), (19, 4)]:
        e = edge_dynamics(n, k)
        t = trap_stats(n, k)
        print(f"N={n} k={k}: edges={e['edges']} odd_drop={e['odd_drop']} "
              f"zero_creating={e['zero_creating']} "
              f"invariant_violations={e['invariant_violations']} | "
              f"feasible_nonfair={t['feasible_nonfair']} "
              f"has_infeasible_move={t['has_infeasible_move']} "
              f"has_zero_move={t['has_zero_move']}")


def table7():
    print("\n== 7. Greedy L1 descent vs optimal BFS ==")
    for n, k in [(23, 3), (23, 4), (20, 5), (16, 4), (12, 3), (31, 4)]:
        dist = distances_to_fair(n, k)
        feas = [s for s in compositions(n, k) if s in dist]
        res = [greedy(s) for s in feas]
        ok = [(s, r) for s, r in zip(feas, res) if r[0]]
        print(f"N={n} k={k}: feasible={len(feas)} greedy_ok={len(ok)} "
              f"({len(ok)/len(feas):.3f}) "
              f"mean_greedy_steps={statistics.mean([r[1] for _, r in ok]):.2f} "
              f"mean_optimal={statistics.mean([dist[s] for s in feas]):.2f} "
              f"max_ratio={max(r[1]/max(dist[s],1) for s, r in ok):.2f}")


def table8():
    print("\n== 8. Large N: greedy and randomised descent (no BFS) ==")
    rng = random.Random(20261223)
    for n, k, trials in [(1000, 10, 20), (10000, 20, 5), (30000, 5, 10)]:
        rand_pred = sum(predicted_feasible(random_composition(n, k, rng))
                        for _ in range(30))
        g_ok = a_ok = 0
        g_steps = []
        for _ in range(trials):
            s = random_feasible_state(n, k, rng, reverse_steps=20 * k)
            ok, steps, _ = greedy(s, max_steps=200000)
            if ok:
                g_ok += 1; g_steps.append(steps)
            ok2, _ = anneal(s, rng, max_steps=2000, restarts=2)
            a_ok += ok2
        print(f"N={n} k={k}: random_predicted_feasible={rand_pred}/30 "
              f"reverse_generated: greedy_ok={g_ok}/{trials} anneal_ok={a_ok}/{trials} "
              f"mean_greedy_steps={statistics.mean(g_steps) if g_steps else 0:.1f}")


if __name__ == "__main__":
    t0 = time.time()
    for fn in (table1, table2, table3, table4, table5, table6, table7, table8):
        fn()
    print(f"\ntotal {time.time()-t0:.1f}s")
