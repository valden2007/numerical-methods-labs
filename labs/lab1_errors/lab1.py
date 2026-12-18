"""Лабораторная работа №1. Вычисления с приближёнными числами.

Запуск:
    python labs/lab1_errors/lab1.py --k 1
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.config import get_k


def round_half_up(value, digits: int = 0):
    """Округление половины вверх (школьное правило)."""
    if isinstance(value, Decimal):
        d = value
    else:
        d = Decimal(str(value))
    quantum = Decimal("1").scaleb(-digits)
    return d.quantize(quantum, rounding=ROUND_HALF_UP)


def round_up_sig(value: float, sig: int = 2) -> tuple[float, int]:
    """Округлить модуль числа с избытком до sig значащих цифр.

    Возвращает (округлённое значение, число знаков после запятой).
    """
    x = abs(float(value))
    if x == 0:
        return 0.0, 0
    exp = math.floor(math.log10(x))
    step = 10.0 ** (exp - sig + 1)
    decimals = max(0, -(int(math.floor(math.log10(step)))))
    scaled = math.ceil(x / step - 1e-12)
    rounded = float(Decimal(str(scaled)) * Decimal(str(step)))
    rounded = round(rounded, decimals + 2)
    if decimals == 0:
        rounded = float(int(round(rounded)))
    return rounded, decimals


def solve(k: int) -> dict:
    """Выполнить все пять заданий лабораторной работы №1 для варианта k."""
    k_dec = Decimal(int(k))

    # --- Задание 1: значащие цифры и округление -------------------------
    task1 = {
        "significant_digits": [
            ("0.00520", 3, "5, 2, 0; ведущие нули не значащие"),
            ("4.30·10^3", 3, "4, 3, 0; множитель 10^3 показывает масштаб"),
            ("12.040", 5, "1, 2, 0, 4, 0; нули внутри и в конце дробной части значащие"),
            ("800", "неоднозначно: 1, 2 или 3", "без пояснения о точности обычно 1; если все три цифры верны — 3; явно: 8.00·10^2"),
        ],
        "rounding": [
            ("24.35", "24.4", "третья значащая цифра 3, следующая 5 → увеличиваем: 24.4"),
            ("24.45", "24.5", "24.45 → 24.5 (по школьному правилу округления половины вверх)"),
            ("0.07186", "0.0719", "первые три значащие цифры 7, 1, 8; следующая 6 → 0.0719"),
            ("135.5", "136", "три значащие цифры: 1, 3, 5; следующая 5 → 135.5 ≈ 136"),
        ],
    }

    # --- Задание 2: правила подсчёта цифр --------------------------------
    a = Decimal("15.6") + Decimal("0.1") * k_dec
    b = Decimal("3.25")
    c = Decimal("0.045")
    d = Decimal("15.54") + Decimal("0.1") * k_dec

    A_exact = a + b + c
    A = round_half_up(A_exact, 1)          # у a один знак после запятой
    diff_ad = a - d                         # всегда 0.06
    B_exact = diff_ad
    B = round_half_up(B_exact, 1)           # один десятичный знак, как у a
    C_exact = diff_ad * b / c               # 0.06 * 3.25 / 0.045 = 13/3
    # В промежуточном расчёте сохраняем (a-d)=0.06; в нём 1 значащая цифра,
    # поэтому в окончательном ответе C оставляем 1 значащую цифру.
    C = round_half_up(C_exact, 0)

    task2 = {
        "a": a, "b": b, "c": c, "d": d,
        "A_exact": A_exact, "A": A,
        "B_exact": B_exact, "B": B,
        "C_exact": C_exact, "C": C,
    }

    # --- Задание 3: площадь и отношение сторон ----------------------------
    x = Decimal("20.0") + k_dec
    y = Decimal("10.0")
    dx = Decimal("0.2")
    dy = Decimal("0.4")

    S = x * y
    R = x / y
    dS_approx = abs(y) * dx + abs(x) * dy
    dS_strict = dS_approx + dx * dy
    dR_approx = (abs(y) * dx + abs(x) * dy) / (y * y)

    xmax = x + dx
    ymin = y - dy
    ymax = y + dy
    true_Smax = xmax * ymax
    true_Rmax = xmax / ymin

    task3 = {
        "x": x, "y": y, "dx": dx, "dy": dy,
        "S": S, "R": R,
        "dS_approx": dS_approx, "dS_strict": dS_strict,
        "dR_approx": dR_approx,
        "S_upper_approx": S + dS_approx,
        "S_upper_strict": S + dS_strict,
        "R_upper": R + dR_approx,
        "xmax": xmax, "ymin": ymin, "ymax": ymax,
        "true_Smax": true_Smax, "true_Rmax": true_Rmax,
        "S_diff_approx": true_Smax - (S + dS_approx),
        "S_diff_strict": true_Smax - (S + dS_strict),
        "R_diff": true_Rmax - (R + dR_approx),
        "R_true_error": true_Rmax - R,
        "dR_strict_exact": true_Rmax - R,
    }

    # --- Задание 4: объём цилиндра ----------------------------------------
    r = 2.0
    dr = 0.05
    h = 5.0 + 0.2 * float(k)
    dh = 0.1
    pi = 3.14
    dpi = 0.002

    V = pi * r * r * h
    delta_pi = dpi / pi
    delta_r = 2.0 * dr / r
    delta_h = dh / h
    delta = delta_pi + delta_r + delta_h
    delta_percent = delta * 100.0
    dV = V * delta

    # Предельные вклады через частные производные (для проверки):
    dV_terms = {
        "pi": (r * r * h) * dpi,
        "r": (2.0 * pi * r * h) * dr,
        "h": (pi * r * r) * dh,
    }

    dV_rounded, decimals = round_up_sig(dV, 2)
    V_rounded = round_half_up(V, decimals)
    task4 = {
        "r": r, "dr": dr, "h": h, "dh": dh, "pi": pi, "dpi": dpi,
        "V": V,
        "delta_pi": delta_pi, "delta_r": delta_r, "delta_h": delta_h,
        "delta": delta, "delta_percent": delta_percent,
        "dV": dV, "dV_terms": dV_terms,
        "decimals": decimals,
        "dV_rounded": dV_rounded, "V_rounded": V_rounded,
    }

    # --- Задание 5: метод границ ------------------------------------------
    XL = Decimal("4.0") + Decimal("0.5") * k_dec
    XU = Decimal("6.0") + Decimal("0.5") * k_dec
    YL = Decimal("1.5")
    YU = Decimal("2.5")

    task5 = {
        "X": (XL, XU), "Y": (YL, YU),
        "sum": (XL + YL, XU + YU),
        "diff": (XL - YU, XU - YL),
        "prod": (XL * YL, XU * YU),  # все числа положительны
        "quot": (XL / YU, XU / YL),
    }

    return {"k": int(k), "task1": task1, "task2": task2, "task3": task3,
            "task4": task4, "task5": task5}


def _print_result(res: dict) -> None:
    k = res["k"]
    t2, t3, t4, t5 = res["task2"], res["task3"], res["task4"], res["task5"]
    print(f"=== Лабораторная работа №1, вариант k = {k} ===")
    print("\nЗадание 1:")
    print("  Значащие цифры:")
    for num, cnt, note in res["task1"]["significant_digits"]:
        print(f"    {num}: {cnt} ({note})")
    print("  Округление до трёх значащих цифр:")
    for num, val, note in res["task1"]["rounding"]:
        print(f"    {num} -> {val} ({note})")

    print("\nЗадание 2:")
    print(f"  a = 15.6 + 0.1*{k} = {t2['a']}")
    print(f"  b = {t2['b']}, c = {t2['c']}")
    print(f"  d = 15.54 + 0.1*{k} = {t2['d']}")
    print(f"  A = a + b + c = {t2['A_exact']} ≈ {t2['A']}")
    print(f"  B = a - d = {t2['B_exact']} ≈ {t2['B']}")
    print(f"  C = (a-d)*b/c = {t2['C_exact']:.6f} ≈ {t2['C']}")

    print("\nЗадание 3:")
    print(f"  x = {t3['x']} ± {t3['dx']}, y = {t3['y']} ± {t3['dy']}")
    print(f"  S = x*y ≈ {t3['S']}, R = x/y ≈ {t3['R']}")
    print(f"  ΔS(прибл.) = {t3['dS_approx']}; ΔS(строг.) = {t3['dS_strict']}")
    print(f"  ΔR(прибл.) = {t3['dR_approx']}")
    print(f"  S + ΔS(прибл.) = {t3['S_upper_approx']}; S + ΔS(строг.) = {t3['S_upper_strict']}; истинный максимум x_max*y_max = {t3['true_Smax']}")
    print(f"  R + ΔR = {t3['R_upper']}; истинный максимум x_max/y_min = {t3['true_Rmax']:.6f}")

    print("\nЗадание 4:")
    print(f"  h = {t4['h']:.4f}; V = πr²h ≈ {t4['V']:.6f} см³")
    print(f"  δV = Δπ/π + 2Δr/r + Δh/h = {t4['delta_pi']:.8f} + {t4['delta_r']:.8f} + {t4['delta_h']:.8f} = {t4['delta']:.8f} = {t4['delta_percent']:.4f}%")
    print(f"  ΔV ≈ V·δV = {t4['dV']:.6f} см³; с избытком до 2 знач. цифр: {t4['dV_rounded']} см³")
    print(f"  Ответ: V ≈ ({t4['V_rounded']} ± {t4['dV_rounded']}) см³")

    print("\nЗадание 5:")
    print(f"  X = [{t5['X'][0]}, {t5['X'][1]}], Y = [{t5['Y'][0]}, {t5['Y'][1]}]")
    print(f"  X + Y = [{t5['sum'][0]}, {t5['sum'][1]}]")
    print(f"  X - Y = [{t5['diff'][0]}, {t5['diff'][1]}]")
    print(f"  X · Y = [{t5['prod'][0]}, {t5['prod'][1]}]")
    print(f"  X / Y = [{t5['quot'][0]}, {t5['quot'][1]}] = [{float(t5['quot'][0]):.4f}, {float(t5['quot'][1]):.6f}]")


def main() -> None:
    parser = argparse.ArgumentParser(description="Лабораторная работа №1")
    parser.add_argument("--k", type=int, default=None, help="номер по списку (по умолчанию из config.json)")
    parser.add_argument("--json", action="store_true", help="вывести результат в JSON")
    args = parser.parse_args()
    k = get_k(args.k)
    res = solve(k)
    if args.json:
        def enc(obj):
            if isinstance(obj, Decimal):
                return str(obj)
            raise TypeError(type(obj))
        print(json.dumps(res, ensure_ascii=False, indent=2, default=enc))
    else:
        _print_result(res)


if __name__ == "__main__":
    main()
