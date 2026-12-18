"""Запуск всех четырёх методов лабораторной работы №2 и сводная таблица."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.config import get_k
from labs.lab2_root_finding import bisection, chord, newton, simple_iteration


def run_all(k: int, eps: float = 1e-6) -> list[dict]:
    return [
        bisection.solve(k, eps),
        simple_iteration.solve(k, eps),
        chord.solve(k, eps),
        newton.solve(k, eps),
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Все методы уточнения корней")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    k = get_k(args.k)
    print(f"Лабораторная работа №2, вариант k = {k}, eps = 1e-6")
    print(f"{'Метод':<26}{'Корень x*':>16}{'Итераций':>12}{'f(x*)':>14}")
    print("-" * 70)
    for res in run_all(k):
        print(f"{res['method']:<26}{res['root']:>16.10f}{res['iterations']:>12d}{res['f_root']:>14.3e}")


if __name__ == "__main__":
    main()
