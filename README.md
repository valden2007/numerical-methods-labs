# Численные методы — лабораторные работы №2–№5 (отчёты на 4 балла)

**Репозиторий:** https://github.com/valden2007/numerical-methods-labs  
**Сайт с отчётами (GitHub Pages):** https://valden2007.github.io/numerical-methods-labs/  
**Локальная папка:** `C:\Users\PC\numerical-methods-labs`

Лабораторные работы **№1 и №6 сданы письменно** и в этот репозиторий не входят.
В репозитории выполнены **4 работы с программами на Python**:

| № | Лабораторная работа | Отчёт DOCX | Отчёт PDF | Скриншоты выполнения |
|---|---|---|---|---|
| 2 | Методы уточнения корней: бисекция, простая итерация, хорды, Ньютон | `reports/Lab2_root_finding_report.docx` | `reports/pdf/Lab2_root_finding_report.pdf` | `figures/screenshots/lab2_*.png` |
| 3 | Решение СЛАУ методами простой итерации (Якоби) и Зейделя | `reports/Lab3_slae_report.docx` | `reports/pdf/Lab3_slae_report.pdf` | `figures/screenshots/lab3_*.png` |
| 4 | Интерполирование функций многочленами Лагранжа и Ньютона | `reports/Lab4_interpolation_report.docx` | `reports/pdf/Lab4_interpolation_report.pdf` | `figures/screenshots/lab4_*.png` |
| 5 | Численное интегрирование: трапеции, Симпсон, Гаусс—Лежандр | `reports/Lab5_integration_report.docx` | `reports/pdf/Lab5_integration_report.pdf` | `figures/screenshots/lab5_*.png` |

## Вариант и титульные листы

В `config.json` установлено:

- **k = 10**
- **Студент:** Лугов Яромир Геннадьевич
- **Группа:** 15ИСиП24:02
- **Учебное заведение:** Хекслет колледж
- **Специальность:** Информационные системы и программирование
- **Преподаватель:** София Скрипникова
- **Город:** Москва, 2026

## Что есть в каждом отчёте

- титульный лист;
- цель работы, постановка задачи и исходные данные варианта;
- краткие теоретические сведения с формулами;
- подробный ход выполнения работы;
- **скриншоты реального выполнения программ в консоли** (встроены в отчёт и лежат отдельно в `figures/screenshots/`);
- полные листинги программ;
- таблицы результатов и промежуточных вычислений;
- графики (функции, сходимости, интерполяции, подынтегральной функции);
- итоговый вывод.

Скриншоты — **настоящие снимки экрана Windows Terminal** с реальным запуском команд
(`python labs/... --k 10`) и выводом программ. В кадре только окно терминала (без рабочего стола,
браузера и чата). Они лежат в `figures/screenshots/*.png` и встроены в отчёты DOCX.
Пересоздать их на рабочем столе Windows можно скриптом `scripts/capture_real_screenshots.ps1`.

## Структура репозитория

```text
numerical-methods-labs/
├── config.json                  # вариант k, ФИО, группа, вуз, преподаватель, город
├── reports/                     # готовые отчёты DOCX (ЛР2–ЛР5)
│   └── pdf/                     # те же отчёты в PDF (для отправки преподавателю)
├── figures/
│   ├── lab2_function.png
│   ├── lab2_convergence.png
│   ├── lab3_convergence.png
│   ├── lab4_interpolation.png
│   ├── lab5_integral.png
│   └── screenshots/             # настоящие скриншоты запуска в Windows Terminal (PNG)
├── labs/
│   ├── lab2_root_finding/       # bisection.py, simple_iteration.py, chord.py, newton.py
│   ├── lab3_slae/               # simple_iteration.py, seidel.py
│   ├── lab4_interpolation/      # lagrange.py, newton.py, task_data.py
│   └── lab5_integration/        # integration.py
├── results/
│   └── lab2_result.json … lab5_result.json
├── scripts/                     # сборка отчётов и съёмка реальных скриншотов
├── tests/                       # автоматические проверки расчётов
├── requirements.txt
└── README.md
```

## Пересборка отчётов и скриншотов

```powershell
cd C:\Users\PC\numerical-methods-labs
pip install -r requirements.txt

# Пересобрать всё под текущий config.json (k=10, Лугов Яромир Геннадьевич):
python scripts/build_all.py

# Или явно указать параметры:
python scripts/build_all.py --k 10 `
  --student "Лугов Яромир Геннадьевич" `
  --group "15ИСиП24:02" `
  --university "Хекслет колледж" `
  --department "Специальность: Информационные системы и программирование" `
  --teacher "София Скрипникова" `
  --city "Москва"

# Только настоящие скриншоты (на пару секунд откроется Windows Terminal):
powershell -NoProfile -ExecutionPolicy Bypass -File scripts\capture_real_screenshots.ps1 -K 10
```

После `build_all.py` обновляются `reports/*.docx`, PDF-копии в `reports/pdf/*.pdf`
и `results/lab*_result.json`; реальные скриншоты `figures/screenshots/*.png` уже лежат в репозитории.

Только PDF из готовых DOCX:

```powershell
python scripts/docx_to_pdf.py
```

## Запуск программ вручную

```powershell
python labs/lab2_root_finding/bisection.py --k 10
python labs/lab2_root_finding/simple_iteration.py --k 10
python labs/lab2_root_finding/chord.py --k 10
python labs/lab2_root_finding/newton.py --k 10
python labs/lab2_root_finding/run_all.py --k 10

python labs/lab3_slae/simple_iteration.py --k 10
python labs/lab3_slae/seidel.py --k 10
python labs/lab3_slae/run_all.py --k 10

python labs/lab4_interpolation/lagrange.py --k 10
python labs/lab4_interpolation/newton.py --k 10
python labs/lab4_interpolation/run_all.py --k 10

python labs/lab5_integration/integration.py --k 10
```

## Проверка тестами

```powershell
python -m unittest discover -s tests -v
```

## Результаты при `k = 10`

| Работа | Основной результат |
|---|---|
| ЛР2 | \(x^*\approx 1.1580849230\); итераций: бисекция — 20, МПИ — 28, хорды — 10, Ньютон — 6 |
| ЛР3 | \(x\approx(1.58139544;\ 2.62790691;\ 3.55813953)\); итераций: Якоби — 12, Зейдель — 6 |
| ЛР4 | \(x^*=3.3\); \(L_3(x^*)=P_3(x^*)\approx 13.4266\) |
| ЛР5 | \(\int_0^2(x^3+10x+1)\,dx=26\); трапеции (\(n=10\)) — \(26.04\), Симпсон (\(n=10\)) — \(26\), Гаусс (\(n=4\)) — \(26\) |
