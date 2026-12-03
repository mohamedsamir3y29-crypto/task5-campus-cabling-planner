import contextlib
import io
import itertools
import os
import random
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from cabling import (Network, NetworkError, UnionFind, kruskal, parse_network, prim,  # noqa: E402
                     random_network)
import main as cli  # noqa: E402

with open(os.path.join(ROOT, "examples", "campus.txt"), encoding="utf-8") as f:
    CAMPUS = parse_network(f.read())

LECTURE_MST = {frozenset("BC"), frozenset("DE"), frozenset("AC"), frozenset("EF"), frozenset("CD")}


def edge_set(plan):
    return {frozenset((u, v)) for u, v, _ in plan.cables}


def is_spanning_tree(net, cables):
    uf = UnionFind(net.buildings)
    for u, v, _ in cables:
        if not uf.union(u, v):
            return False                  # a cycle
    return len(cables) == len(net.names) - 1 and uf.groups == 1


def brute_force_cost(net):
    """Cheapest spanning tree by trying every set of V-1 cables (only for tiny graphs)."""
    best = None
    for combo in itertools.combinations(net.cables, len(net.names) - 1):
        if is_spanning_tree(net, combo):
            cost = sum(c for _, _, c in combo)
            best = cost if best is None else min(best, cost)
    return best


class TestUnionFind(unittest.TestCase):
    def test_basic(self):
        uf = UnionFind("abcde")
        self.assertEqual(uf.groups, 5)
        self.assertTrue(uf.union("a", "b"))
        self.assertTrue(uf.union("c", "d"))
        self.assertFalse(uf.union("b", "a"))
        self.assertFalse(uf.connected("a", "c"))
        self.assertTrue(uf.union("b", "d"))
        self.assertTrue(uf.connected("a", "c"))
        self.assertEqual(uf.groups, 2)


class TestLectureExample(unittest.TestCase):
    def test_file_has_6_buildings_and_9_cables(self):
        self.assertEqual(len(CAMPUS.buildings), 6)
        self.assertEqual(len(CAMPUS.cables), 9)
        self.assertEqual(CAMPUS.total_cost(), 40)

    def test_kruskal_total_is_15_with_5_cables(self):
        plan = kruskal(CAMPUS)
        self.assertEqual(plan.total, 15)
        self.assertEqual(len(plan.cables), 5)
        self.assertEqual(edge_set(plan), LECTURE_MST)

    def test_kruskal_decisions_match_the_slide(self):
        got = [("%s-%s" % (s.cable[0], s.cable[1]), s.cable[2], s.decision) for s in kruskal(CAMPUS).steps]
        self.assertEqual(got, [("B-C", 2, "take"), ("D-E", 2, "take"), ("A-C", 3, "take"),
                               ("E-F", 3, "take"), ("A-B", 4, "skip"), ("C-D", 5, "take")])

    def test_kruskal_examines_6_of_9_cables(self):
        self.assertEqual(kruskal(CAMPUS).examined, 6)

    def test_prim_from_A_matches_the_slides(self):
        plan = prim(CAMPUS, "A")
        self.assertEqual(plan.total, 15)
        self.assertEqual([c for _, _, c in plan.cables], [3, 2, 5, 2, 3])      # A-C, B-C, C-D, D-E, E-F
        self.assertEqual(edge_set(plan), LECTURE_MST)

    def test_prim_gives_the_same_cost_from_every_start(self):
        for b in CAMPUS.buildings:
            self.assertEqual(prim(CAMPUS, b).total, 15, b)


class TestCorrectness(unittest.TestCase):
    def test_matches_brute_force_on_small_random_networks(self):
        for seed in range(60):
            rng = random.Random(seed)
            v = rng.randint(2, 6)
            net = random_network(v, rng.randint(0, 5), seed=seed, max_cost=9)   # small costs create many ties
            best = brute_force_cost(net)
            self.assertEqual(kruskal(net).total, best, seed)
            self.assertEqual(prim(net).total, best, seed)

    def test_results_are_spanning_trees_and_agree_on_larger_networks(self):
        for seed in range(30):
            net = random_network(60, 120, seed=seed)
            k, p = kruskal(net), prim(net)
            self.assertTrue(is_spanning_tree(net, k.cables), seed)
            self.assertTrue(is_spanning_tree(net, p.cables), seed)
            self.assertEqual(k.total, p.total, seed)
            self.assertLessEqual(k.total, net.total_cost())

    def test_single_building_needs_no_cables(self):
        net = parse_network("building A\n")
        self.assertEqual(kruskal(net).total, 0)
        self.assertEqual(prim(net).cables, [])

    def test_parallel_cables_choose_the_cheaper(self):
        net = parse_network("cable A B 9\ncable A B 4\n")
        self.assertEqual(kruskal(net).total, 4)
        self.assertEqual(prim(net).total, 4)


class TestErrors(unittest.TestCase):
    def test_disconnected_network(self):
        net = parse_network("cable A B 1\ncable C D 1\n")
        for algo in (kruskal, prim):
            with self.assertRaises(NetworkError):
                algo(net)

    def test_bad_input(self):
        for bad in ("cable A A 3\n", "cable A B -2\n", "cable A B\n", "wire A B 3\n", "# nothing\n", "cable A B x\n"):
            with self.assertRaises(NetworkError, msg=bad):
                parse_network(bad)

    def test_unknown_start(self):
        with self.assertRaises(NetworkError):
            prim(CAMPUS, "Z")


class TestCLI(unittest.TestCase):
    def run_cli(self, argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = cli.main(argv)
        return code, buf.getvalue()

    def test_plan_prints_total(self):
        code, out = self.run_cli(["plan", os.path.join(ROOT, "examples", "campus.txt"), "--algo", "kruskal"])
        self.assertEqual(code, 0)
        self.assertIn("total cost 15", out)
        self.assertIn("Saved by the plan: 25", out)

    def test_generated_file_can_be_planned(self):
        code, text = self.run_cli(["generate", "--buildings", "15", "--extra", "10", "--seed", "2"])
        self.assertEqual(code, 0)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "n.txt")
            with open(path, "w") as f:
                f.write(text)
            code, out = self.run_cli(["plan", path])
            self.assertEqual(code, 0)
            self.assertIn("Kruskal plan: 14 cables", out)

    def test_missing_file(self):
        self.assertEqual(cli.main(["plan", "does-not-exist.txt"]), 1)


if __name__ == "__main__":
    unittest.main()
