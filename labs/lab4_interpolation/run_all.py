"""Лабораторная работа №4: Лагранж и Ньютон, проверка и сравнение."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.config import get_k
from labs.lab4_interpolation.lagrange import lagrange_solve
from labs.lab4_interpolation.newton import newton_solve
from labs.lab4_interpolation.task_data import get_table, get_xstar, test_data


def run_lab4(k: int) -> dict:
    xs, ys = get_table(k)
    xstar = get_xstar(k)
    lag = lagrange_solve(xs, ys, xstar)
    newt = newton_solve(xs, ys, xstar)
    tx, ty, txstar = test_data()
    test_lag = lagrange_solve(tx, ty, txstar)
    test_newt = newton_solve(tx, ty, txstar)
    return {
        "k": k, "nodes_x": xs, "nodes_y": ys, "xstar": xstar,
        "lagrange": lag, "newton": newt,
        "test": {
            "x": tx, "y": ty, "xstar": txstar,
            "lagrange": test_lag, "newton": test_newt,
        },
        "difference": abs(lag["value"] - newt["value"]),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Интерполирование: Лагранж и Ньютон")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    k = get_k(args.k)
    res = run_lab4(k)
    print(f"Лабораторная работа №4, k = {k}")
    print(f"Узлы x: {res['nodes_x']}")
    print(f"Значения y: {res['nodes_y']}")
    print(f"x* = {res['xstar']}")
    print(f"L_n(x*) = {res['lagrange']['value']:.10f}")
    print(f"P_n(x*) = {res['newton']['value']:.10f}")
    print(f"|L_n(x*) - P_n(x*)| = {res['difference']:.3e}")
    print("\nПроверка на тестовом наборе x=[0,1,2], y=[1,3,7], x*=0.5:")
    print(f"  Лагранж: {res['test']['lagrange']['value']:.10f}")
    print(f"  Ньютон:  {res['test']['newton']['value']:.10f}")
    print("  Ожидается 1.75")


if __name__ == "__main__":
    main()
