"""Быстрые проверки корректности расчётов всех лабораторных работ."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from labs.lab1_errors import lab1
from labs.lab2_root_finding import bisection, chord, newton, simple_iteration
from labs.lab3_slae import seidel, simple_iteration as jacobi
from labs.lab4_interpolation.run_all import run_lab4
from labs.lab5_integration import integration
from labs.lab6_ode import ode


class TestLab1(unittest.TestCase):
    def test_k1(self):
        res = lab1.solve(1)
        t2, t3, t4, t5 = res["task2"], res["task3"], res["task4"], res["task5"]
        self.assertEqual(str(t2["A"]), "19.0")
        self.assertEqual(str(t2["B"]), "0.1")
        self.assertEqual(int(t2["C"]), 4)
        self.assertAlmostEqual(float(t3["dS_approx"]), 10.4, places=10)
        self.assertAlmostEqual(float(t3["dS_strict"]), 10.48, places=10)
        self.assertAlmostEqual(float(t3["true_Smax"]), 220.48, places=10)
        self.assertEqual(t4["dV_rounded"], 4.6)
        self.assertEqual(str(t4["V_rounded"]), "65.3")
        self.assertAlmostEqual(float(t5["sum"][0]), 6.0)
        self.assertAlmostEqual(float(t5["quot"][1]), 13.0 / 3.0, places=10)


class TestLab2(unittest.TestCase):
    def test_methods(self):
        k = 1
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
        for k in (1, 2, 3, 7):
            jac = jacobi.solve(k)
            seid = seidel.solve(k)
            self.assertLess(max(abs(v) for v in jac["residual"]), 1e-4)
            self.assertLess(max(abs(v) for v in seid["residual"]), 1e-5)
            self.assertLess(seid["iterations"], jac["iterations"])


class TestLab4(unittest.TestCase):
    def test_lagrange_newton_and_test_case(self):
        res = run_lab4(1)
        self.assertAlmostEqual(res["lagrange"]["value"], res["newton"]["value"], places=12)
        self.assertLess(res["difference"], 1e-12)
        self.assertAlmostEqual(res["test"]["lagrange"]["value"], 1.75, places=12)
        self.assertAlmostEqual(res["test"]["newton"]["value"], 1.75, places=12)
        # Для k=3 (k mod 3 == 0) тоже проверяем совпадение методов
        res3 = run_lab4(3)
        self.assertLess(res3["difference"], 1e-12)


class TestLab5(unittest.TestCase):
    def test_variants(self):
        r1 = integration.solve(1)
        self.assertAlmostEqual(r1["trapezoid"]["value"], 8.04, places=10)
        self.assertAlmostEqual(r1["simpson"]["value"], 8.0, places=12)
        self.assertAlmostEqual(r1["gauss"]["value"], 8.0, places=12)
        for k in (2, 3, 4, 5, 6):
            r = integration.solve(k, convergence=False)
            self.assertLess(r["trapezoid"]["abs_error"], 5e-2, k)
            self.assertLess(r["simpson"]["abs_error"], 1e-3, k)
            self.assertLess(r["gauss"]["abs_error"], 1e-3, k)


class TestLab6(unittest.TestCase):
    def test_ode(self):
        for k in (1, 2, 3, 4):
            res = ode.solve(k)
            exact2 = res["basic"]["exact_values"][2]
            self.assertAlmostEqual(res["rk4"]["ys"][2], exact2, delta=1e-5)
            self.assertLess(abs(res["rk4"]["ys"][2] - exact2),
                            abs(res["improved"]["ys"][2] - exact2))
            self.assertLess(abs(res["improved"]["ys"][2] - exact2),
                            abs(res["basic"]["ys"][2] - exact2))
        s1 = ode.solve(1)["system"]
        self.assertAlmostEqual(s1["k1"], 0.0, places=12)
        self.assertAlmostEqual(s1["l1"], 0.0, places=12)
        self.assertAlmostEqual(s1["y1"], 1.0004995833, places=9)
        self.assertAlmostEqual(s1["z1"], -0.0000166667, places=9)


if __name__ == "__main__":
    unittest.main(verbosity=2)
