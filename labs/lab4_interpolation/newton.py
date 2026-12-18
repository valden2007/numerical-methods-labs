"""Интерполяционный многочлен Ньютона через разделённые разности.

Запуск:
    python labs/lab4_interpolation/newton.py --k 1
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.config import get_k
from labs.lab4_interpolation.task_data import get_table, get_xstar


def divided_difference_table(x_nodes: list[float], y_nodes: list[float]) -> list[list[float]]:
    """Таблица разделённых разностей: table[i][j] = f[x_i, ..., x_{i+j}]."""
    n = len(x_nodes)
    table = [[0.0] * n for _ in range(n)]
    for i in range(n):
        table[i][0] = y_nodes[i]
    for j in range(1, n):
        for i in range(n - j):
            table[i][j] = (table[i + 1][j - 1] - table[i][j - 1]) / (x_nodes[i + j] - x_nodes[i])
    return table


def newton_solve(x_nodes: list[float], y_nodes: list[float], x: float) -> dict:
    n = len(x_nodes)
    table = divided_difference_table(x_nodes, y_nodes)
    coeffs = [table[0][j] for j in range(n)]
    # Схема Горнера для формы Ньютона
    value = coeffs[-1]
    for j in range(n - 2, -1, -1):
        value = value * (x - x_nodes[j]) + coeffs[j]
    # Слагаемые в явном виде
    terms = [coeffs[0]]
    prod = 1.0
    for m in range(1, n):
        prod *= (x - x_nodes[m - 1])
        terms.append(coeffs[m] * prod)
    return {
        "value": value,
        "coefficients": coeffs,
        "table": table,
        "terms": terms,
        "x_nodes": x_nodes,
        "y_nodes": y_nodes,
        "x": x,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Многочлен Ньютона")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    k = get_k(args.k)
    xs, ys = get_table(k)
    xstar = get_xstar(k)
    res = newton_solve(xs, ys, xstar)
    print(f"Многочлен Ньютона, k = {k}")
    print(f"Узлы x: {xs}")
    print(f"Значения y: {ys}")
    print(f"x* = {xstar}")
    print("Таблица разделённых разностей:")
    n = len(xs)
    for i in range(n):
        print("  " + " ".join(f"{res['table'][i][j]:12.6f}" if j < n - i else " " * 12 for j in range(n)))
    print("Коэффициенты f[x0,...,xm]: " + ", ".join(f"{v:.10f}" for v in res["coefficients"]))
    print(f"P_n(x*) = {res['value']:.10f}")


if __name__ == "__main__":
    main()
