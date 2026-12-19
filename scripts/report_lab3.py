"""Сборка отчёта по лабораторной работе №3."""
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

from labs.lab3_slae import seidel, simple_iteration
from scripts.report_helpers import (
    add_figure, add_table, add_title_page, bullets, code_block, formula, h1, h2,
    h3, new_document, numbered, para, save,
)


def _make_figure(results: list[dict]) -> Path:
    fig_dir = ROOT / "figures"
    fig_dir.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(7.4, 4.2), dpi=160)
    styles = {"Простая итерация (Якоби)": ("#ed7d31", "o"),
              "Зейдель": ("#4472c4", "s")}
    for r in results:
        ns = [rec["n"] for rec in r["history"]]
        ds = [max(rec["diff"], 1e-16) for rec in r["history"]]
        color, marker = styles.get(r["method"], ("black", "o"))
        ax.semilogy(ns, ds, marker=marker, ms=5, lw=1.8, color=color,
                    label=f"{r['method']} ({r['iterations']} итер.)")
    ax.set_xlabel("Номер итерации m")
    ax.set_ylabel("maxᵢ |xᵢ⁽ᵐ⁾ − xᵢ⁽ᵐ⁻¹⁾|")
    ax.set_title("Сходимость методов простой итерации и Зейделя")
    ax.grid(True, which="both", ls=":", alpha=0.5)
    ax.legend(fontsize=9)
    fig.tight_layout()
    path = fig_dir / "lab3_convergence.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def build(k: int, cfg: dict, out_path: str | Path) -> list[dict]:
    eps = 1e-5
    results = [simple_iteration.solve(k, eps), seidel.solve(k, eps)]
    fig_path = _make_figure(results)

    A = np.array([[10.0, 1.0, 1.0], [2.0, 10.0, 1.0], [2.0, 2.0, 10.0]])
    b = np.array([12.0 + k, 13.0 + 2.0 * k, 14.0 + 3.0 * k])
    exact = np.linalg.solve(A, b)
    code_paths = [
        ROOT / "labs" / "lab3_slae" / "simple_iteration.py",
        ROOT / "labs" / "lab3_slae" / "seidel.py",
    ]

    doc = new_document()
    add_title_page(doc, {**cfg, "k": k}, 3, "Решение СЛАУ методами простой итерации и Зейделя")

    h1(doc, "1. Цель работы")
    para(doc, "Изучить итерационные методы решения систем линейных алгебраических уравнений (СЛАУ): "
              "метод простой итерации (Якоби) и метод Зейделя. Реализовать оба метода на языке Python, "
              "проверить сходимость и сравнить количество итераций, необходимое для достижения заданной точности.")

    h1(doc, "2. Постановка задачи и исходные данные")
    para(doc, f"Вариант: k = {k}. Дана система из трёх линейных алгебраических уравнений:")
    formula(doc, f"10x₁ + x₂ + x₃ = 12 + k = {12 + k}")
    formula(doc, f"2x₁ + 10x₂ + x₃ = 13 + 2k = {13 + 2 * k}")
    formula(doc, f"2x₁ + 2x₂ + 10x₃ = 14 + 3k = {14 + 3 * k}")
    para(doc, "Начальное приближение: x⁽⁰⁾ = (0; 0; 0). Точность вычислений: ε = 10⁻⁵. Ограничитель числа "
              "итераций: maxiter = 1000. Критерий остановки: maxᵢ |xᵢ⁽ᵐ⁾ − xᵢ⁽ᵐ⁻¹⁾| < ε.")
    para(doc, "Требуется написать две программы на Python: для метода простой итерации (при вычислении всех "
              "трёх новых координат используются только значения с предыдущего шага) и для метода Зейделя "
              "(при вычислении x₂ сразу подставляется только что найденное x₁, а при вычислении x₃ — уже "
              "обновлённые x₁ и x₂). Каждая программа должна выводить найденный вектор и количество итераций.")

    h1(doc, "3. Краткие теоретические сведения")
    h2(doc, "3.1. Приведение системы к виду, удобному для итераций")
    para(doc, "Выразим из каждого уравнения диагональную переменную через остальные. Получим систему вида "
              "x = Bx + c:")
    formula(doc, f"x₁ = ((12 + k) − x₂ − x₃)/10 = ({12 + k} − x₂ − x₃)/10")
    formula(doc, f"x₂ = ((13 + 2k) − 2x₁ − x₃)/10 = ({13 + 2 * k} − 2x₁ − x₃)/10")
    formula(doc, f"x₃ = ((14 + 3k) − 2x₁ − 2x₂)/10 = ({14 + 3 * k} − 2x₁ − 2x₂)/10")
    para(doc, "Матрица B имеет вид B = −D⁻¹(L + U), где D — диагональная часть исходной матрицы, L и U — "
              "нижняя и верхняя строго треугольные части. Здесь |B| имеет строки с суммами модулей "
              "0.2; 0.3; 0.4, поэтому ‖B‖∞ = max(0.2; 0.3; 0.4) = 0.4 < 1. Это эквивалентно строгому "
              "диагональному преобладанию исходной матрицы: |10| > |1| + |1| = 2; |10| > |2| + |1| = 3; "
              "|10| > |2| + |2| = 4. Следовательно, оба итерационных метода сходятся при любом начальном "
              "приближении.")
    h2(doc, "3.2. Метод простой итерации (Якоби)")
    para(doc, "На каждом шаге m = 1, 2, … вычисляются новые координаты по формулам, в правой части которых "
              "используются только значения предыдущего шага x⁽ᵐ⁻¹⁾:")
    formula(doc, "x₁⁽ᵐ⁾ = (c₁ − x₂⁽ᵐ⁻¹⁾ − x₃⁽ᵐ⁻¹⁾)/10;   x₂⁽ᵐ⁾ = (c₂ − 2x₁⁽ᵐ⁻¹⁾ − x₃⁽ᵐ⁻¹⁾)/10;   "
                 "x₃⁽ᵐ⁾ = (c₃ − 2x₁⁽ᵐ⁻¹⁾ − 2x₂⁽ᵐ⁻¹⁾)/10")
    para(doc, "Итерации прекращаются, когда максимальное по модулю изменение компонент вектора между "
              "двумя соседними шагами станет меньше ε: maxᵢ |xᵢ⁽ᵐ⁾ − xᵢ⁽ᵐ⁻¹⁾| < ε.")
    h2(doc, "3.3. Метод Зейделя")
    para(doc, "Метод Зейделя отличается тем, что найденные на текущем шаге координаты сразу используются "
              "для вычисления следующих координат:")
    formula(doc, "x₁⁽ᵐ⁾ = (c₁ − x₂⁽ᵐ⁻¹⁾ − x₃⁽ᵐ⁻¹⁾)/10")
    formula(doc, "x₂⁽ᵐ⁾ = (c₂ − 2x₁⁽ᵐ⁾ − x₃⁽ᵐ⁻¹⁾)/10")
    formula(doc, "x₃⁽ᵐ⁾ = (c₃ − 2x₁⁽ᵐ⁾ − 2x₂⁽ᵐ⁾)/10")
    para(doc, "Критерий остановки тот же: maxᵢ |xᵢ⁽ᵐ⁾ − xᵢ⁽ᵐ⁻¹⁾| < ε. За счёт более быстрого использования "
              "новой информации метод Зейделя обычно сходится быстрее метода простой итерации.")

    h1(doc, "4. Ход выполнения работы")
    h2(doc, "4.1. Программа 1. Метод простой итерации (Якоби)")
    para(doc, "Алгоритм: задаём начальный вектор x = (0; 0; 0); на каждом шаге вычисляем новый вектор new_x "
              "только по старому x; находим diff = maxᵢ |new_xᵢ − xᵢ|; заменяем x на new_x; если diff < ε, "
              "останавливаемся. Дополнительно ограничиваем число итераций значением maxiter = 1000.")
    code_block(doc, code_paths[0].read_text(encoding="utf-8"), font_size=8)
    r0 = results[0]
    para(doc, f"Результат: x = ({r0['x'][0]:.8f}; {r0['x'][1]:.8f}; {r0['x'][2]:.8f}); "
              f"количество итераций = {r0['iterations']}; максимальная невязка ≈ "
              f"{max(abs(v) for v in r0['residual']):.3e}.")
    para(doc, "Таблица итераций метода простой итерации:")
    rows = [[rec["n"], f"{rec['x'][0]:.8f}", f"{rec['x'][1]:.8f}", f"{rec['x'][2]:.8f}", f"{rec['diff']:.3e}"]
            for rec in r0["history"]]
    add_table(doc, ["m", "x₁⁽ᵐ⁾", "x₂⁽ᵐ⁾", "x₃⁽ᵐ⁾", "maxᵢ |Δxᵢ|"],
              rows, widths=[1.2, 3.2, 3.2, 3.2, 3.0], font_size=9.5)
    add_figure(doc, ROOT / "figures" / "screenshots" / "lab3_jacobi.png",
               "Рисунок 1 — Скриншот выполнения программы 1 (метод простой итерации)",
               width_cm=15.5)

    h2(doc, "4.2. Программа 2. Метод Зейделя")
    para(doc, "Алгоритм: на каждом шаге запоминаем старый вектор; затем последовательно обновляем x₁, "
              "сразу используя новое значение x₁ при вычислении x₂ и новые x₁, x₂ при вычислении x₃; "
              "вычисляем diff = maxᵢ |xᵢ − old_xᵢ| и проверяем критерий остановки.")
    code_block(doc, code_paths[1].read_text(encoding="utf-8"), font_size=8)
    r1 = results[1]
    para(doc, f"Результат: x = ({r1['x'][0]:.8f}; {r1['x'][1]:.8f}; {r1['x'][2]:.8f}); "
              f"количество итераций = {r1['iterations']}; максимальная невязка ≈ "
              f"{max(abs(v) for v in r1['residual']):.3e}.")
    para(doc, "Таблица итераций метода Зейделя:")
    rows = [[rec["n"], f"{rec['x'][0]:.8f}", f"{rec['x'][1]:.8f}", f"{rec['x'][2]:.8f}", f"{rec['diff']:.3e}"]
            for rec in r1["history"]]
    add_table(doc, ["m", "x₁⁽ᵐ⁾", "x₂⁽ᵐ⁾", "x₃⁽ᵐ⁾", "maxᵢ |Δxᵢ|"],
              rows, widths=[1.2, 3.2, 3.2, 3.2, 3.0], font_size=9.5)
    add_figure(doc, ROOT / "figures" / "screenshots" / "lab3_seidel.png",
               "Рисунок 2 — Скриншот выполнения программы 2 (метод Зейделя)",
               width_cm=15.5)

    h2(doc, "4.3. Сравнение результатов и проверка")
    para(doc, "Точное решение системы (найденное, например, методом Гаусса) и сравнение с ним:")
    formula(doc, f"x* ≈ ({exact[0]:.8f}; {exact[1]:.8f}; {exact[2]:.8f})")
    rows = []
    for r in results:
        err = max(abs(r["x"][i] - exact[i]) for i in range(3))
        res_max = max(abs(v) for v in r["residual"])
        rows.append([r["method"], str(r["iterations"]), f"{err:.3e}", f"{res_max:.3e}"])
    add_table(doc, ["Метод", "Итераций", "maxᵢ |xᵢ − x*ᵢ|", "maxᵢ |невязкаᵢ|"],
              rows, widths=[5.2, 2.3, 3.5, 3.3], align=["left", "center", "center", "center"], font_size=10)
    max_res_all = max(max(abs(v) for v in r["residual"]) for r in results)
    para(doc, "Проверка подстановкой: для найденных векторов вычислена невязка r = Ax − b; её компоненты "
              f"по модулю не превышают {max_res_all:.3e}, что подтверждает правильность решения. Метод "
              f"Зейделя потребовал {results[1]['iterations']} итераций против {results[0]['iterations']} "
              "у метода простой итерации, так как сразу использует обновлённые компоненты вектора.")
    add_figure(doc, ROOT / "figures" / "screenshots" / "lab3_run_all.png",
               "Рисунок 3 — Скриншот сводного запуска обоих методов", width_cm=15.5)
    add_figure(doc, fig_path, "Рисунок 4 — Зависимость максимального изменения компонент от номера итерации",
               width_cm=14.5)

    h1(doc, "5. Вывод")
    para(doc, "В работе реализованы методы простой итерации (Якоби) и Зейделя для решения системы трёх "
              "линейных уравнений. Строгое диагональное преобладание матрицы обеспечивает сходимость обоих "
              f"методов: ‖B‖∞ = 0.4 < 1. Оба метода нашли решение с заданной точностью ε = 10⁻⁵; метод "
              f"Зейделя оказался быстрее ({results[1]['iterations']} итераций против "
              f"{results[0]['iterations']}), поскольку использует новые значения координат сразу после их "
              f"вычисления. Невязки полученных решений не превышают {max_res_all:.3e}, что подтверждает "
              "правильность вычислений.")
    save(doc, out_path)
    return results
