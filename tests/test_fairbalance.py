import random
import unittest

from fairbalance import (
    anneal,
    census,
    compositions,
    distances_to_fair,
    edge_dynamics,
    fair_odd_count,
    fair_values,
    greedy,
    is_fair,
    l1_to_fair,
    moves,
    obstruction_decomposition,
    obstructions,
    odd_count,
    odd_part,
    predicted_feasible,
    random_composition,
    random_feasible_state,
    shortest_path,
    state_gcd,
    successors,
    trap_stats,
    universal_formula,
)


class TestMoves(unittest.TestCase):
    def test_receiver_doubles_donor_pays(self):
        self.assertIn((0, 1, (7, 6, 3)), moves((10, 3, 3)))

    def test_donor_must_afford(self):
        for i, j, _ in moves((2, 5, 5)):
            self.assertNotEqual(i, 0)

    def test_equal_fields_create_dead_zero(self):
        self.assertIn((0, 1, (0, 8, 4)), moves((4, 4, 4)))
        # a zero field can never receive or recover
        for i, j, t in moves((0, 8, 4)):
            self.assertNotEqual(j, 0)
            self.assertEqual(t[0], 0)

    def test_sum_preserved(self):
        for s in compositions(14, 4, allow_zero=True):
            for t in successors(s):
                self.assertEqual(sum(t), 14)


class TestObstructions(unittest.TestCase):
    def test_odd_part(self):
        self.assertEqual([odd_part(x) for x in (1, 2, 6, 12, 24, 36)],
                         [1, 1, 3, 3, 3, 9])

    def test_fair_targets(self):
        self.assertEqual(fair_values(12, 3), (4, 4, 4))
        self.assertEqual(fair_values(14, 4), (3, 3, 4, 4))
        self.assertEqual(fair_odd_count(12, 3), 0)
        self.assertEqual(fair_odd_count(15, 5), 5)
        self.assertEqual(fair_odd_count(14, 4), 2)

    def test_abstract_examples(self):
        # 12 tokens on 3 fields: some starts cannot be made fair
        c = census(12, 3)
        self.assertLess(c["feasible"], c["states"])
        self.assertFalse(predicted_feasible((3, 3, 6)))   # gcd odd part 3 != 1
        self.assertTrue(predicted_feasible((10, 1, 1)))
        # 16 tokens on 4 fields: all of them can
        self.assertTrue(census(16, 4)["all_feasible"])

    def test_invariants_on_every_edge(self):
        for n, k in [(16, 4), (18, 5), (20, 3)]:
            e = edge_dynamics(n, k)
            self.assertEqual(e["invariant_violations"], 0)
            # odd count only ever drops by 0 or 2
            self.assertLessEqual(set(e["odd_drop"]), {0, 2})


class TestCharacterisation(unittest.TestCase):
    def test_exact_for_k_at_least_3(self):
        for k, nmax in [(3, 30), (4, 24), (5, 20), (6, 16)]:
            for n in range(k, nmax + 1):
                self.assertEqual(census(n, k)["mismatch"], 0, (n, k))

    def test_k2_breaks_at_n17(self):
        for n in range(2, 17):
            self.assertEqual(census(n, 2)["mismatch"], 0, n)
        c = census(17, 2)
        self.assertGreater(c["mismatch"], 0)
        # predicted feasible by both obstructions, actually infeasible
        self.assertTrue(predicted_feasible((3, 14)))
        self.assertNotIn((3, 14), c["dist"])

    def test_universal_formula_matches_census(self):
        for k, nmax in [(3, 30), (4, 24), (5, 20), (6, 18)]:
            for n in range(k, nmax + 1):
                self.assertEqual(census(n, k)["all_feasible"],
                                 universal_formula(n, k), (n, k))

    def test_universal_examples(self):
        self.assertFalse(universal_formula(12, 3))
        self.assertTrue(universal_formula(16, 4))

    def test_obstruction_decomposition_consistent(self):
        c = obstruction_decomposition(14, 4)
        total = sum(c.values())
        self.assertEqual(total, len(list(compositions(14, 4))))
        # both obstructions satisfied <=> feasible (k >= 3)
        self.assertEqual(c.get((True, True, False), 0), 0)
        self.assertEqual(c.get((True, False, True), 0), 0)
        self.assertEqual(c.get((False, True, True), 0), 0)


class TestDistances(unittest.TestCase):
    def test_shortest_path_valid(self):
        dist = distances_to_fair(23, 4)
        for s in [(20, 1, 1, 1), (11, 5, 4, 3), (17, 2, 2, 2)]:
            path = shortest_path(s, dist)
            self.assertIsNotNone(path)
            self.assertEqual(len(path) - 1, dist[s])
            self.assertTrue(is_fair(path[-1]))
            for a, b in zip(path, path[1:]):
                self.assertIn(b, successors(a))

    def test_infeasible_has_no_path(self):
        dist = distances_to_fair(12, 3)
        self.assertIsNone(shortest_path((3, 3, 6), dist))

    def test_fair_distance_zero(self):
        dist = distances_to_fair(14, 4)
        self.assertEqual(dist[(4, 4, 3, 3)], 0)

    def test_traps_exist(self):
        t = trap_stats(16, 4)
        self.assertGreater(t["has_zero_move"], 0)
        self.assertGreater(t["has_infeasible_move"], 0)


class TestGreedy(unittest.TestCase):
    def test_l1(self):
        self.assertEqual(l1_to_fair((4, 4, 4)), 0)
        self.assertEqual(l1_to_fair((10, 1, 1)), 12)

    def test_greedy_sometimes_fails_on_feasible(self):
        dist = distances_to_fair(23, 3)
        feas = [s for s in compositions(23, 3) if s in dist]
        fails = [s for s in feas if not greedy(s)[0]]
        self.assertGreater(len(fails), 0)
        self.assertLess(len(fails), len(feas))

    def test_greedy_never_beats_optimal(self):
        dist = distances_to_fair(20, 4)
        for s in compositions(20, 4):
            ok, steps, end = greedy(s)
            if ok:
                self.assertIn(s, dist)
                self.assertGreaterEqual(steps, dist[s])
                self.assertTrue(is_fair(end))

    def test_anneal_large(self):
        rng = random.Random(7)
        s = random_feasible_state(1000, 10, rng, reverse_steps=300)
        self.assertTrue(predicted_feasible(s))
        self.assertTrue(all(x >= 1 for x in s))
        ok, _ = anneal(s, rng, max_steps=5000, restarts=10)
        self.assertTrue(ok)

    def test_random_feasible_always_predicted(self):
        rng = random.Random(11)
        for n, k in [(100, 7), (999, 13), (10000, 20)]:
            for _ in range(20):
                s = random_feasible_state(n, k, rng, reverse_steps=500)
                self.assertEqual(sum(s), n)
                self.assertTrue(predicted_feasible(s))


if __name__ == "__main__":
    unittest.main()
