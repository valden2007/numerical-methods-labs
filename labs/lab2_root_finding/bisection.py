"""Метод половинного деления (бисекции).

Уравнение: f(x) = e^x + 2x - (4 + 0.15k) = 0, отрезок [0.5; 2.5].
Критерий остановки: b - a < 2*eps.

Запуск:
    python labs/lab2_root_finding/bisection.py --k 1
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


def make_f(k: int):
    C = 4.0 + 0.15 * k
    return lambda x: math.exp(x) + 2.0 * x - C


def solve(k: int, eps: float = 1e-6, max_iter: int = 100000) -> dict:
    f = make_f(k)
    a, b = 0.5, 2.5
    if f(a) * f(b) > 0:
        raise ValueError("На концах отрезка функция имеет одинаковые знаки.")
    history = []
    n = 0
    root = None
    while b - a >= 2.0 * eps and n < max_iter:
        c = (a + b) / 2.0
        fc = f(c)
        n += 1
        history.append({"n": n, "a": a, "b": b, "c": c, "fc": fc, "length": b - a})
        if fc == 0.0:
            a = b = c
            root = c
            break
        if f(a) * fc < 0:
            b = c
        else:
            a = c
    if root is None:
        root = (a + b) / 2.0
    return {
        "method": "Бисекция",
        "root": root,
        "iterations": n,
        "history": history,
        "final_interval": [a, b],
        "eps": eps,
        "k": k,
        "f_root": f(root),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Метод бисекции")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    res = solve(get_k(args.k))
    print(f"Метод половинного деления, k = {res['k']}")
    print(f"Найденный корень: x* = {res['root']:.10f}")
    print(f"Количество итераций: {res['iterations']}")
    print(f"f(x*) = {make_f(res['k'])(res['root']):.3e}")


if __name__ == "__main__":
    main()
