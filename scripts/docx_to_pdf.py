"""Конвертация готовых отчётов DOCX в PDF (ReportLab).

Скрипт читает DOCX (текст, заголовки, таблицы, встроенные изображения,
листинги кода) и формирует PDF с теми же материалами и титульным листом.

Запуск:
    python scripts/docx_to_pdf.py
    python scripts/docx_to_pdf.py reports/Lab2_root_finding_report.docx
"""
from __future__ import annotations

import argparse
import io
import re
import sys
import textwrap
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, Image as RLImage, KeepTogether, PageBreak,
    PageTemplate, Paragraph as RLParagraph, Preformatted, Spacer, Table as RLTable,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

FONT_DIR = Path(matplotlib.get_data_path()) / "fonts" / "ttf"


def _register_fonts() -> None:
    fonts = {
        "DejaVuSerif": "DejaVuSerif.ttf",
        "DejaVuSerif-Bold": "DejaVuSerif-Bold.ttf",
        "DejaVuSerif-Italic": "DejaVuSerif-Italic.ttf",
        "DejaVuSerif-BoldItalic": "DejaVuSerif-BoldItalic.ttf",
        "DejaVuSansMono": "DejaVuSansMono.ttf",
        "DejaVuSansMono-Bold": "DejaVuSansMono-Bold.ttf",
    }
    for name, filename in fonts.items():
        if name not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(name, str(FONT_DIR / filename)))
    pdfmetrics.registerFontFamily(
        "DejaVuSerif", normal="DejaVuSerif", bold="DejaVuSerif-Bold",
        italic="DejaVuSerif-Italic", boldItalic="DejaVuSerif-BoldItalic",
    )
    pdfmetrics.registerFontFamily(
        "DejaVuSansMono", normal="DejaVuSansMono", bold="DejaVuSansMono-Bold",
        italic="DejaVuSansMono", boldItalic="DejaVuSansMono-Bold",
    )


_register_fonts()

PAGE_W, PAGE_H = A4
MARGIN_LEFT = 2.7 * cm
MARGIN_RIGHT = 1.4 * cm
MARGIN_TOP = 1.8 * cm
MARGIN_BOTTOM = 1.8 * cm
CONTENT_WIDTH = PAGE_W - MARGIN_LEFT - MARGIN_RIGHT

# ----------------------------- Стили -----------------------------
BODY = ParagraphStyle(
    "Body", fontName="DejaVuSerif", fontSize=10.2, leading=14.5,
    alignment=TA_JUSTIFY, firstLineIndent=1.1 * cm, spaceAfter=4.5,
)
BODY_NOINDENT = ParagraphStyle(
    "BodyNoIndent", parent=BODY, firstLineIndent=0, spaceAfter=4,
)
LIST_STYLE = ParagraphStyle(
    "List", parent=BODY, firstLineIndent=0, leftIndent=0.65 * cm,
    bulletIndent=0.25 * cm, spaceAfter=3,
)
H1 = ParagraphStyle(
    "H1", fontName="DejaVuSerif-Bold", fontSize=14.5, leading=18.5,
    alignment=TA_LEFT, spaceBefore=10, spaceAfter=6, keepWithNext=True,
)
H2 = ParagraphStyle(
    "H2", fontName="DejaVuSerif-Bold", fontSize=12.2, leading=15.5,
    alignment=TA_LEFT, spaceBefore=8, spaceAfter=4, keepWithNext=True,
)
H3 = ParagraphStyle(
    "H3", fontName="DejaVuSerif-Bold", fontSize=11.2, leading=14.5,
    alignment=TA_LEFT, spaceBefore=6, spaceAfter=3, keepWithNext=True,
)
FORMULA = ParagraphStyle(
    "Formula", fontName="DejaVuSerif", fontSize=9.8, leading=13.8,
    alignment=TA_CENTER, spaceBefore=1.5, spaceAfter=3.5,
)
CAPTION = ParagraphStyle(
    "Caption", fontName="DejaVuSerif-Italic", fontSize=9.2, leading=12.5,
    alignment=TA_CENTER, spaceBefore=2, spaceAfter=7,
)
CODE = ParagraphStyle(
    "Code", fontName="DejaVuSansMono", fontSize=6.1, leading=7.35,
    alignment=TA_LEFT, spaceBefore=3, spaceAfter=5,
    backColor=colors.HexColor("#F2F2F2"), borderPadding=(3, 3, 3, 3),
    leftIndent=1, rightIndent=1,
)
TITLE_CENTER = ParagraphStyle(
    "TitleCenter", fontName="DejaVuSerif", fontSize=11.5, leading=15.5,
    alignment=TA_CENTER,
)
TITLE_BLOCK = ParagraphStyle(
    "TitleBlock", fontName="DejaVuSerif", fontSize=10.2, leading=13.8,
    alignment=TA_LEFT, leftIndent=8.2 * cm,
)
CELL = ParagraphStyle(
    "Cell", fontName="DejaVuSerif", fontSize=7.9, leading=9.7,
    alignment=TA_CENTER, splitLongWords=1,
)
CELL_LEFT = ParagraphStyle("CellLeft", parent=CELL, alignment=TA_LEFT)
HEADER_CELL = ParagraphStyle("HeaderCell", parent=CELL, fontName="DejaVuSerif-Bold")
HEADER_LEFT = ParagraphStyle("HeaderLeft", parent=CELL_LEFT, fontName="DejaVuSerif-Bold")

CODE_LINE_LIMIT = 128


def _xml_text(text: str) -> str:
    return escape(text).replace("\n", "<br/>")


def _wrap_code(text: str, width: int = CODE_LINE_LIMIT) -> str:
    result: list[str] = []
    for line in text.splitlines():
        if len(line) <= width:
            result.append(line)
            continue
        indent_len = len(line) - len(line.lstrip(" "))
        indent = line[:indent_len]
        parts = textwrap.wrap(
            line[indent_len:], width=max(20, width - len(indent)),
            break_long_words=True, break_on_hyphens=False,
            subsequent_indent="",
        )
        if not parts:
            result.append("")
            continue
        result.append(indent + parts[0])
        for p in parts[1:]:
            result.append(" " * min(indent_len + 4, width - 20) + p)
    return "\n".join(result)


def _image_from_paragraph(p: Paragraph, doc: Document) -> RLImage | None:
    blips = p._p.xpath(".//a:blip")
    if not blips:
        return None
    rid = blips[0].get(qn("r:embed"))
    if not rid:
        return None
    blob = doc.part.related_parts[rid].blob
    with PILImage.open(io.BytesIO(blob)) as pil:
        pw, ph = pil.size
    max_w = CONTENT_WIDTH
    max_h = 22.5 * cm
    w, h = max_w, max_w * ph / pw
    if h > max_h:
        h = max_h
        w = max_h * pw / ph
    return RLImage(io.BytesIO(blob), width=w, height=h)


def _table_flowable(tbl: Table) -> RLTable:
    nrows = len(tbl.rows)
    ncols = len(tbl.columns)
    data = []
    for ri, r in enumerate(tbl.rows):
        row_data = []
        for c in r.cells:
            text = c.text.strip()
            par = c.paragraphs[0] if c.paragraphs else None
            al = par.alignment if par is not None else None
            is_center = al == WD_ALIGN_PARAGRAPH.CENTER
            if ri == 0:
                st = HEADER_CELL if is_center else HEADER_LEFT
            else:
                st = CELL if is_center else CELL_LEFT
            row_data.append(RLParagraph(_xml_text(text), st))
        data.append(row_data)

    # Ширины колонок из DOCX
    raw_widths = []
    for j in range(ncols):
        try:
            w = tbl.rows[0].cells[j].width
        except Exception:
            w = None
        raw_widths.append(float(w) if w else 1.0)
    total = sum(raw_widths) or 1.0
    col_widths = [CONTENT_WIDTH * w / total for w in raw_widths]

    table = RLTable(data, colWidths=col_widths, repeatRows=1, splitByRow=1)
    style = [
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#8A8A8A")),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#D9E2F3")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2.5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2.5),
        ("TOPPADDING", (0, 0), (-1, -1), 2.0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.0),
    ]
    table.setStyle(TableStyle(style))
    return table


def _title_page(paras: list[Paragraph]) -> list:
    texts = [p.text.strip() for p in paras if p.text.strip()]
    flowables: list = []
    if not texts:
        return flowables
    try:
        otchet_idx = next(i for i, t in enumerate(texts) if t == "ОТЧЁТ")
    except StopIteration:
        return flowables

    def center(text: str, size: float, bold: bool = False, italic: bool = False,
               space_after: float = 0) -> RLParagraph:
        st = ParagraphStyle(
            f"T{size}{bold}{italic}{space_after}", fontName="DejaVuSerif-Bold" if bold else "DejaVuSerif",
            fontSize=size, leading=size * 1.35, alignment=TA_CENTER, spaceAfter=space_after,
        )
        if italic:
            st.fontName = "DejaVuSerif-Italic"
        return RLParagraph(_xml_text(text), st)

    for t in texts[:otchet_idx]:
        flowables.append(center(t, 11.5, space_after=2))
    flowables.append(Spacer(1, 130))
    flowables.append(center(texts[otchet_idx], 20, bold=True, space_after=8))

    rest = texts[otchet_idx + 1:]
    if not rest:
        return flowables
    # После "ОТЧЁТ": строка "по лабораторной работе...", тема, вариант,
    # блок исполнителя и последняя строка город/год.
    city = rest[-1]
    middle = rest[:-1]
    if middle:
        flowables.append(center(middle[0], 13.5, space_after=8))
    if len(middle) > 1:
        flowables.append(center(middle[1], 13.5, bold=True, space_after=8))
    if len(middle) > 2:
        flowables.append(center(middle[2], 11.5, space_after=0))
    flowables.append(Spacer(1, 95))
    block_lines = middle[3:] if len(middle) > 3 else []
    for line in block_lines:
        flowables.append(RLParagraph(_xml_text(line), TITLE_BLOCK))
    flowables.append(Spacer(1, 120))
    flowables.append(center(city, 11.5))
    return flowables


def _footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Helvetica", 8.5)
    canvas.setFillGray(0.3)
    canvas.drawCentredString(PAGE_W / 2, 1.0 * cm, str(doc.page))
    canvas.restoreState()


def convert_docx(docx_path: str | Path, pdf_path: str | Path) -> Path:
    docx_path = Path(docx_path)
    pdf_path = Path(pdf_path)
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    doc = Document(str(docx_path))

    doc_tpl = BaseDocTemplate(
        str(pdf_path), pagesize=A4,
        leftMargin=MARGIN_LEFT, rightMargin=MARGIN_RIGHT,
        topMargin=MARGIN_TOP, bottomMargin=MARGIN_BOTTOM,
        title=docx_path.stem, author="Лугов Яромир Геннадьевич",
    )
    frame = Frame(
        MARGIN_LEFT, MARGIN_BOTTOM, CONTENT_WIDTH,
        PAGE_H - MARGIN_TOP - MARGIN_BOTTOM, id="normal",
        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0,
    )
    doc_tpl.addPageTemplates([PageTemplate(id="page", frames=[frame], onPage=_footer)])

    body_children = list(doc.element.body.iterchildren())
    title_paras: list[Paragraph] = []
    body_start = 0
    found_first_break = False
    # Отделяем титульный лист (до первого page break)
    for idx, child in enumerate(body_children):
        if child.tag == qn("w:p"):
            p = Paragraph(child, doc)
            has_break = bool(p._p.xpath('.//w:br[@w:type="page"]'))
            if not found_first_break:
                if has_break:
                    found_first_break = True
                    body_start = idx + 1
                    break
                title_paras.append(p)
        elif child.tag == qn("w:tbl") and not found_first_break:
            # таблиц на титульном листе нет
            pass
    if not found_first_break:
        body_start = 0
        title_paras = []

    story: list = []
    if title_paras:
        story.extend(_title_page(title_paras))
        story.append(PageBreak())

    # Тело отчёта (в исходном порядке: параграфы и таблицы)
    elements = body_children[body_start:]
    i = 0
    while i < len(elements):
        child = elements[i]
        tag = child.tag
        if tag == qn("w:tbl"):
            tbl = Table(child, doc)
            story.append(Spacer(1, 4))
            story.append(_table_flowable(tbl))
            story.append(Spacer(1, 5))
            i += 1
            continue
        if tag != qn("w:p"):
            i += 1
            continue

        p = Paragraph(child, doc)
        text = p.text.strip()
        style_name = p.style.name if p.style is not None else ""

        # Разрыв страницы
        has_break = bool(p._p.xpath('.//w:br[@w:type="page"]'))
        if has_break:
            story.append(PageBreak())
            i += 1
            continue

        # Картинка?
        img = _image_from_paragraph(p, doc)
        if img is not None:
            caption = None
            next_idx = i + 1
            if next_idx < len(elements) and elements[next_idx].tag == qn("w:p"):
                np = Paragraph(elements[next_idx], doc)
                if np.text.strip().startswith("Рисунок"):
                    caption = RLParagraph(_xml_text(np.text.strip()), CAPTION)
                    i += 1
            if caption is not None:
                story.append(KeepTogether([img, caption]))
            else:
                story.append(img)
            i += 1
            continue

        if not text:
            i += 1
            continue

        if style_name == "Heading 1":
            story.append(RLParagraph(_xml_text(text), H1))
        elif style_name == "Heading 2":
            story.append(RLParagraph(_xml_text(text), H2))
        elif style_name == "Heading 3":
            story.append(RLParagraph(_xml_text(text), H3))
        elif text.startswith("Рисунок "):
            story.append(RLParagraph(_xml_text(text), CAPTION))
        else:
            # Код: шрифт Courier New / моноширинный
            is_code = bool(p.runs and (p.runs[0].font.name in ("Courier New", "DejaVuSansMono")))
            if is_code:
                code_text = _wrap_code(p.text.rstrip("\n"))
                story.append(Preformatted(code_text, CODE))
            elif p.alignment == WD_ALIGN_PARAGRAPH.CENTER:
                story.append(RLParagraph(_xml_text(text), FORMULA))
            elif text.startswith("• ") or re.match(r"^\d+\)\s", text):
                story.append(RLParagraph(_xml_text(text), LIST_STYLE))
            else:
                story.append(RLParagraph(_xml_text(text), BODY))
        i += 1

    doc_tpl.build(story)
    return pdf_path


def convert_all() -> list[Path]:
    out_dir = ROOT / "reports" / "pdf"
    out_dir.mkdir(parents=True, exist_ok=True)
    results: list[Path] = []
    for name in [
        "Lab2_root_finding_report",
        "Lab3_slae_report",
        "Lab4_interpolation_report",
        "Lab5_integration_report",
    ]:
        src = ROOT / "reports" / f"{name}.docx"
        if src.exists():
            results.append(convert_docx(src, out_dir / f"{name}.pdf"))
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Конвертация отчётов DOCX в PDF")
    parser.add_argument("files", nargs="*", help="DOCX-файлы (по умолчанию все отчёты)")
    args = parser.parse_args()
    if args.files:
        out_paths = []
        for f in args.files:
            src = Path(f)
            dst = src.with_suffix(".pdf")
            out_paths.append(convert_docx(src, dst))
    else:
        out_paths = convert_all()
    for p in out_paths:
        print("PDF:", p)


if __name__ == "__main__":
    main()
