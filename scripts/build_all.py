"""Сборка всех отчётов и результатов.

Примеры:
    python scripts/build_all.py
    python scripts/build_all.py --k 7 --student "Иванов И.И." --group "24О2"
    python scripts/build_all.py --labs 2 3
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.config import CONFIG_PATH, load_config
from scripts import report_lab2, report_lab3, report_lab4, report_lab5
from scripts.docx_to_pdf import convert_all as convert_all_to_pdf

BUILDERS = {
    2: ("Lab2_root_finding_report.docx", report_lab2.build),
    3: ("Lab3_slae_report.docx", report_lab3.build),
    4: ("Lab4_interpolation_report.docx", report_lab4.build),
    5: ("Lab5_integration_report.docx", report_lab5.build),
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Сборка отчётов по всем лабораторным работам")
    parser.add_argument("--k", type=int, default=None, help="номер варианта по списку")
    parser.add_argument("--student", default=None, help="ФИО студента")
    parser.add_argument("--group", default=None, help="группа")
    parser.add_argument("--university", default=None, help="название учебного заведения")
    parser.add_argument("--department", default=None, help="кафедра/специальность/отделение")
    parser.add_argument("--teacher", default=None, help="ФИО преподавателя")
    parser.add_argument("--city", default=None, help="город")
    parser.add_argument("--year", type=int, default=None, help="год")
    parser.add_argument("--labs", type=int, nargs="+", default=[2, 3, 4, 5],
                        choices=[2, 3, 4, 5], help="номера собираемых работ (ЛР1 и ЛР6 сданы письменно)")
    parser.add_argument("--no-save-config", action="store_true", help="не сохранять параметры в config.json")
    args = parser.parse_args()

    cfg = load_config()
    updates = {
        "k": args.k, "student_name": args.student, "group": args.group,
        "university": args.university, "department": args.department,
        "teacher": args.teacher, "city": args.city, "year": args.year,
    }
    for key, val in updates.items():
        if val is not None:
            cfg[key] = val
    k = int(cfg["k"])

    if not args.no_save_config:
        with CONFIG_PATH.open("w", encoding="utf-8") as fh:
            json.dump(cfg, fh, ensure_ascii=False, indent=2)
            fh.write("\n")

    reports_dir = ROOT / "reports"
    results_dir = ROOT / "results"
    reports_dir.mkdir(exist_ok=True)
    results_dir.mkdir(exist_ok=True)

    print(f"Сборка отчётов: k = {k}, группа = {cfg.get('group')}, студент = {cfg.get('student_name')}")
    shot_dir = ROOT / "figures" / "screenshots"
    missing = [num for num in args.labs if not any(shot_dir.glob(f"lab{num}_*.png"))]
    if missing:
        print("ВНИМАНИЕ: нет скриншотов для ЛР " + ", ".join(map(str, missing)) +
              ". Запустите scripts\\capture_real_screenshots.ps1")
    for num in args.labs:
        filename, builder = BUILDERS[num]
        t0 = time.time()
        out_path = reports_dir / filename
        res = builder(k, cfg, out_path)
        # Сохраняем машиночитаемые результаты (без длинных историй итераций)
        def slim(obj):
            if isinstance(obj, dict):
                return {key: slim(val) for key, val in obj.items()
                        if key not in ("history", "steps", "node_table", "convergence",
                                       "table", "gauss_details")}
            if isinstance(obj, (list, tuple)):
                return [slim(v) for v in obj]
            if hasattr(obj, "__float__") and not isinstance(obj, (int, float, bool)):
                try:
                    return float(obj)
                except Exception:
                    return str(obj)
            return obj
        with (results_dir / f"lab{num}_result.json").open("w", encoding="utf-8") as fh:
            json.dump(slim(res), fh, ensure_ascii=False, indent=2, default=str)
            fh.write("\n")
        print(f"  ЛР №{num}: {out_path.relative_to(ROOT)}  ({time.time() - t0:.2f} с)")
    pdf_paths = convert_all_to_pdf()
    print(f"PDF-версии: {len(pdf_paths)} файлов в reports/pdf/")
    print("Готово.")


if __name__ == "__main__":
    main()
