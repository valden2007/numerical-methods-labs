"""Метод простой итерации (МПИ).

Уравнение: f(x) = e^x + 2x - (4 + 0.15k) = 0.
Итерационная формула: x_{n+1} = ln(4 + 0.15k - 2x_n), x0 = 1.0.
Критерий остановки: |x_{n+1} - x_n| < eps.

Запуск:
    python labs/lab2_root_finding/simple_iteration.py --k 1
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.config import get_k


def make_phi(k: int):
    C = 4.0 + 0.15 * k
    return lambda x: math.log(C - 2.0 * x)


def make_f(k: int):
    C = 4.0 + 0.15 * k
    return lambda x: math.exp(x) + 2.0 * x - C


def solve(k: int, eps: float = 1e-6, max_iter: int = 100000) -> dict:
    phi = make_phi(k)
    f = make_f(k)
    x = 1.0
    history = []
    n = 0
    for n in range(1, max_iter + 1):
        arg = 4.0 + 0.15 * k - 2.0 * x
        if arg <= 0.0:
            raise ValueError("Аргумент логарифма должен быть положительным.")
        x_new = phi(x)
        diff = abs(x_new - x)
        history.append({"n": n, "x_prev": x, "x": x_new, "diff": diff})
        x = x_new
        if diff < eps:
            break
    else:
        raise RuntimeError("Метод не сошёлся за max_iter итераций.")
    return {
        "method": "Простая итерация",
        "root": x,
        "iterations": n,
        "history": history,
        "eps": eps,
        "k": k,
        "f_root": f(x),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Метод простой итерации")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    res = solve(get_k(args.k))
    print(f"Метод простой итерации, k = {res['k']}")
    print(f"Найденный корень: x* = {res['root']:.10f}")
    print(f"Количество итераций: {res['iterations']}")
    print(f"f(x*) = {res['f_root']:.3e}")


if __name__ == "__main__":
    main()
