"""Метод касательных (Ньютона).

Уравнение: f(x) = e^x + 2x - (4 + 0.15k) = 0.
Расчётная формула:
    x_{n+1} = x_n - f(x_n) / f'(x_n),  f'(x) = e^x + 2.
Стартовая точка x0 = 2.5.
Критерий остановки: |x_{n+1} - x_n| < eps.

Запуск:
    python labs/lab2_root_finding/newton.py --k 1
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


def make_df(k: int):
    return lambda x: math.exp(x) + 2.0


def solve(k: int, eps: float = 1e-6, max_iter: int = 100000) -> dict:
    f = make_f(k)
    df = make_df(k)
    x = 2.5
    history = []
    n = 0
    for n in range(1, max_iter + 1):
        fx = f(x)
        dfx = df(x)
        if abs(dfx) < 1e-15:
            raise ZeroDivisionError("Производная близка к нулю.")
        x_new = x - fx / dfx
        diff = abs(x_new - x)
        history.append({"n": n, "x_prev": x, "x": x_new, "f_prev": fx, "df_prev": dfx, "diff": diff})
        x = x_new
        if diff < eps:
            break
    else:
        raise RuntimeError("Метод не сошёлся за max_iter итераций.")
    return {
        "method": "Касательные (Ньютон)",
        "root": x,
        "iterations": n,
        "history": history,
        "eps": eps,
        "k": k,
        "x0": 2.5,
        "f_root": f(x),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Метод касательных (Ньютона)")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    res = solve(get_k(args.k))
    print(f"Метод касательных (Ньютона), k = {res['k']}")
    print(f"Найденный корень: x* = {res['root']:.10f}")
    print(f"Количество итераций: {res['iterations']}")
    print(f"f(x*) = {res['f_root']:.3e}")


if __name__ == "__main__":
    main()
