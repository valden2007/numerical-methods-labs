"""Лабораторная работа №3. Метод Зейделя для СЛАУ.

Система:
    10x1 +  x2 +  x3 = 12 + k
     2x1 + 10x2 +  x3 = 13 + 2k
     2x1 +  2x2 + 10x3 = 14 + 3k
Начальное приближение x(0) = (0; 0; 0), eps = 1e-5, maxiter = 1000.
Критерий остановки: max_i |x_i^(m) - x_i^(m-1)| < eps.

Запуск:
    python labs/lab3_slae/seidel.py --k 1
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.config import get_k


def solve(k: int, eps: float = 1e-5, max_iter: int = 1000) -> dict:
    x = [0.0, 0.0, 0.0]
    history = []
    converged = False
    it = 0
    for it in range(1, max_iter + 1):
        old = x.copy()
        # При вычислении x2 уже используется новое x1, а при вычислении x3 — новые x1 и x2.
        x[0] = ((12.0 + k) - x[1] - x[2]) / 10.0
        x[1] = ((13.0 + 2.0 * k) - 2.0 * x[0] - x[2]) / 10.0
        x[2] = ((14.0 + 3.0 * k) - 2.0 * x[0] - 2.0 * x[1]) / 10.0
        diff = max(abs(x[i] - old[i]) for i in range(3))
        history.append({"n": it, "x": x.copy(), "diff": diff})
        if diff < eps:
            converged = True
            break
    if not converged:
        raise RuntimeError("Метод не сошёлся за max_iter итераций.")
    A = [[10.0, 1.0, 1.0], [2.0, 10.0, 1.0], [2.0, 2.0, 10.0]]
    b = [12.0 + k, 13.0 + 2.0 * k, 14.0 + 3.0 * k]
    residual = [sum(A[i][j] * x[j] for j in range(3)) - b[i] for i in range(3)]
    return {
        "method": "Зейдель",
        "x": x,
        "iterations": it,
        "history": history,
        "eps": eps,
        "max_iter": max_iter,
        "k": k,
        "residual": residual,
        "converged": converged,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Метод Зейделя для СЛАУ")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    res = solve(get_k(args.k))
    print(f"Метод Зейделя, k = {res['k']}")
    print(f"x1 = {res['x'][0]:.10f}, x2 = {res['x'][1]:.10f}, x3 = {res['x'][2]:.10f}")
    print(f"Количество итераций: {res['iterations']}")
    print("Невязка: " + ", ".join(f"{r:.3e}" for r in res["residual"]))


if __name__ == "__main__":
    main()
