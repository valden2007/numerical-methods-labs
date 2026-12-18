"""Запуск обоих методов лабораторной работы №3 и сводная таблица."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.config import get_k
from labs.lab3_slae import seidel, simple_iteration


def run_all(k: int, eps: float = 1e-5) -> list[dict]:
    return [simple_iteration.solve(k, eps), seidel.solve(k, eps)]


def main() -> None:
    parser = argparse.ArgumentParser(description="Методы решения СЛАУ")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    k = get_k(args.k)
    print(f"Лабораторная работа №3, вариант k = {k}, eps = 1e-5")
    for res in run_all(k):
        print(f"{res['method']}: x = ({res['x'][0]:.8f}; {res['x'][1]:.8f}; {res['x'][2]:.8f}), "
              f"итераций = {res['iterations']}, невязка = {max(abs(r) for r in res['residual']):.2e}")


if __name__ == "__main__":
    main()
