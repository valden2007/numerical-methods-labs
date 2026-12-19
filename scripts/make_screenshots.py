"""Создание скриншотов консольного выполнения программ.

Реальные stdout/stderr запусков сохраняются в results/console/*.txt,
а затем аккуратно отрисовываются в виде окна терминала
figures/screenshots/*.png и встраиваются в отчёты.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# name -> (отображаемая команда, аргументы для subprocess)
COMMANDS: dict[int, list[tuple[str, list[str]]]] = {
    2: [
        ("lab2_bisection", ["labs/lab2_root_finding/bisection.py"]),
        ("lab2_simple_iteration", ["labs/lab2_root_finding/simple_iteration.py"]),
        ("lab2_chord", ["labs/lab2_root_finding/chord.py"]),
        ("lab2_newton", ["labs/lab2_root_finding/newton.py"]),
    ],
    3: [
        ("lab3_jacobi", ["labs/lab3_slae/simple_iteration.py"]),
        ("lab3_seidel", ["labs/lab3_slae/seidel.py"]),
        ("lab3_run_all", ["labs/lab3_slae/run_all.py"]),
    ],
    4: [
        ("lab4_lagrange", ["labs/lab4_interpolation/lagrange.py"]),
        ("lab4_newton", ["labs/lab4_interpolation/newton.py"]),
        ("lab4_run_all", ["labs/lab4_interpolation/run_all.py"]),
    ],
    5: [
        ("lab5_integration", ["labs/lab5_integration/integration.py"]),
    ],
}

CONSOLE_FONT = "C:/Windows/Fonts/consola.ttf"
CONSOLE_FONT_BOLD = "C:/Windows/Fonts/consolab.ttf"
PROMPT = r"PS C:\Users\PC\numerical-methods-labs> "
BG = "#0c0c0c"
TITLE_BG = "#202020"
TAB_BG = "#2d2d2d"
TEXT = "#d4d4d4"
CMD_TEXT = "#ffffff"
PROMPT_COLOR = "#f2e87a"
DIM = "#8a8a8a"


def _font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def _wrap_by_pixels(text: str, font: ImageFont.FreeTypeFont, max_px: float) -> list[str]:
    if text == "":
        return [""]
    indent_len = len(text) - len(text.lstrip(" "))
    indent = text[:indent_len]
    words = text[indent_len:].split(" ")
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = word if not current else current + " " + word
        if font.getlength((indent if not lines else "") + candidate) <= max_px:
            current = candidate
            continue
        if current:
            lines.append((indent if not lines else "") + current)
        # слишком длинное слово разбиваем по символам
        prefix = "" if lines else indent
        while font.getlength(prefix + word) > max_px:
            cut = 1
            while cut < len(word) and font.getlength(prefix + word[:cut + 1]) <= max_px:
                cut += 1
            lines.append(prefix + word[:cut])
            word = word[cut:]
            prefix = ""
        current = word
    if current or not lines:
        lines.append((indent if not lines else "") + current)
    return lines


def _run_command(display_cmd: str, script_and_args: list[str], k: int) -> tuple[str, str]:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    env["PYTHONUTF8"] = "1"
    args = [sys.executable, "-X", "utf8", *script_and_args, "--k", str(k)]
    proc = subprocess.run(
        args, cwd=str(ROOT), capture_output=True, text=True,
        encoding="utf-8", errors="replace", env=env, timeout=120,
    )
    out = proc.stdout or ""
    if proc.stderr:
        out += ("" if out.endswith("\n") or not out else "\n") + proc.stderr
    if proc.returncode != 0:
        out += f"\n[процесс завершился с кодом {proc.returncode}]\n"
    return out.rstrip("\n"), display_cmd


def render_terminal(entries: list[tuple[str, str]], out_path: Path,
                    title: str = "Windows PowerShell") -> None:
    """entries: список (отображаемая команда, текст вывода)."""
    width = 1500
    margin_x = 26
    top = 54
    body_size = 18
    line_h = 25
    font = _font(CONSOLE_FONT, body_size)
    max_px = width - 2 * margin_x

    # Сначала подготовим строки: (текст, цвет, отступ_слева, тип)
    rows: list[tuple[str, str, int, str]] = []
    for cmd, output in entries:
        prompt_w = font.getlength(PROMPT)
        # Первая строка команды: приглашение + начало команды
        first_cmd = ""
        rest_cmd = ""
        available = max_px - prompt_w
        if font.getlength(cmd) <= available:
            first_cmd = cmd
        else:
            # переносим команду по символам
            parts = _wrap_by_pixels(cmd, font, available)
            first_cmd = parts[0]
            rest_cmd = "".join(parts[1:])
        rows.append((PROMPT + first_cmd, PROMPT_COLOR, 0, "prompt"))
        if rest_cmd:
            for line in _wrap_by_pixels(rest_cmd, font, max_px - 30):
                rows.append((line, CMD_TEXT, 30, "cmd"))
        # Вывод
        for raw_line in output.splitlines() or [""]:
            if raw_line.strip() == "":
                rows.append(("", TEXT, 0, "blank"))
            else:
                for line in _wrap_by_pixels(raw_line, font, max_px):
                    rows.append((line, TEXT, 0, "out"))
        rows.append(("", TEXT, 0, "blank"))

    text_height = sum(12 if kind == "blank" else line_h for _, _, _, kind in rows)
    height = top + 16 + text_height + 16
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)

    # Заголовок окна
    draw.rectangle([0, 0, width, 38], fill=TITLE_BG)
    draw.rounded_rectangle([12, 5, 390, 34], radius=6, fill=TAB_BG)
    draw.rectangle([24, 13, 40, 27], fill="#2671be")
    draw.text((26, 11), ">_", fill="#ffffff", font=_font(CONSOLE_FONT_BOLD, 10))
    title_font = _font(CONSOLE_FONT, 15)
    draw.text((50, 10), title, fill="#e6e6e6", font=title_font)
    # Кнопки окна
    draw.text((width - 108, 9), "—", fill="#cfcfcf", font=title_font)
    draw.text((width - 70, 8), "□", fill="#cfcfcf", font=title_font)
    draw.text((width - 34, 9), "×", fill="#cfcfcf", font=title_font)

    y = top
    for text, color, indent, kind in rows:
        if kind == "blank":
            y += 12
            continue
        if kind == "prompt":
            # рисуем приглашение отдельным цветом, остальное белым
            draw.text((margin_x, y), PROMPT, fill=PROMPT_COLOR, font=font)
            x2 = margin_x + font.getlength(PROMPT)
            draw.text((x2, y), text[len(PROMPT):], fill=CMD_TEXT, font=font)
        else:
            draw.text((margin_x + indent, y), text, fill=color, font=font)
        y += line_h

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)


def make_one(name: str, script_and_args: list[str], k: int) -> Path:
    display_cmd = "python " + " ".join(script_and_args) + f" --k {k}"
    output, _ = _run_command(display_cmd, script_and_args, k)
    text_path = ROOT / "results" / "console" / f"{name}.txt"
    text_path.parent.mkdir(parents=True, exist_ok=True)
    text_path.write_text(f"{PROMPT}{display_cmd}\n{output}\n", encoding="utf-8")
    png_path = ROOT / "figures" / "screenshots" / f"{name}.png"
    render_terminal([(display_cmd, output)], png_path,
                    title=f"{name} — Windows PowerShell")
    return png_path


def make_all(k: int, labs: list[int] | None = None) -> dict[str, Path]:
    labs = labs or [2, 3, 4, 5]
    result: dict[str, Path] = {}
    for lab in labs:
        for name, script_and_args in COMMANDS.get(lab, []):
            result[name] = make_one(name, script_and_args, k)
    return result


def screenshot_path(name: str) -> Path:
    return ROOT / "figures" / "screenshots" / f"{name}.png"


def main() -> None:
    parser = argparse.ArgumentParser(description="Скриншоты консольного выполнения программ")
    parser.add_argument("--k", type=int, default=None)
    parser.add_argument("--labs", type=int, nargs="+", default=[2, 3, 4, 5])
    args = parser.parse_args()
    from common.config import get_k
    k = get_k(args.k)
    paths = make_all(k, args.labs)
    print(f"k = {k}: создано скриншотов: {len(paths)}")
    for name, p in paths.items():
        print(f"  {name}: {p.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
