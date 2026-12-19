"""Лабораторная работа №5. Численное интегрирование.

Вариант выбирается по остатку от деления k на 3:
    k % 3 == 1: ∫_0^2 (x^3 + kx + 1) dx,              точное значение 6 + 2k
    k % 3 == 2: ∫_0^{pi/2} (sin x + 0.2k x) dx,        точное значение 1 + 0.2k*pi^2/8
    k % 3 == 0: ∫_1^3 (e^{0.5x} + k/x) dx,             точное значение 2(e^{1.5}-e^{0.5}) + k ln 3

Формулы: составная трапеция (n шагов), составная Симпсона (n чётное),
квадратура Гаусса—Лежандра с n узлами.

Запуск:
    python labs/lab5_integration/integration.py --k 1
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


def get_case(k: int) -> dict:
    r = k % 3
    if r == 1:
        f = lambda x: x ** 3 + k * x + 1.0
        return {
            "case": 1, "a": 0.0, "b": 2.0, "f": f,
            "expr": "x^3 + kx + 1",
            "interval": "[0; 2]",
            "exact": 6.0 + 2.0 * k,
            "exact_expr": "6 + 2k",
        }
    if r == 2:
        f = lambda x: math.sin(x) + 0.2 * k * x
        return {
            "case": 2, "a": 0.0, "b": math.pi / 2.0, "f": f,
            "expr": "sin x + 0.2kx",
            "interval": "[0; π/2]",
            "exact": 1.0 + 0.2 * k * math.pi ** 2 / 8.0,
            "exact_expr": "1 + 0.2k·π²/8",
        }
    f = lambda x: math.exp(0.5 * x) + k / x
    return {
        "case": 0, "a": 1.0, "b": 3.0, "f": f,
        "expr": "e^(0.5x) + k/x",
        "interval": "[1; 3]",
        "exact": 2.0 * (math.exp(1.5) - math.exp(0.5)) + k * math.log(3.0),
        "exact_expr": "2(e^1.5 - e^0.5) + k·ln 3",
    }


def trapezoid(f, a: float, b: float, n: int) -> float:
    h = (b - a) / n
    s = 0.5 * (f(a) + f(b))
    for i in range(1, n):
        s += f(a + i * h)
    return h * s


def simpson(f, a: float, b: float, n: int) -> float:
    if n % 2 != 0:
        raise ValueError("Для составной формулы Симпсона число шагов n должно быть чётным.")
    h = (b - a) / n
    s_odd = 0.0
    s_even = 0.0
    for i in range(1, n, 2):
        s_odd += f(a + i * h)
    for i in range(2, n, 2):
        s_even += f(a + i * h)
    return h / 3.0 * (f(a) + f(b) + 4.0 * s_odd + 2.0 * s_even)


def gauss_legendre(f, a: float, b: float, n: int) -> dict:
    """Квадратура Гаусса—Лежандра с n узлами на [a, b]."""
    import numpy as np

    t, A = np.polynomial.legendre.leggauss(n)
    mid = 0.5 * (a + b)
    half = 0.5 * (b - a)
    xs = [mid + half * float(ti) for ti in t]
    terms = [float(A[i]) * f(xs[i]) for i in range(n)]
    value = half * sum(terms)
    return {
        "value": value,
        "nodes_t": [float(v) for v in t],
        "weights": [float(v) for v in A],
        "nodes_x": xs,
        "terms": terms,
    }


def solve(k: int, n_trap: int = 10, n_simp: int = 10, n_gauss: int = 4,
          convergence: bool = True) -> dict:
    c = get_case(k)
    f, a, b, exact = c["f"], c["a"], c["b"], c["exact"]

    tr = trapezoid(f, a, b, n_trap)
    sp = simpson(f, a, b, n_simp)
    ga = gauss_legendre(f, a, b, n_gauss)

    # Таблица значений в узлах для основной сетки трапеций/Симпсона
    n_nodes = max(n_trap, n_simp)
    h = (b - a) / n_nodes
    node_table = []
    for i in range(n_nodes + 1):
        xi = a + i * h
        coeff = "—"
        if i == 0 or i == n_nodes:
            coeff = "1 (край)"
        elif i % 2 == 1:
            coeff = "4 (нечёт.)"
        else:
            coeff = "2 (чётн.)"
        node_table.append({"i": i, "x": xi, "f": f(xi), "simpson_coeff": coeff})

    conv = {}
    if convergence:
        conv = {
            "trapezoid": [(n, trapezoid(f, a, b, n)) for n in (2, 4, 8, 16, 32)],
            "simpson": [(n, simpson(f, a, b, n)) for n in (2, 4, 8, 16, 32)],
            "gauss": [(n, gauss_legendre(f, a, b, n)["value"]) for n in (2, 3, 4, 5, 6)],
        }

    def pack(val, n):
        return {
            "value": val,
            "n": n,
            "abs_error": abs(val - exact),
            "rel_error": abs(val - exact) / abs(exact) if exact != 0 else abs(val - exact),
        }

    return {
        "k": k, "case": c,
        "trapezoid": pack(tr, n_trap),
        "simpson": pack(sp, n_simp),
        "gauss": pack(ga["value"], n_gauss),
        "gauss_details": ga,
        "node_table": node_table,
        "convergence": conv,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Численное интегрирование")
    parser.add_argument("--k", type=int, default=None)
    args = parser.parse_args()
    k = get_k(args.k)
    res = solve(k)
    c = res["case"]
    print(f"Лабораторная работа №5, k = {k}")
    print(f"Интеграл: ∫_{c['interval']} ({c['expr']}) dx")
    print(f"Точное значение: {c['exact_expr']} = {c['exact']:.10f}")
    print("\nОсновные результаты:")
    print(f"  Трапеции (n={res['trapezoid']['n']}): {res['trapezoid']['value']:.10f}, погрешность {res['trapezoid']['abs_error']:.3e}")
    print(f"  Симпсон  (n={res['simpson']['n']}): {res['simpson']['value']:.10f}, погрешность {res['simpson']['abs_error']:.3e}")
    print(f"  Гаусс    (n={res['gauss']['n']}): {res['gauss']['value']:.10f}, погрешность {res['gauss']['abs_error']:.3e}")
    print("\nСходимость:")
    for name, label in [("trapezoid", "Трапеции"), ("simpson", "Симпсон"), ("gauss", "Гаусс")]:
        print(f"  {label}:")
        for n, v in res["convergence"][name]:
            print(f"    n={n:<2}: I={v:.8f}, |err|={abs(v - c['exact']):.2e}")
    print("\nУзлы и веса Гаусса:")
    for ti, Ai, xi in zip(res["gauss_details"]["nodes_t"], res["gauss_details"]["weights"], res["gauss_details"]["nodes_x"]):
        print(f"  t={ti:+.10f}, A={Ai:.10f}, x={xi:.10f}")


if __name__ == "__main__":
    main()
