"""Интерполяционный многочлен Лагранжа.

Запуск:
    python labs/lab4_interpolation/lagrange.py --k 1
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.config import get_k
from labs.lab4_interpolation.task_data import get_table, get_xstar, test_data


def lagrange_solve(x_nodes: list[float], y_nodes: list[float], x: float) -> dict:
    n = len(x_nodes)
    basis = []
    for i in range(n):
        num = 1.0
        den = 1.0
        for j in range(n):
            if j == i:
                continue
            num *= (x - x_nodes[j])
            den *= (x_nodes[i] - x_nodes[j])
        basis.append(num / den)
    value = sum(y_nodes[i] * basis[i] for i in range(n))
    return {
        "value": value,
        "basis": basis,
        "terms": [y_nodes[i] * basis[i] for i in range(n)],
        "x_nodes": x_nodes,
        "y_nodes": y_nodes,
        "x": x,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Многочлен Лагранжа")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    k = get_k(args.k)
    xs, ys = get_table(k)
    xstar = get_xstar(k)
    res = lagrange_solve(xs, ys, xstar)
    print(f"Многочлен Лагранжа, k = {k}")
    print(f"Узлы x: {xs}")
    print(f"Значения y: {ys}")
    print(f"x* = {xstar}")
    print("Базисные многочлены l_i(x*): " + ", ".join(f"{v:.10f}" for v in res["basis"]))
    print(f"L_n(x*) = {res['value']:.10f}")

    # Проверка свойства базисных многочленов в узлах
    check = []
    for xk in xs:
        row = []
        for i in range(len(xs)):
            num = 1.0
            den = 1.0
            for j in range(len(xs)):
                if j == i:
                    continue
                num *= (xk - xs[j])
                den *= (xs[i] - xs[j])
            row.append(num / den)
        check.append(row)
    print("Матрица l_i(x_k) (должна быть единичной):")
    for row in check:
        print("  " + " ".join(f"{v:8.4f}" for v in row))


if __name__ == "__main__":
    main()
