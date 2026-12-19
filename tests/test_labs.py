"""Быстрые проверки корректности расчётов лабораторных работ №2–№5."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from labs.lab2_root_finding import bisection, chord, newton, simple_iteration
from labs.lab3_slae import seidel, simple_iteration as jacobi
from labs.lab4_interpolation.run_all import run_lab4
from labs.lab5_integration import integration


class TestLab2(unittest.TestCase):
    def test_methods(self):
        for k in (1, 10):
            eps = 1e-6
            ref = newton.solve(k, 1e-14, 100)["root"]
            results = [
                bisection.solve(k, eps), simple_iteration.solve(k, eps),
                chord.solve(k, eps), newton.solve(k, eps),
            ]
            for r in results:
                self.assertLess(abs(r["root"] - ref), 1e-5, r["method"])
                self.assertGreater(r["iterations"], 0)
            self.assertEqual(results[0]["iterations"], 20)  # n > log2(1e6) ≈ 19.93
            self.assertLess(results[3]["iterations"], results[1]["iterations"])


class TestLab3(unittest.TestCase):
    def test_convergence(self):
        for k in (1, 2, 3, 7, 10):
            jac = jacobi.solve(k)
            seid = seidel.solve(k)
            self.assertLess(max(abs(v) for v in jac["residual"]), 1e-4)
            self.assertLess(max(abs(v) for v in seid["residual"]), 1e-5)
            self.assertLess(seid["iterations"], jac["iterations"])


class TestLab4(unittest.TestCase):
    def test_lagrange_newton_and_test_case(self):
        for k in (1, 3, 10):
            res = run_lab4(k)
            self.assertAlmostEqual(res["lagrange"]["value"], res["newton"]["value"], places=12)
            self.assertLess(res["difference"], 1e-12)
        res = run_lab4(1)
        self.assertAlmostEqual(res["test"]["lagrange"]["value"], 1.75, places=12)
        self.assertAlmostEqual(res["test"]["newton"]["value"], 1.75, places=12)


class TestLab5(unittest.TestCase):
    def test_variants(self):
        r1 = integration.solve(1)
        self.assertAlmostEqual(r1["trapezoid"]["value"], 8.04, places=10)
        self.assertAlmostEqual(r1["simpson"]["value"], 8.0, places=12)
        self.assertAlmostEqual(r1["gauss"]["value"], 8.0, places=12)
        r10 = integration.solve(10)
        self.assertAlmostEqual(r10["trapezoid"]["value"], 26.04, places=10)
        self.assertAlmostEqual(r10["simpson"]["value"], 26.0, places=12)
        self.assertAlmostEqual(r10["gauss"]["value"], 26.0, places=12)
        for k in (2, 3, 4, 5, 6):
            r = integration.solve(k, convergence=False)
            self.assertLess(r["trapezoid"]["abs_error"], 5e-2, k)
            self.assertLess(r["simpson"]["abs_error"], 1e-3, k)
            self.assertLess(r["gauss"]["abs_error"], 1e-3, k)


if __name__ == "__main__":
    unittest.main(verbosity=2)
