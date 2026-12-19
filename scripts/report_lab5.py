"""Сборка отчёта по лабораторной работе №5."""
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

from labs.lab5_integration.integration import solve
from scripts.report_helpers import (
    add_figure, add_table, add_title_page, bullets, code_block, formula, h1, h2,
    h3, new_document, numbered, para, save,
)


def _make_figure(k: int, res: dict) -> Path:
    fig_dir = ROOT / "figures"
    fig_dir.mkdir(exist_ok=True)
    c = res["case"]
    f, a, b = c["f"], c["a"], c["b"]
    xs = np.linspace(a, b, 400)
    ys = [f(float(x)) for x in xs]
    fig, ax = plt.subplots(figsize=(7.2, 4.2), dpi=160)
    ax.plot(xs, ys, color="#1f4e79", lw=2, label=f"f(x) = {c['expr']}")
    ax.fill_between(xs, ys, 0, color="#9dc3e6", alpha=0.35, label="площадь под графиком")
    nodes = [row["x"] for row in res["node_table"]]
    ax.scatter(nodes, [f(x) for x in nodes], color="#c00000", s=18, zorder=5,
               label="узлы сетки (n = 10)")
    ax.set_xlabel("x")
    ax.set_ylabel("f(x)")
    ax.set_title(f"Подынтегральная функция при k = {k} на {c['interval']}")
    ax.grid(True, ls=":", alpha=0.5)
    ax.legend(fontsize=8)
    fig.tight_layout()
    path = fig_dir / "lab5_integral.png"
    fig.savefig(path)
    plt.close(fig)
    return path


def build(k: int, cfg: dict, out_path: str | Path) -> dict:
    res = solve(k)
    c = res["case"]
    f, a, b, exact = c["f"], c["a"], c["b"], c["exact"]
    fig_path = _make_figure(k, res)
    code_path = ROOT / "labs" / "lab5_integration" / "integration.py"

    nodes = res["node_table"]
    fx = [row["f"] for row in nodes]
    n_main = len(nodes) - 1  # 10
    h_main = (b - a) / n_main
    trap_end = 0.5 * (fx[0] + fx[-1])
    trap_inner = sum(fx[1:-1])
    odd_sum = sum(fx[i] for i in range(1, n_main, 2))
    even_sum = sum(fx[i] for i in range(2, n_main, 2))
    simpl_sum = fx[0] + fx[-1] + 4.0 * odd_sum + 2.0 * even_sum

    doc = new_document()
    add_title_page(doc, {**cfg, "k": k}, 5, "Вычисление определённых интегралов методами численного интегрирования")

    h1(doc, "1. Цель работы")
    para(doc, "Изучить методы численного интегрирования: составную формулу трапеций, составную формулу "
              "Симпсона и квадратурную формулу Гаусса—Лежандра. Реализовать эти методы на языке Python, "
              "вычислить заданный определённый интеграл с заданной точностью и сравнить полученные значения "
              "с точным значением.")

    h1(doc, "2. Постановка задачи и исходные данные")
    para(doc, f"Вариант: k = {k}. Вид интеграла выбирается по остатку от деления k на 3: "
              f"k mod 3 = {k % 3}. Требуется приближённо вычислить определенный интеграл")
    formula(doc, f"I = ∫_{c['interval']} ({c['expr']}) dx")
    para(doc, f"Точное значение для проверки: I_точн = {c['exact_expr']} = {exact:.10f}.")
    para(doc, "Расчётные формулы:")
    numbered(doc, [
        "Составная формула трапеций при n шагах, h = (b − a)/n, xᵢ = a + ih: "
        "I_трап ≈ h·[(f(a) + f(b))/2 + Σᵢ₌₁ⁿ⁻¹ f(xᵢ)].",
        "Составная формула Симпсона при чётном n, h = (b − a)/n: "
        "I_Симп ≈ (h/3)·[f(a) + f(b) + 4Σ_{i нечётн.} f(xᵢ) + 2Σ_{i чётн.} f(xᵢ)].",
        "Квадратурная формула Гаусса—Лежандра с n узлами tᵢ и весами Aᵢ на [−1; 1]: "
        "I_Гаусс ≈ ((b − a)/2)·Σᵢ₌₁ⁿ Aᵢ·f((a + b)/2 + ((b − a)/2)·tᵢ).",
    ])
    para(doc, "В основной части работы выбраны: для метода трапеций n = 10, для метода Симпсона n = 10 "
              "(чётное число шагов), для квадратуры Гаусса—Лежандра n = 4 узла. Дополнительно исследуется "
              "сходимость методов при увеличении n.")

    h1(doc, "3. Краткие теоретические сведения")
    h2(doc, "3.1. Формула трапеций")
    para(doc, "На каждом элементарном отрезке [xᵢ₋₁, xᵢ] график функции заменяется хордой, а площадь под "
              "графиком — площадью трапеции с основаниями f(xᵢ₋₁) и f(xᵢ) и высотой h. Суммирование площадей "
              "всех трапеций даёт составную формулу трапеций. Погрешность составной формулы:")
    formula(doc, "R_трап = I − I_трап = −(b − a)/12 · h² · f″(ξ),   ξ ∈ (a, b),   R = O(h²)")
    para(doc, "Формула точна для многочленов степени не выше первой.")
    h2(doc, "3.2. Формула Симпсона")
    para(doc, "На каждой паре соседних отрезков [x₂ₖ, x₂ₖ₊₂] график заменяется параболой, проходящей через "
              "три точки (x₂ₖ, f(x₂ₖ)), (x₂ₖ₊₁, f(x₂ₖ₊₁)), (x₂ₖ₊₂, f(x₂ₖ₊₂)). Площадь под параболой "
              "вычисляется точно; суммирование даёт составную формулу Симпсона. Число шагов n должно быть "
              "чётным. Погрешность:")
    formula(doc, "R_Симп = I − I_Симп = −(b − a)/180 · h⁴ · f⁽⁴⁾(ξ),   ξ ∈ (a, b),   R = O(h⁴)")
    para(doc, "Формула точна для многочленов степени не выше третьей. Для её применения требуется "
              "достаточная гладкость функции (f ∈ C⁴[a, b]).")
    h2(doc, "3.3. Квадратура Гаусса—Лежандра")
    para(doc, "Узлы tᵢ и веса Aᵢ выбираются специальным образом (как корни многочлена Лежандра степени n и "
              "соответствующие веса), чтобы квадратурная формула была точна для многочленов максимально "
              "возможной степени 2n − 1. На отрезке [a, b] используется линейная замена переменной "
              "x = (a + b)/2 + ((b − a)/2)·t. Для n = 4 узлы и веса на [−1; 1] известны:")
    formula(doc, "t₁,₂ ≈ ±0.8611363116, A₁,₂ ≈ 0.3478548451;   "
                 "t₃,₄ ≈ ±0.3399810436, A₃,₄ ≈ 0.6521451549")
    para(doc, "При n = 4 формула Гаусса—Лежандра точна для многочленов степени не выше 7, поэтому для "
              "гладких функций даёт очень высокую точность даже при небольшом числе узлов.")

    h1(doc, "4. Ход выполнения работы")
    h2(doc, "4.1. Значения функции в узлах сетки")
    para(doc, f"Для основной сетки n = {n_main} шагов: h = (b − a)/n = {h_main:.10f}. "
              "Значения функции в узлах xᵢ = a + ih приведены в таблице:")
    rows = [[row["i"], f"{row['x']:.8f}", f"{row['f']:.10f}", row["simpson_coeff"]]
            for row in nodes]
    add_table(doc, ["i", "xᵢ", "f(xᵢ)", "Коэффициент в формуле Симпсона"], rows,
              widths=[1.2, 3.2, 3.6, 5.2], font_size=9.5)

    h2(doc, "4.2. Вычисление интеграла методом трапеций")
    para(doc, f"При n = {n_main}: f(a) = f({a:g}) = {fx[0]:.10f}; f(b) = f({b:g}) = {fx[-1]:.10f}; "
              f"сумма внутренних значений Σᵢ₌₁ⁿ⁻¹ f(xᵢ) = {trap_inner:.10f}.")
    formula(doc, f"I_трап = {h_main:.8f}·(({fx[0]:.10f} + {fx[-1]:.10f})/2 + {trap_inner:.10f}) = "
                 f"{res['trapezoid']['value']:.10f}")
    para(doc, f"Точное значение: {exact:.10f}. Абсолютная погрешность: "
              f"|I_точн − I_трап| = {res['trapezoid']['abs_error']:.6e}; относительная погрешность: "
              f"{res['trapezoid']['rel_error']*100:.6f} %.")

    h2(doc, "4.3. Вычисление интеграла методом Симпсона")
    para(doc, f"При n = {n_main} (чётное): сумма значений в нечётных узлах 4·Σ f(xᵢ) = 4·{odd_sum:.10f} = "
              f"{4*odd_sum:.10f}; сумма значений в чётных внутренних узлах 2·Σ f(xᵢ) = 2·{even_sum:.10f} = "
              f"{2*even_sum:.10f}; f(a) + f(b) = {fx[0] + fx[-1]:.10f}.")
    formula(doc, f"I_Симп = {h_main:.8f}/3 · ({fx[0] + fx[-1]:.10f} + {4*odd_sum:.10f} + "
                 f"{2*even_sum:.10f}) = {res['simpson']['value']:.10f}")
    para(doc, f"Абсолютная погрешность: |I_точн − I_Симп| = {res['simpson']['abs_error']:.6e}; "
              f"относительная погрешность: {res['simpson']['rel_error']*100:.8f} %.")

    h2(doc, "4.4. Вычисление интеграла квадратурой Гаусса—Лежандра")
    gd = res["gauss_details"]
    para(doc, "Для n = 4 узла получаем:")
    mid, half = 0.5 * (a + b), 0.5 * (b - a)
    rows = []
    for i in range(len(gd["nodes_t"])):
        rows.append([i + 1, f"{gd['nodes_t'][i]:+.10f}", f"{gd['weights'][i]:.10f}",
                     f"{gd['nodes_x'][i]:.10f}", f"{f(gd['nodes_x'][i]):.10f}",
                     f"{gd['terms'][i]:.10f}"])
    add_table(doc, ["№", "tᵢ", "Aᵢ", "xᵢ = (a+b)/2 + (b−a)/2·tᵢ", "f(xᵢ)", "Aᵢ·f(xᵢ)"],
              rows, widths=[0.8, 2.3, 2.2, 3.5, 2.6, 2.5], font_size=8.5)
    formula(doc, f"I_Гаусс = (b − a)/2 · Σ Aᵢf(xᵢ) = {half:.8f} · {sum(gd['terms']):.10f} = "
                 f"{res['gauss']['value']:.10f}")
    para(doc, f"Абсолютная погрешность: |I_точн − I_Гаусс| = {res['gauss']['abs_error']:.6e}; "
              f"относительная погрешность: {res['gauss']['rel_error']*100:.8e} %.")

    h2(doc, "4.5. Сводная таблица результатов")
    rows = [
        ["Трапеции", str(res["trapezoid"]["n"]), f"{res['trapezoid']['value']:.10f}",
         f"{exact:.10f}", f"{res['trapezoid']['abs_error']:.3e}", f"{res['trapezoid']['rel_error']*100:.4f} %"],
        ["Симпсон", str(res["simpson"]["n"]), f"{res['simpson']['value']:.10f}",
         f"{exact:.10f}", f"{res['simpson']['abs_error']:.3e}", f"{res['simpson']['rel_error']*100:.6f} %"],
        ["Гаусс—Лежандр", str(res["gauss"]["n"]), f"{res['gauss']['value']:.10f}",
         f"{exact:.10f}", f"{res['gauss']['abs_error']:.3e}", f"{res['gauss']['rel_error']*100:.6f} %"],
    ]
    add_table(doc, ["Метод", "n", "Приближённое значение", "Точное значение", "Абс. погрешность", "Отн. погрешность"],
              rows, widths=[2.5, 0.8, 3.0, 3.0, 2.4, 2.4], font_size=8.5)

    h2(doc, "4.6. Исследование сходимости методов")
    conv = res["convergence"]
    para(doc, "Для проверки порядка точности вычислим интеграл при разных n. В таблицах приведены "
              "приближённые значения и модули абсолютной погрешности |I_точн − Iₙ|.")
    rows = []
    for n, val in conv["trapezoid"]:
        rows.append([str(n), f"{val:.10f}", f"{abs(val - exact):.3e}"])
    para(doc, "Метод трапеций:")
    add_table(doc, ["n", "I_трап", "|I_точн − I_трап|"], rows, widths=[2.0, 5.0, 4.5], font_size=9.5)
    rows = []
    for n, val in conv["simpson"]:
        rows.append([str(n), f"{val:.10f}", f"{abs(val - exact):.3e}"])
    para(doc, "Метод Симпсона:")
    add_table(doc, ["n", "I_Симп", "|I_точн − I_Симп|"], rows, widths=[2.0, 5.0, 4.5], font_size=9.5)
    rows = []
    for n, val in conv["gauss"]:
        rows.append([str(n), f"{val:.10f}", f"{abs(val - exact):.3e}"])
    para(doc, "Квадратура Гаусса—Лежандра:")
    add_table(doc, ["n (узлов)", "I_Гаусс", "|I_точн − I_Гаусс|"], rows, widths=[2.2, 5.0, 4.5], font_size=9.5)
    if res["simpson"]["abs_error"] < 1e-12:
        simp_text = ("Для данного подынтегрального выражения (многочлен степени 3) метод Симпсона даёт "
                     "практически точный результат уже при малых n, что согласуется с точностью формулы "
                     "для многочленов степени не выше 3.")
    else:
        simp_text = ("Погрешность метода Симпсона при увеличении n убывает существенно быстрее, чем у "
                     "трапеций (примерно в 16 раз при уменьшении шага в 2 раза), что соответствует "
                     "четвёртому порядку точности O(h⁴).")
    g_err = res["gauss"]["abs_error"]
    if g_err < 1e-12:
        gauss_text = (f"Квадратура Гаусса—Лежандра с n = {res['gauss']['n']} узлами даёт практически "
                      "машинную точность.")
    elif g_err < 1e-5:
        gauss_text = (f"Квадратура Гаусса—Лежандра с n = {res['gauss']['n']} узлами даёт очень высокую "
                      f"точность (погрешность {g_err:.3e}).")
    else:
        gauss_text = (f"Квадратура Гаусса—Лежандра с n = {res['gauss']['n']} узлами даёт погрешность "
                      f"{g_err:.3e}; при увеличении числа узлов погрешность быстро убывает, что хорошо "
                      "видно по таблице.")
    para(doc, "Из таблиц видно, что при увеличении n погрешность метода трапеций убывает примерно в 4 раза "
              "при уменьшении шага в 2 раза, что соответствует порядку O(h²). " + simp_text + " " + gauss_text)
    add_figure(doc, fig_path, "Рисунок 1 — Подынтегральная функция и узлы основной сетки", width_cm=14.0)

    h2(doc, "4.7. Код программы")
    para(doc, "Программа выбирает вариант интеграла по остатку k mod 3, реализует все три квадратурные "
              "формулы и выводит результаты и таблицу сходимости:")
    code_block(doc, code_path.read_text(encoding="utf-8"), font_size=8)

    h2(doc, "4.8. Скриншот выполнения программы")
    para(doc, "Ниже приведён скриншот реального запуска программы в консоли Windows PowerShell "
              f"для варианта k = {k}. Видны найденные значения интеграла, погрешности, таблица сходимости "
              "и узлы квадратуры Гаусса—Лежандра.")
    add_figure(doc, ROOT / "figures" / "screenshots" / "lab5_integration.png",
               "Рисунок 2 — Скриншот выполнения программы численного интегрирования", width_cm=15.5)

    h1(doc, "5. Вывод")
    para(doc, f"В работе вычислен определённый интеграл ∫_{c['interval']} ({c['expr']}) dx при k = {k}. "
              f"Точное значение равно {exact:.10f}. Метод трапеций при n = 10 дал {res['trapezoid']['value']:.10f} "
              f"(абсолютная погрешность {res['trapezoid']['abs_error']:.3e}), метод Симпсона при n = 10 — "
              f"{res['simpson']['value']:.10f} (погрешность {res['simpson']['abs_error']:.3e}), "
              f"квадратура Гаусса—Лежандра с n = 4 — {res['gauss']['value']:.10f} "
              f"(погрешность {res['gauss']['abs_error']:.3e}). Исследование сходимости согласуется с "
              "теоретическими порядками точности методов: O(h²) для трапеций и O(h⁴) для Симпсона. "
              "Для гладких подынтегральных функций методы Симпсона и Гаусса—Лежандра при выбранных "
              "параметрах дали существенно меньшую погрешность, чем метод трапеций; квадратура Гаусса "
              "при этом использует меньшее число вычислений подынтегральной функции. Метод трапеций "
              "требует существенно более мелкого шага для достижения той же точности.")
    save(doc, out_path)
    return res
