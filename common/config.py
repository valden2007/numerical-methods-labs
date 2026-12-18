"""Загрузка индивидуальных параметров из config.json."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config.json"


def load_config(path: Path | str | None = None) -> dict:
    """Вернуть содержимое config.json (с разумными значениями по умолчанию)."""
    p = Path(path) if path is not None else CONFIG_PATH
    data = {
        "k": 1,
        "student_name": "____________________",
        "group": "24О2",
        "university": "____________________",
        "department": "",
        "teacher": "____________________",
        "city": "",
        "year": 2026,
    }
    if p.exists():
        with p.open("r", encoding="utf-8") as fh:
            data.update(json.load(fh))
    return data


def get_k(value: int | None = None) -> int:
    """Вернуть k: аргумент командной строки имеет приоритет над config.json."""
    if value is not None:
        return int(value)
    return int(load_config()["k"])
