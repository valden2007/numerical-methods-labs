"""Сборка отчёта по лабораторной работе №6."""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from labs.lab6_ode import ode
from scripts.report_helpers import (
    add_figure, add_table, add_title_page, bullets, formula, h1, h2, h3,
    new_document, numbered, para, save,
)


def _make_figure(k: int, res: dict) -> Path:
    fig_dir = ROOT / "figures"
    fig_dir.mkdir(exist_ok=True)
    eq = res["basic"]["eq"]
    exact = eq["exact"]
    xs = np.linspace(0.0, res["x_end"], 200)
    ys = [exact(float(x)) for x in xs]
    xs_nodes = res["basic"]["xs"]
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=160)
    ax.plot(xs, ys, color="black", lw=2, label="Точное решение")
    ax.plot(xs_nodes, res["basic"]["ys"], "o--", color="#ed7d31", ms=6, lw=1.5,
            label="Базовый Эйлер")
    ax.plot(xs_nodes, res["improved"]["ys"], "s--", color="#70ad47", ms=6, lw=1.5,
            label="Уточнённый Эйлер")
    ax.plot(xs_nodes, res["rk4"]["ys"], "^", color="#4472c4", ms=7, label="Рунге—Кутты (RK4)")
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title(f"Приближённые и точное решения задачи Коши (k = {k})")
    ax.grid(True, ls=":", alpha=0.5)
    ax.legend(fontsize=8)
    fig.tight_layout()
    path = fig_dir / "lab6_solution.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def build(k: int, cfg: dict, out_path: str | Path) -> dict:
    res = ode.solve(k)
    basic, improved, rk4 = res["basic"], res["improved"], res["rk4"]
    eq = basic["eq"]
    sys_res = res["system"]
    h = res["h"]
    fig_path = _make_figure(k, res)

    euler_exact = lambda x: x
    def fmt(v, nd=8):
        return f"{v:.{nd}f}"

    doc = new_document()
    add_title_page(doc, {**cfg, "k": k}, 6, "Численное решение ОДУ и систем ОДУ методами Эйлера и Рунге—Кутты")

    h1(doc, "1. Цель работы")
    para(doc, "Освоить численное решение задачи Коши для обыкновенного дифференциального уравнения "
              "методами Эйлера (базовым и уточнённым) и классическим методом Рунге—Кутты 4-го порядка, "
              "а также научиться применять метод Рунге—Кутты к системам дифференциальных уравнений. "
              "Работа выполняется вручную с подробной записью всех промежуточных шагов и заполнением "
              "итоговых таблиц.")

    h1(doc, "2. Исходные данные")
    para(doc, f"Вариант: k = {k} ({eq['parity']}).")
    h2(doc, "Задание 1 (одно ОДУ, два шага)")
    formula(doc, f"{eq['equation']},   y(0) = {eq['y0']:g},   x ∈ [0; 0.2],   h = 0.1")
    formula(doc, f"Точное решение: {eq['exact_expr']}")
    para(doc, "Требуется на отрезке [0; 0.2] с шагом h = 0.1 (два шага: x₀ = 0, x₁ = 0.1, x₂ = 0.2) "
              "найти приближённые значения решения тремя способами: базовым методом Эйлера, уточнённым "
              "методом Эйлера (методом Эйлера—Коши с пересчётом) и классическим методом Рунге—Кутты "
              "4-го порядка, сравнить их с точным значением y(0.2).")
    h2(doc, "Задание 2 (система двух ОДУ, один шаг)")
    formula(doc, f"y′ = z + 0.1·k·x,   z′ = −y + k;   y(0) = 1, z(0) = 0;   h = 0.1")
    para(doc, "Требуется выполнить один шаг (x₀ = 0 → x₁ = 0.1) решения системы классическим методом "
              "Рунге—Кутты 4-го порядка и найти приближённые значения y₁ ≈ y(0.1), z₁ ≈ z(0.1).")

    h1(doc, "3. Краткие теоретические сведения")
    h2(doc, "3.1. Базовый метод Эйлера")
    para(doc, "Для задачи Коши y′ = f(x, y), y(x₀) = y₀ на сетке xᵢ = x₀ + ih приближённое решение "
              "строится по формуле:")
    formula(doc, "yᵢ₊₁ = yᵢ + h·f(xᵢ, yᵢ),   i = 0, 1, …")
    para(doc, "Формула получается из разложения решения в ряд Тейлора: "
              "y(xᵢ₊₁) = y(xᵢ) + h·y′(xᵢ) + O(h²), если отбросить остаточный член и заменить y(xᵢ) на yᵢ. "
              "Геометрически это движение по касательной к интегральной кривой в точке (xᵢ, yᵢ). "
              "Локальная погрешность шага O(h²), глобальная погрешность метода — O(h) (первый порядок).")
    h2(doc, "3.2. Уточнённый метод Эйлера (Эйлера—Коши с пересчётом)")
    para(doc, "Сначала делается «предварительный» шаг базовым методом Эйлера, а затем шаг уточняется "
              "по формуле трапеций с использованием наклона в конце шага:")
    formula(doc, "ỹᵢ₊₁ = yᵢ + h·f(xᵢ, yᵢ)")
    formula(doc, "yᵢ₊₁ = yᵢ + (h/2)·[f(xᵢ, yᵢ) + f(xᵢ₊₁, ỹᵢ₊₁)]")
    para(doc, "Метод имеет второй порядок точности: глобальная погрешность O(h²).")
    h2(doc, "3.3. Классический метод Рунге—Кутты 4-го порядка")
    formula(doc, "k₁ = f(xᵢ, yᵢ)")
    formula(doc, "k₂ = f(xᵢ + h/2, yᵢ + (h/2)·k₁)")
    formula(doc, "k₃ = f(xᵢ + h/2, yᵢ + (h/2)·k₂)")
    formula(doc, "k₄ = f(xᵢ + h, yᵢ + h·k₃)")
    formula(doc, "yᵢ₊₁ = yᵢ + (h/6)·(k₁ + 2k₂ + 2k₃ + k₄)")
    para(doc, "Метод имеет четвёртый порядок точности (глобальная погрешность O(h⁴)); он требует четырёх "
              "вычислений правой части на каждом шаге, но при том же шаге даёт значительно более точный "
              "результат, чем методы Эйлера.")
    h2(doc, "3.4. Метод Рунге—Кутты для системы двух ОДУ")
    para(doc, "Для системы y′ = f(x, y, z), z′ = g(x, y, z) коэффициенты вычисляются попарно в одних и тех "
              "же промежуточных точках:")
    formula(doc, "k₁ = f(xᵢ, yᵢ, zᵢ),   l₁ = g(xᵢ, yᵢ, zᵢ)")
    formula(doc, "k₂ = f(xᵢ + h/2, yᵢ + (h/2)k₁, zᵢ + (h/2)l₁),   "
                 "l₂ = g(xᵢ + h/2, yᵢ + (h/2)k₁, zᵢ + (h/2)l₁)")
    formula(doc, "k₃ = f(xᵢ + h/2, yᵢ + (h/2)k₂, zᵢ + (h/2)l₂),   "
                 "l₃ = g(xᵢ + h/2, yᵢ + (h/2)k₂, zᵢ + (h/2)l₂)")
    formula(doc, "k₄ = f(xᵢ + h, yᵢ + hk₃, zᵢ + hl₃),   l₄ = g(xᵢ + h, yᵢ + hk₃, zᵢ + hl₃)")
    formula(doc, "yᵢ₊₁ = yᵢ + (h/6)(k₁ + 2k₂ + 2k₃ + k₄),   "
                 "zᵢ₊₁ = zᵢ + (h/6)(l₁ + 2l₂ + 2l₃ + l₄)")

    h1(doc, "4. Ход выполнения работы")
    h2(doc, "4.1. Задание 1. Базовый метод Эйлера")
    para(doc, f"Для k = {k}: f(x, y) = {eq['equation'].split('=', 1)[1].strip()}, y₀ = {eq['y0']:g}.")
    for st in basic["steps"]:
        para(doc, f"Шаг {st['i']}: x{st['i'] - 1} = {st['x']:.1f}, y{st['i'] - 1} = {st['y']:.8f}. "
                  f"f(x{st['i'] - 1}, y{st['i'] - 1}) = {st['f']:.8f}. "
                  f"y{st['i']} = y{st['i'] - 1} + h·f = {st['y']:.8f} + 0.1·{st['f']:.8f} = "
                  f"{st['y_next']:.8f}.")
    rows = [[st["i"], f"{st['x']:.1f}", f"{st['y']:.8f}", f"{st['f']:.8f}", f"{st['y_next']:.8f}"]
            for st in basic["steps"]]
    add_table(doc, ["Шаг i", "xᵢ₋₁", "yᵢ₋₁", "f(xᵢ₋₁, yᵢ₋₁)", "yᵢ"],
              rows, widths=[1.5, 1.7, 3.2, 3.4, 3.2], font_size=9.5)
    para(doc, f"Получено: y(0.1) ≈ {basic['ys'][1]:.8f}; y(0.2) ≈ {basic['ys'][2]:.8f}.")

    h2(doc, "4.2. Задание 1. Уточнённый метод Эйлера (с пересчётом)")
    for st in improved["steps"]:
        para(doc, f"Шаг {st['i']}: x{st['i'] - 1} = {st['x']:.1f}, y{st['i'] - 1} = {st['y']:.8f}. "
                  f"f₁ = f(x{st['i'] - 1}, y{st['i'] - 1}) = {st['f1']:.8f}; "
                  f"ỹ{st['i']} = y{st['i'] - 1} + h·f₁ = {st['y']:.8f} + 0.1·{st['f1']:.8f} = {st['y_tilde']:.8f}. "
                  f"f₂ = f(x{st['i']}, ỹ{st['i']}) = {st['f2']:.8f}. "
                  f"y{st['i']} = y{st['i'] - 1} + (h/2)(f₁ + f₂) = {st['y']:.8f} + 0.05·({st['f1']:.8f} + "
                  f"{st['f2']:.8f}) = {st['y_next']:.8f}.")
    rows = [[st["i"], f"{st['x']:.1f}", f"{st['y']:.8f}", f"{st['f1']:.8f}", f"{st['y_tilde']:.8f}",
             f"{st['f2']:.8f}", f"{st['y_next']:.8f}"] for st in improved["steps"]]
    add_table(doc, ["Шаг i", "xᵢ₋₁", "yᵢ₋₁", "f₁", "ỹᵢ", "f₂", "yᵢ"],
              rows, widths=[1.2, 1.3, 2.2, 2.2, 2.2, 2.2, 2.2], font_size=8.5)
    para(doc, f"Получено: y(0.1) ≈ {improved['ys'][1]:.8f}; y(0.2) ≈ {improved['ys'][2]:.8f}.")

    h2(doc, "4.3. Задание 1. Классический метод Рунге—Кутты 4-го порядка")
    for st in rk4["steps"]:
        i = st["i"]
        x_prev, y_prev = st["x"], st["y"]
        x2, y2 = st["stage2"]
        x3, y3 = st["stage3"]
        x4, y4 = st["stage4"]
        para(doc, f"Шаг {i}: x{i - 1} = {x_prev:.1f}, y{i - 1} = {y_prev:.8f}.")
        para(doc, f"  k₁ = f({x_prev:.1f}; {y_prev:.8f}) = {st['k1']:.8f}.")
        para(doc, f"  k₂ = f({x2:.2f}; {y2:.8f}) = {st['k2']:.8f}  "
                  f"[точка: x{i - 1} + h/2 = {x2:.2f}, y{i - 1} + (h/2)k₁ = {y2:.8f}].")
        para(doc, f"  k₃ = f({x3:.2f}; {y3:.8f}) = {st['k3']:.8f}  "
                  f"[точка: x{i - 1} + h/2 = {x3:.2f}, y{i - 1} + (h/2)k₂ = {y3:.8f}].")
        para(doc, f"  k₄ = f({x4:.2f}; {y4:.8f}) = {st['k4']:.8f}  "
                  f"[точка: x{i - 1} + h = {x4:.2f}, y{i - 1} + h·k₃ = {y4:.8f}].")
        formula(doc, f"y{i} = {y_prev:.8f} + (0.1/6)·({st['k1']:.8f} + 2·{st['k2']:.8f} + "
                     f"2·{st['k3']:.8f} + {st['k4']:.8f}) = {st['y_next']:.8f}")
    rows = [[st["i"], f"{st['k1']:.8f}", f"{st['k2']:.8f}", f"{st['k3']:.8f}",
             f"{st['k4']:.8f}", f"{st['y_next']:.8f}"] for st in rk4["steps"]]
    add_table(doc, ["Шаг i", "k₁", "k₂", "k₃", "k₄", "yᵢ"],
              rows, widths=[1.2, 2.4, 2.4, 2.4, 2.4, 2.8], font_size=9)
    para(doc, f"Получено: y(0.1) ≈ {rk4['ys'][1]:.8f}; y(0.2) ≈ {rk4['ys'][2]:.8f}.")

    h2(doc, "4.4. Сравнение результатов задания 1")
    rows = []
    for i in range(len(basic["xs"])):
        rows.append([f"{basic['xs'][i]:.1f}", f"{basic['ys'][i]:.8f}", f"{improved['ys'][i]:.8f}",
                     f"{rk4['ys'][i]:.8f}", f"{basic['exact_values'][i]:.8f}"])
    add_table(doc, ["xᵢ", "Базовый Эйлер", "Уточнённый Эйлер", "Рунге—Кутты (RK4)", "Точное значение"],
              rows, widths=[1.2, 2.7, 2.9, 2.9, 2.9], font_size=9)
    rows = []
    for i in range(len(basic["xs"])):
        ex = basic["exact_values"][i]
        rows.append([f"{basic['xs'][i]:.1f}", f"{abs(basic['ys'][i] - ex):.3e}",
                     f"{abs(improved['ys'][i] - ex):.3e}", f"{abs(rk4['ys'][i] - ex):.3e}"])
    add_table(doc, ["xᵢ", "|y_Эйлер − y_точн|", "|y_уточн − y_точн|", "|y_RK4 − y_точн|"],
              rows, widths=[1.3, 3.7, 4.0, 4.0], font_size=9.5)
    para(doc, f"При x = 0.2 базовый метод Эйлера даёт y ≈ {basic['ys'][2]:.8f} (погрешность "
              f"{abs(basic['ys'][2] - basic['exact_values'][2]):.3e}), уточнённый метод Эйлера — "
              f"y ≈ {improved['ys'][2]:.8f} (погрешность {abs(improved['ys'][2] - basic['exact_values'][2]):.3e}), "
              f"метод Рунге—Кутты — y ≈ {rk4['ys'][2]:.8f} (погрешность "
              f"{abs(rk4['ys'][2] - basic['exact_values'][2]):.3e}). Точное значение y(0.2) = "
              f"{basic['exact_values'][2]:.8f}.")
    add_figure(doc, fig_path, "Рисунок 1 — Приближённые решения и точное решение задачи Коши", width_cm=14.0)

    h2(doc, "4.5. Задание 2. Решение системы двух ОДУ методом Рунге—Кутты (один шаг)")
    para(doc, f"Для k = {k} система имеет вид: y′ = z + 0.1·{k}·x, z′ = −y + {k}; "
              "y(0) = 1, z(0) = 0; h = 0.1.")
    para(doc, "Обозначим f(x, y, z) = z + 0.1kx, g(x, y, z) = −y + k. Вычисляем коэффициенты попарно:")
    formula(doc, f"k₁ = f(0; 1; 0) = {sys_res['k1']:.8f},   l₁ = g(0; 1; 0) = {sys_res['l1']:.8f}")
    st2, st3, st4 = sys_res["stage2"], sys_res["stage3"], sys_res["stage4"]
    formula(doc, f"k₂ = f({st2[0]:.2f}; {st2[1]:.8f}; {st2[2]:.8f}) = {sys_res['k2']:.8f},   "
                 f"l₂ = g({st2[0]:.2f}; {st2[1]:.8f}; {st2[2]:.8f}) = {sys_res['l2']:.8f}")
    formula(doc, f"k₃ = f({st3[0]:.2f}; {st3[1]:.8f}; {st3[2]:.8f}) = {sys_res['k3']:.8f},   "
                 f"l₃ = g({st3[0]:.2f}; {st3[1]:.8f}; {st3[2]:.8f}) = {sys_res['l3']:.8f}")
    formula(doc, f"k₄ = f({st4[0]:.2f}; {st4[1]:.8f}; {st4[2]:.8f}) = {sys_res['k4']:.8f},   "
                 f"l₄ = g({st4[0]:.2f}; {st4[1]:.8f}; {st4[2]:.8f}) = {sys_res['l4']:.8f}")
    rows = [
        [1, f"(0; 1; 0)", f"{sys_res['k1']:.8f}", f"{sys_res['l1']:.8f}"],
        [2, f"({st2[0]:.2f}; {st2[1]:.8f}; {st2[2]:.8f})", f"{sys_res['k2']:.8f}", f"{sys_res['l2']:.8f}"],
        [3, f"({st3[0]:.2f}; {st3[1]:.8f}; {st3[2]:.8f})", f"{sys_res['k3']:.8f}", f"{sys_res['l3']:.8f}"],
        [4, f"({st4[0]:.2f}; {st4[1]:.8f}; {st4[2]:.8f})", f"{sys_res['k4']:.8f}", f"{sys_res['l4']:.8f}"],
    ]
    add_table(doc, ["Этап", "Точка (x; y; z)", "kⱼ = f(…)", "lⱼ = g(…)"],
              rows, widths=[1.3, 5.7, 3.3, 3.3], font_size=9)
    formula(doc, f"y₁ = 1 + (0.1/6)·({sys_res['k1']:.8f} + 2·{sys_res['k2']:.8f} + "
                 f"2·{sys_res['k3']:.8f} + {sys_res['k4']:.8f}) = {sys_res['y1']:.8f}")
    formula(doc, f"z₁ = 0 + (0.1/6)·(({sys_res['l1']:.8f}) + 2·({sys_res['l2']:.8f}) + "
                 f"2·({sys_res['l3']:.8f}) + ({sys_res['l4']:.8f})) = {sys_res['z1']:.8f}")
    para(doc, f"Ответ задания 2: y(0.1) ≈ {sys_res['y1']:.8f}; z(0.1) ≈ {sys_res['z1']:.8f}.")

    h1(doc, "5. Вывод")
    para(doc, "В ходе лабораторной работы вручную решена задача Коши для одного ОДУ двумя шагами методами "
              "Эйлера, уточнённого метода Эйлера и Рунге—Кутты 4-го порядка, а также выполнен один шаг "
              "решения системы двух ОДУ методом Рунге—Кутты. Сравнение с точным решением показало, что "
              "базовый метод Эйлера имеет первый порядок точности и даёт заметную погрешность уже на двух "
              "шагах; уточнённый метод Эйлера существенно точнее (второй порядок); классический метод "
              "Рунге—Кутты 4-го порядка даёт наилучшее приближение, практически совпадающее с точным "
              "решением. Все промежуточные вычисления сведены в таблицы, что позволяет проверить каждый шаг "
              "расчёта.")
    save(doc, out_path)
    return res
