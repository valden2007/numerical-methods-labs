"""Лабораторная работа №6. Численное решение ОДУ и систем ОДУ.

Задание 1 (h = 0.1, x ∈ [0; 0.2]):
    k нечётное: y' = y + kx,      y(0) = 1,  y(x) = (1+k)e^x - kx - k
    k чётное:   y' = -y + 0.5kx,  y(0) = 2,  y(x) = (2+0.5k)e^{-x} + 0.5k(x-1)
Методы: базовый Эйлер, уточнённый Эйлер (Эйлера—Коши с пересчётом), RK4.
Задание 2 (один шаг h = 0.1, x0 = 0 → x1 = 0.1):
    y' = z + 0.1kx,  z' = -y + k,  y(0) = 1, z(0) = 0 — классический RK4.

Запуск:
    python labs/lab6_ode/ode.py --k 1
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


def is_odd(k: int) -> bool:
    return k % 2 != 0


def make_equation(k: int) -> dict:
    if is_odd(k):
        f = lambda x, y: y + k * x
        exact = lambda x: (1.0 + k) * math.exp(x) - k * x - k
        return {
            "parity": "нечётное",
            "f": f, "exact": exact, "y0": 1.0,
            "equation": f"y' = y + {k}x",
            "exact_expr": f"y(x) = {1 + k}e^x - {k}x - {k}",
        }
    f = lambda x, y: -y + 0.5 * k * x
    exact = lambda x: (2.0 + 0.5 * k) * math.exp(-x) + 0.5 * k * (x - 1.0)
    return {
        "parity": "чётное",
        "f": f, "exact": exact, "y0": 2.0,
        "equation": f"y' = -y + {0.5 * k:g}x",
        "exact_expr": f"y(x) = {2 + 0.5 * k:g}e^(-x) + {0.5 * k:g}(x - 1)",
    }


def euler_basic(k: int, h: float = 0.1, x_end: float = 0.2) -> dict:
    eq = make_equation(k)
    f, exact, y0 = eq["f"], eq["exact"], eq["y0"]
    n_steps = round(x_end / h)
    steps = []
    x, y = 0.0, y0
    ys = [y]
    for i in range(n_steps):
        fi = f(x, y)
        y_next = y + h * fi
        x_next = x + h
        steps.append({
            "i": i + 1, "x": x, "y": y, "f": fi, "y_next": y_next,
            "x_next": x_next, "exact_next": exact(x_next),
        })
        x, y = x_next, y_next
        ys.append(y)
    xs = [0.0 + i * h for i in range(n_steps + 1)]
    return {"eq": eq, "xs": xs, "ys": ys, "steps": steps,
            "exact_values": [exact(x) for x in xs]}


def euler_improved(k: int, h: float = 0.1, x_end: float = 0.2) -> dict:
    eq = make_equation(k)
    f, exact, y0 = eq["f"], eq["exact"], eq["y0"]
    n_steps = round(x_end / h)
    steps = []
    x, y = 0.0, y0
    ys = [y]
    for i in range(n_steps):
        f1 = f(x, y)
        y_tilde = y + h * f1
        x_next = x + h
        f2 = f(x_next, y_tilde)
        y_next = y + 0.5 * h * (f1 + f2)
        steps.append({
            "i": i + 1, "x": x, "y": y, "f1": f1, "y_tilde": y_tilde,
            "x_next": x_next, "f2": f2, "y_next": y_next,
            "exact_next": exact(x_next),
        })
        x, y = x_next, y_next
        ys.append(y)
    xs = [0.0 + i * h for i in range(n_steps + 1)]
    return {"eq": eq, "xs": xs, "ys": ys, "steps": steps,
            "exact_values": [exact(x) for x in xs]}


def rk4_single_step(f, x: float, y: float, h: float) -> dict:
    k1 = f(x, y)
    k2 = f(x + h / 2.0, y + h * k1 / 2.0)
    k3 = f(x + h / 2.0, y + h * k2 / 2.0)
    k4 = f(x + h, y + h * k3)
    y_next = y + h / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    return {
        "x": x, "y": y, "h": h,
        "k1": k1, "k2": k2, "k3": k3, "k4": k4,
        "stage2": (x + h / 2.0, y + h * k1 / 2.0),
        "stage3": (x + h / 2.0, y + h * k2 / 2.0),
        "stage4": (x + h, y + h * k3),
        "y_next": y_next,
    }


def rk4(k: int, h: float = 0.1, x_end: float = 0.2) -> dict:
    eq = make_equation(k)
    f, exact, y0 = eq["f"], eq["exact"], eq["y0"]
    n_steps = round(x_end / h)
    steps = []
    x, y = 0.0, y0
    ys = [y]
    for i in range(n_steps):
        st = rk4_single_step(f, x, y, h)
        st["i"] = i + 1
        st["x_next"] = x + h
        st["exact_next"] = exact(x + h)
        steps.append(st)
        x, y = x + h, st["y_next"]
        ys.append(y)
    xs = [0.0 + i * h for i in range(n_steps + 1)]
    return {"eq": eq, "xs": xs, "ys": ys, "steps": steps,
            "exact_values": [exact(x) for x in xs]}


def system_rk4(k: int, h: float = 0.1) -> dict:
    f = lambda x, y, z: z + 0.1 * k * x
    g = lambda x, y, z: -y + k
    x0, y0, z0 = 0.0, 1.0, 0.0
    k1 = f(x0, y0, z0)
    l1 = g(x0, y0, z0)
    k2 = f(x0 + h / 2.0, y0 + h * k1 / 2.0, z0 + h * l1 / 2.0)
    l2 = g(x0 + h / 2.0, y0 + h * k1 / 2.0, z0 + h * l1 / 2.0)
    k3 = f(x0 + h / 2.0, y0 + h * k2 / 2.0, z0 + h * l2 / 2.0)
    l3 = g(x0 + h / 2.0, y0 + h * k2 / 2.0, z0 + h * l2 / 2.0)
    k4 = f(x0 + h, y0 + h * k3, z0 + h * l3)
    l4 = g(x0 + h, y0 + h * k3, z0 + h * l3)
    y1 = y0 + h / 6.0 * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
    z1 = z0 + h / 6.0 * (l1 + 2.0 * l2 + 2.0 * l3 + l4)
    return {
        "k": k, "h": h, "x0": x0, "y0": y0, "z0": z0,
        "k1": k1, "l1": l1, "k2": k2, "l2": l2,
        "k3": k3, "l3": l3, "k4": k4, "l4": l4,
        "y1": y1, "z1": z1,
        "stage2": (x0 + h / 2.0, y0 + h * k1 / 2.0, z0 + h * l1 / 2.0),
        "stage3": (x0 + h / 2.0, y0 + h * k2 / 2.0, z0 + h * l2 / 2.0),
        "stage4": (x0 + h, y0 + h * k3, z0 + h * l3),
    }


def solve(k: int, h: float = 0.1, x_end: float = 0.2) -> dict:
    return {
        "k": k, "h": h, "x_end": x_end,
        "basic": euler_basic(k, h, x_end),
        "improved": euler_improved(k, h, x_end),
        "rk4": rk4(k, h, x_end),
        "system": system_rk4(k, h),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Численное решение ОДУ")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    k = get_k(args.k)
    res = solve(k)
    eq = res["basic"]["eq"]
    print(f"Лабораторная работа №6, k = {k} ({eq['parity']})")
    print(f"Задание 1: {eq['equation']}, y(0) = {eq['y0']}; {eq['exact_expr']}")
    print("\nТаблица значений:")
    print(f"{'x':>5} {'Эйлер':>12} {'Уточн. Эйлер':>14} {'RK4':>12} {'Точное':>12}")
    for i in range(len(res["basic"]["xs"])):
        print(f"{res['basic']['xs'][i]:>5.1f} {res['basic']['ys'][i]:>12.8f} "
              f"{res['improved']['ys'][i]:>14.8f} {res['rk4']['ys'][i]:>12.8f} "
              f"{res['basic']['exact_values'][i]:>12.8f}")
    print("\nЗадание 2 (система, один шаг RK4):")
    s = res["system"]
    print(f"  k1={s['k1']:.8f}, l1={s['l1']:.8f}")
    print(f"  k2={s['k2']:.8f}, l2={s['l2']:.8f}")
    print(f"  k3={s['k3']:.8f}, l3={s['l3']:.8f}")
    print(f"  k4={s['k4']:.8f}, l4={s['l4']:.8f}")
    print(f"  y1={s['y1']:.8f}, z1={s['z1']:.8f}")


if __name__ == "__main__":
    main()
