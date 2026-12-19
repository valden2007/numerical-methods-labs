"""Сборка отчёта по лабораторной работе №4."""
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

from labs.lab4_interpolation.lagrange import lagrange_solve
from labs.lab4_interpolation.newton import newton_solve
from labs.lab4_interpolation.run_all import run_lab4
from scripts.report_helpers import (
    add_figure, add_table, add_title_page, bullets, code_block, formula, h1, h2,
    h3, new_document, numbered, para, save,
)


def _make_figure(res: dict) -> Path:
    fig_dir = ROOT / "figures"
    fig_dir.mkdir(exist_ok=True)
    xs_nodes = res["nodes_x"]
    ys_nodes = res["nodes_y"]
    coeffs = res["newton"]["coefficients"]
    n = len(xs_nodes)

    def poly(x):
        val = coeffs[-1]
        for j in range(n - 2, -1, -1):
            val = val * (x - xs_nodes[j]) + coeffs[j]
        return val

    xmin, xmax = min(xs_nodes) - 0.4, max(xs_nodes) + 0.4
    grid = np.linspace(xmin, xmax, 500)
    vals = [poly(float(x)) for x in grid]
    fig, ax = plt.subplots(figsize=(7.4, 4.4), dpi=160)
    ax.plot(grid, vals, color="#1f4e79", lw=2, label="Интерполяционный многочлен L₃(x)")
    ax.scatter(xs_nodes, ys_nodes, color="#c00000", zorder=5, s=38, label="Узлы интерполяции")
    xstar = res["xstar"]
    ystar = res["lagrange"]["value"]
    ax.axvline(xstar, color="gray", ls=":", lw=1.2)
    ax.plot([xstar], [ystar], marker="*", color="#ed7d31", ms=12, zorder=6,
            label=f"x* = {xstar:.3g}; L₃(x*) ≈ {ystar:.4f}")
    for xi, yi in zip(xs_nodes, ys_nodes):
        ax.annotate(f"({xi:.2g}; {yi:.2g})", (xi, yi), textcoords="offset points",
                    xytext=(4, 5), fontsize=7.5)
    ax.set_xlabel("x")
    ax.set_ylabel("y")
    ax.set_title("Интерполяция функции по четырём узлам")
    ax.grid(True, ls=":", alpha=0.5)
    ax.legend(fontsize=8, loc="best")
    fig.tight_layout()
    path = fig_dir / "lab4_interpolation.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def build(k: int, cfg: dict, out_path: str | Path) -> dict:
    res = run_lab4(k)
    lag, newt = res["lagrange"], res["newton"]
    xs, ys, xstar = res["nodes_x"], res["nodes_y"], res["xstar"]
    n = len(xs)
    fig_path = _make_figure(res)
    code_paths = [
        ROOT / "labs" / "lab4_interpolation" / "lagrange.py",
        ROOT / "labs" / "lab4_interpolation" / "newton.py",
    ]

    # Матрица l_i(x_k)
    ident = []
    for xk in xs:
        row = []
        for i in range(n):
            num, den = 1.0, 1.0
            for j in range(n):
                if j == i:
                    continue
                num *= (xk - xs[j])
                den *= (xs[i] - xs[j])
            row.append(num / den)
        ident.append(row)

    doc = new_document()
    add_title_page(doc, {**cfg, "k": k}, 4, "Интерполирование функций многочленами Лагранжа и Ньютона")

    h1(doc, "1. Цель работы")
    para(doc, "Изучить постановку задачи интерполирования функции по таблице значений. Освоить построение "
              "интерполяционного многочлена Лагранжа и интерполяционного многочлена Ньютона через разделённые "
              "разности. Реализовать оба алгоритма на языке Python и сравнить полученные значения в точке x*.")

    h1(doc, "2. Постановка задачи и исходные данные")
    para(doc, "Дана таблица значений некоторой функции y = f(x) в четырёх узлах (x₀, y₀), (x₁, y₁), "
              "(x₂, y₂), (x₃, y₃), зависящих от номера студента k, а также контрольная точка x*, в которой "
              "нужно найти значение функции. Требуется вычислить значение в точке x* двумя способами: "
              "с помощью интерполяционного многочлена Лагранжа и с помощью общей интерполяционной формулы "
              "Ньютона через разделённые разности.")
    para(doc, f"Вариант: k = {k}. Узлы интерполяции и значения функции:")
    rows = [[i, f"{xs[i]:g}", f"{ys[i]:g}"] for i in range(n)]
    add_table(doc, ["i", "xᵢ", "yᵢ = f(xᵢ)"], rows, widths=[2.0, 4.5, 4.5], font_size=10)
    formula(doc, f"x* = 1.8 + 0.15k = 1.8 + 0.15·{k} = {xstar:g}")

    h1(doc, "3. Краткие теоретические сведения")
    h2(doc, "3.1. Задача интерполирования")
    para(doc, "Пусть известны значения функции yᵢ = f(xᵢ) в n + 1 различных узлах x₀ < x₁ < … < xₙ. "
              "Требуется построить многочлен Pₙ(x) степени не выше n, который принимает в узлах заданные "
              "значения: Pₙ(xᵢ) = yᵢ, i = 0, 1, …, n. Тогда значение функции в промежуточной точке x "
              "приближённо принимают равным Pₙ(x). При различных узлах интерполяционный многочлен степени "
              "не выше n существует и единственен.")
    h2(doc, "3.2. Интерполяционный многочлен Лагранжа")
    formula(doc, "Lₙ(x) = Σᵢ₌₀ⁿ yᵢ·lᵢ(x),   где   lᵢ(x) = Πⱼ₌₀,ⱼ≠ᵢⁿ (x − xⱼ)/(xᵢ − xⱼ)")
    para(doc, "Базисные многочлены Лагранжа lᵢ(x) имеют степень n и обладают свойством "
              "lᵢ(xₖ) = δᵢₖ (1 при i = k и 0 при i ≠ k). Поэтому Lₙ(xₖ) = yₖ, то есть многочлен точно "
              "проходит через все табличные точки. Кроме того, Σ lᵢ(x) ≡ 1.")
    h2(doc, "3.3. Общая формула Ньютона через разделённые разности")
    formula(doc, "Pₙ(x) = y₀ + Σₘ₌₁ⁿ f[x₀, x₁, …, xₘ]·Πⱼ₌₀ᵐ⁻¹ (x − xⱼ)")
    para(doc, "Разделённые разности определяются рекурсивно:")
    formula(doc, "f[xᵢ] = yᵢ;   f[xᵢ, xⱼ] = (yⱼ − yᵢ)/(xⱼ − xᵢ);   "
                 "f[xᵢ, …, xᵢ₊ₘ] = (f[xᵢ₊₁, …, xᵢ₊ₘ] − f[xᵢ, …, xᵢ₊ₘ₋₁])/(xᵢ₊ₘ − xᵢ)")
    para(doc, "Для четырёх узлов (n = 3) формула Ньютона принимает вид:")
    formula(doc, "P₃(x) = f[x₀] + f[x₀,x₁](x − x₀) + f[x₀,x₁,x₂](x − x₀)(x − x₁) + "
                 "f[x₀,x₁,x₂,x₃](x − x₀)(x − x₁)(x − x₂)")
    para(doc, "Коэффициенты f[x₀], f[x₀,x₁], … находятся по таблице разделённых разностей. При различных "
              "узлах многочлены Лагранжа и Ньютона совпадают как многочлены степени не выше n, поэтому "
              "значения в точке x* должны совпадать.")

    h1(doc, "4. Ход выполнения работы")
    h2(doc, "4.1. Интерполяционный многочлен Лагранжа")
    para(doc, "Для каждого i = 0, 1, 2, 3 вычисляем базисный многочлен lᵢ(x*) по формуле "
              "lᵢ(x*) = Πⱼ≠ᵢ (x* − xⱼ)/(xᵢ − xⱼ), затем суммируем произведения yᵢ·lᵢ(x*). "
              "Значения базисных многочленов в точке x* и слагаемые приведены в таблице:")
    rows = []
    for i in range(n):
        rows.append([i, f"{xs[i]:g}", f"{ys[i]:g}", f"{lag['basis'][i]:.10f}", f"{lag['terms'][i]:.10f}"])
    rows.append(["Σ", "—", "—", f"{sum(lag['basis']):.10f}", f"{lag['value']:.10f}"])
    add_table(doc, ["i", "xᵢ", "yᵢ", "lᵢ(x*)", "yᵢ·lᵢ(x*)"],
              rows, widths=[1.2, 2.2, 2.2, 4.2, 4.2], font_size=9.5)
    para(doc, "Сумма базисных многочленов в точке x* равна 1 (контроль свойства разбиения единицы). "
              f"Итак, L₃(x*) = {lag['value']:.10f}.")
    para(doc, "Проверка свойства базисных многочленов в узлах: матрица lᵢ(xₖ) должна быть единичной "
              "(на пересечении строки k и столбца i стоит 1 при i = k и 0 при i ≠ k):")
    rows = []
    for kk in range(n):
        rows.append([f"x{kk} = {xs[kk]:g}"] +
                    [f"{(0.0 if abs(ident[kk][i]) < 1e-10 else ident[kk][i]):.4f}" for i in range(n)])
    add_table(doc, ["Узел"] + [f"l{i}(xₖ)" for i in range(n)], rows,
              widths=[3.2, 2.5, 2.5, 2.5, 2.5], font_size=9.5)
    para(doc, "Матрица действительно единичная, что подтверждает свойство lᵢ(xₖ) = δᵢₖ.")
    para(doc, "Код программы для многочлена Лагранжа:")
    code_block(doc, code_paths[0].read_text(encoding="utf-8"), font_size=8)
    add_figure(doc, ROOT / "figures" / "screenshots" / "lab4_lagrange.png",
               "Рисунок 1 — Скриншот выполнения программы для многочлена Лагранжа", width_cm=15.5)

    h2(doc, "4.2. Интерполяционный многочлен Ньютона через разделённые разности")
    para(doc, "Составим таблицу разделённых разностей. В первом столбце стоят значения yᵢ = f[xᵢ], "
              "в каждом следующем столбце — разделённые разности очередного порядка:")
    table = newt["table"]
    rows = []
    for i in range(n):
        row = []
        for j in range(n):
            row.append(f"{table[i][j]:.8f}" if j < n - i else "—")
        rows.append(row)
    add_table(doc, ["f[xᵢ]", "f[xᵢ,xᵢ₊₁]", "f[xᵢ,xᵢ₊₁,xᵢ₊₂]", "f[xᵢ,…,xᵢ₊₃]"],
              rows, widths=[3.3, 3.3, 3.8, 3.8], font_size=9.5)
    para(doc, "Коэффициенты формулы Ньютона — верхняя косая строка таблицы f[x₀], f[x₀,x₁], "
              "f[x₀,x₁,x₂], f[x₀,x₁,x₂,x₃]:")
    formula(doc, "c₀ = f[x₀] = {:.10f};   c₁ = f[x₀,x₁] = {:.10f};   "
                 "c₂ = f[x₀,x₁,x₂] = {:.10f};   c₃ = f[x₀,x₁,x₂,x₃] = {:.10f}".format(*newt["coefficients"]))
    formula(doc, f"P₃(x) = {newt['coefficients'][0]:.10f} + ({newt['coefficients'][1]:.10f})(x − {xs[0]:g}) + "
                 f"({newt['coefficients'][2]:.10f})(x − {xs[0]:g})(x − {xs[1]:g}) + "
                 f"({newt['coefficients'][3]:.10f})(x − {xs[0]:g})(x − {xs[1]:g})(x − {xs[2]:g})")
    para(doc, "Вычисление в точке x*:")
    formula(doc, f"P₃(x*) = {newt['terms'][0]:.10f} + ({newt['terms'][1]:.10f}) + "
                 f"({newt['terms'][2]:.10f}) + ({newt['terms'][3]:.10f}) = {newt['value']:.10f}")
    para(doc, "Код программы для многочлена Ньютона:")
    code_block(doc, code_paths[1].read_text(encoding="utf-8"), font_size=8)
    add_figure(doc, ROOT / "figures" / "screenshots" / "lab4_newton.png",
               "Рисунок 2 — Скриншот выполнения программы для многочлена Ньютона", width_cm=15.5)

    h2(doc, "4.3. Сравнение результатов и проверка на тестовом наборе")
    para(doc, f"Значение многочлена Лагранжа: L₃(x*) = {lag['value']:.10f}. "
              f"Значение многочлена Ньютона: P₃(x*) = {newt['value']:.10f}. "
              f"Модуль разности: |L₃(x*) − P₃(x*)| = {res['difference']:.3e}.")
    para(doc, "Значения совпадают с точностью до вычислительной погрешности, что подтверждает "
              "корректность обеих реализаций и единственность интерполяционного многочлена степени не выше 3.")
    test = res["test"]
    para(doc, "Проверка программ на тестовом наборе из условия: x = [0, 1, 2], y = [1, 3, 7], x* = 0.5:")
    rows = [
        ["Лагранж", f"{test['lagrange']['value']:.10f}", "1.75"],
        ["Ньютон", f"{test['newton']['value']:.10f}", "1.75"],
    ]
    add_table(doc, ["Метод", "Полученное значение", "Ожидаемое значение"], rows,
              widths=[4.0, 4.5, 4.5], font_size=10)
    add_figure(doc, ROOT / "figures" / "screenshots" / "lab4_run_all.png",
               "Рисунок 3 — Скриншот сводного запуска обеих программ и тестового примера", width_cm=15.5)
    add_figure(doc, fig_path, "Рисунок 4 — Интерполяционный многочлен, узлы и контрольная точка x*",
               width_cm=14.5)

    h1(doc, "5. Вывод")
    para(doc, "В ходе лабораторной работы построены интерполяционные многочлены Лагранжа и Ньютона "
              f"для таблицы из четырёх узлов при k = {k}. Оба метода дали одинаковое значение в точке "
              f"x* = {xstar:g}: L₃(x*) = P₃(x*) ≈ {lag['value']:.6f}; разность результатов обусловлена "
              "только погрешностью округления. Проверка свойства базисных многочленов lᵢ(xₖ) = δᵢₖ и "
              "тестового набора (x=[0,1,2], y=[1,3,7], x*=0.5, ответ 1.75) подтвердила правильность "
              "программ. Таким образом, обе формы записи интерполяционного многочлена эквивалентны; форма "
              "Лагранжа удобна для вычислений по узлам, а форма Ньютона — для добавления новых узлов и "
              "анализа разделённых разностей.")
    save(doc, out_path)
    return res
