"""Метод хорд (с неподвижным левым концом a = 0.5).

Уравнение: f(x) = e^x + 2x - (4 + 0.15k) = 0.
Расчётная формула:
    x_{n+1} = x_n - f(x_n) / (f(x_n) - f(a)) * (x_n - a)
Неподвижный левый конец a = 0.5, стартовая точка x0 = 2.5.
Критерий остановки: |x_{n+1} - x_n| < eps.

Запуск:
    python labs/lab2_root_finding/chord.py --k 1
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
    a = 0.5
    fa = f(a)
    x = 2.5
    history = []
    n = 0
    for n in range(1, max_iter + 1):
        fx = f(x)
        denom = fx - fa
        if abs(denom) < 1e-15:
            raise ZeroDivisionError("Знаменатель в формуле хорд близок к нулю.")
        x_new = x - fx / denom * (x - a)
        diff = abs(x_new - x)
        history.append({"n": n, "x_prev": x, "x": x_new, "f_prev": fx, "diff": diff})
        x = x_new
        if diff < eps:
            break
    else:
        raise RuntimeError("Метод не сошёлся за max_iter итераций.")
    return {
        "method": "Хорды",
        "root": x,
        "iterations": n,
        "history": history,
        "eps": eps,
        "k": k,
        "a": a,
        "x0": 2.5,
        "f_root": f(x),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Метод хорд")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    res = solve(get_k(args.k))
    print(f"Метод хорд, k = {res['k']}")
    print(f"Найденный корень: x* = {res['root']:.10f}")
    print(f"Количество итераций: {res['iterations']}")
    print(f"f(x*) = {res['f_root']:.3e}")


if __name__ == "__main__":
    main()
