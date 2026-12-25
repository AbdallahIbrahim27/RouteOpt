"""Tests for the generators and for the command-line interface (needs a finished build)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "generators"))
import instance_utils as iu  # noqa: E402

EXE = ROOT / "build" / ("routeopt.exe" if os.name == "nt" else "routeopt")


def cli(text, *args):
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "x.txt"
        path.write_text(text)
        p = subprocess.run([str(EXE), "--input", str(path), "--json", *args], capture_output=True, text=True)
    return p.returncode, json.loads(p.stdout) if p.stdout else p.stderr


class Generators(unittest.TestCase):
    def test_same_seed_same_instance_and_new_index_new_instance(self):
        for family in ("uniform", "clustered", "grid", "nonmetric"):
            a, b, c = (iu.make(1, family, 12, i)[1] for i in (0, 0, 1))
            self.assertTrue((a == b).all())
            self.assertFalse((a == c).all())

    def test_metric_status_of_each_family(self):
        for i in range(5):
            for family in iu.METRIC:
                self.assertTrue(iu.is_metric(iu.make(1, family, 25, i)[1]))
            self.assertFalse(iu.is_metric(iu.make(1, "nonmetric", 8, i)[1]))
            self.assertFalse(iu.is_metric(iu.make(1, "adversarial", 8, i, 3)[1]))

    def test_adversarial_changes_only_M(self):
        a, b = iu.make(1, "adversarial", 9, 0, 5)[1], iu.make(1, "adversarial", 9, 0, 50)[1]
        self.assertTrue(((a == b) | ((a == 5) & (b == 50))).all())

    def test_verify_rejects_mislabelled_input(self):
        with self.assertRaises(ValueError):
            iu.verify("nonmetric", iu.make(1, "uniform", 8, 0)[1])


class CommandLine(unittest.TestCase):
    def test_all_algorithms_on_one_instance(self):
        code, rows = cli(iu.to_text(iu.make(1, "uniform", 8, 0)[1], "t"), "--algorithm", "all")
        self.assertEqual(code, 0)
        self.assertEqual([r["status"] for r in rows], ["ok"] * 4)
        self.assertAlmostEqual(rows[0]["cost"], rows[1]["cost"], places=7)
        self.assertLessEqual(rows[2]["cost"], 2 * rows[0]["cost"])
        self.assertEqual([r["guarantee_applies"] for r in rows], [True, True, True, False])

    def test_adversarial_closed_form_and_no_guarantee(self):
        d = iu.make(1, "adversarial", 10, 0, 50)[1]
        code, r = cli(iu.to_text(d, "t"), "--algorithm", "mst-double-tree")
        self.assertEqual((code, r["tour"], r["guarantee_applies"]), (0, [*range(10), 0], False))
        self.assertAlmostEqual(r["cost"], d[0, 1] + d[9, 0] + 8 * 50)

    def test_single_city(self):
        code, rows = cli("1\n0\n", "--algorithm", "all")
        self.assertEqual((code, [r["cost"] for r in rows]), (0, [0, 0, 0, 0]))
        self.assertEqual(rows[0]["tour"], [0, 0])

    def test_invalid_unsupported_timeout_and_usage_codes(self):
        bad = ["2\n0 1\n", "2\n0 -1\n-1 0\n", "2\n0 nan\nnan 0\n", "2\n1 1\n1 0\n", "2\n0 1\n2 0\n", "2\n0 0\n0 0\n"]
        for text in bad:
            code, r = cli(text, "--algorithm", "held-karp")
            self.assertEqual((code, r["status"], r["cost"]), (3, "invalid_input", None))
        big = iu.to_text(iu.make(1, "uniform", 21, 0)[1], "t")
        self.assertEqual(cli(big, "--algorithm", "held-karp")[0], 4)
        slow = iu.to_text(iu.make(1, "uniform", 13, 0)[1], "t")
        code, r = cli(slow, "--algorithm", "brute-force", "--timeout-ms", "50")
        self.assertEqual((code, r["status"]), (5, "timeout"))
        self.assertEqual(cli("1\n0\n", "--algorithm", "magic")[0], 2)


if __name__ == "__main__":
    unittest.main()
