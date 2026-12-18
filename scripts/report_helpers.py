"""Вспомогательные функции для сборки отчётов DOCX."""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

FONT = "Times New Roman"
CODE_FONT = "Courier New"


def _set_run_font(run, name: str = FONT, size: float = 12, bold: bool = False,
                  italic: bool = False, color: RGBColor | None = None) -> None:
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color
    r_pr = run._element.get_or_add_rPr()
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.append(r_fonts)
    r_fonts.set(qn("w:ascii"), name)
    r_fonts.set(qn("w:hAnsi"), name)
    r_fonts.set(qn("w:eastAsia"), name)
    r_fonts.set(qn("w:cs"), name)


def _set_style_font(style, name: str = FONT, size: float = 12, bold: bool | None = None) -> None:
    style.font.name = name
    style.font.size = Pt(size)
    if bold is not None:
        style.font.bold = bold
    r_pr = style.element.get_or_add_rPr()
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.append(r_fonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        r_fonts.set(qn(attr), name)


def _shade(element, fill: str) -> None:
    """Добавить заливку к pPr или tcPr."""
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    element.append(shd)


def new_document() -> Document:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(1.5)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)

    normal = doc.styles["Normal"]
    _set_style_font(normal, FONT, 12)
    pf = normal.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(0)
    pf.first_line_indent = Cm(1.25)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    for style_name, size in (("Heading 1", 16), ("Heading 2", 14), ("Heading 3", 13)):
        st = doc.styles[style_name]
        _set_style_font(st, FONT, size, bold=True)
        st.font.color.rgb = RGBColor(0, 0, 0)
        st.font.italic = False
        st.paragraph_format.first_line_indent = Cm(0)
        st.paragraph_format.space_before = Pt(12)
        st.paragraph_format.space_after = Pt(6)
        st.paragraph_format.line_spacing = 1.15
        st.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        st.paragraph_format.keep_with_next = True

    # Нумерация страниц в нижнем колонтитуле
    footer = sec.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr)
    run._r.append(fld_char2)
    _set_run_font(run, FONT, 10)
    return doc


def add_title_page(doc: Document, cfg: dict, lab_number: int, title: str) -> None:
    def centered(text: str, size: float = 12, bold: bool = False, space_after: float = 0,
                 italic: bool = False) -> None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_after = Pt(space_after)
        r = p.add_run(text)
        _set_run_font(r, FONT, size, bold=bold, italic=italic)

    university = cfg.get("university") or "________________________________________"
    teacher = cfg.get("teacher") or "____________________"
    student = cfg.get("student_name") or "____________________"
    group = cfg.get("group") or "24О2"
    year = cfg.get("year", 2026)

    centered(university, 12)
    department = cfg.get("department") or "Кафедра ________________________________"
    centered(department, 12, space_after=6)
    for _ in range(5):
        centered("", 12)
    centered("ОТЧЁТ", 20, bold=True, space_after=6)
    centered(f"по лабораторной работе № {lab_number}", 14, space_after=10)
    centered(title, 14, bold=True, space_after=6)
    centered(f"Вариант: k = {cfg.get('k', 1)}", 12, space_after=0)
    for _ in range(4):
        centered("", 12)

    # Правый блок
    for text in (
        f"Выполнил: студент группы {group}",
        student,
        f"Проверил: {teacher}",
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.left_indent = Cm(9.0)
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        _set_run_font(r, FONT, 12)

    for _ in range(5):
        centered("", 12)
    city = cfg.get("city") or ""
    centered(f"{city} {year}".strip(), 12)
    doc.add_page_break()


def h1(doc: Document, text: str) -> None:
    doc.add_heading(text, level=1)


def h2(doc: Document, text: str) -> None:
    doc.add_heading(text, level=2)


def h3(doc: Document, text: str) -> None:
    doc.add_heading(text, level=3)


def para(doc: Document, text: str = "", *, bold: bool = False, italic: bool = False,
         size: float = 12, align: str = "justify", first_line: bool = True,
         space_after: float = 6, space_before: float = 0, line_spacing: float = 1.5) -> None:
    p = doc.add_paragraph()
    p.alignment = {
        "justify": WD_ALIGN_PARAGRAPH.JUSTIFY,
        "center": WD_ALIGN_PARAGRAPH.CENTER,
        "left": WD_ALIGN_PARAGRAPH.LEFT,
        "right": WD_ALIGN_PARAGRAPH.RIGHT,
    }[align]
    pf = p.paragraph_format
    pf.first_line_indent = Cm(1.25) if first_line else Cm(0)
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(space_before)
    pf.line_spacing = line_spacing
    r = p.add_run(text)
    _set_run_font(r, FONT, size, bold=bold, italic=italic)


def formula(doc: Document, text: str, *, space_after: float = 4, space_before: float = 2) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(space_before)
    pf.line_spacing = 1.15
    r = p.add_run(text)
    _set_run_font(r, FONT, 12, italic=False)


def bullets(doc: Document, items: list[str], *, size: float = 12) -> None:
    for item in items:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = p.paragraph_format
        pf.left_indent = Cm(0.75)
        pf.first_line_indent = Cm(-0.35)
        pf.space_after = Pt(3)
        pf.line_spacing = 1.15
        r = p.add_run("• " + item)
        _set_run_font(r, FONT, size)


def numbered(doc: Document, items: list[str], *, size: float = 12) -> None:
    for i, item in enumerate(items, 1):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = p.paragraph_format
        pf.left_indent = Cm(0.85)
        pf.first_line_indent = Cm(-0.5)
        pf.space_after = Pt(3)
        pf.line_spacing = 1.15
        r = p.add_run(f"{i}) " + item)
        _set_run_font(r, FONT, size)


def code_block(doc: Document, code: str, *, font_size: float = 8.5) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.first_line_indent = Cm(0)
    pf.left_indent = Cm(0)
    pf.space_after = Pt(6)
    pf.space_before = Pt(3)
    pf.line_spacing = 1.0
    p_pr = p._p.get_or_add_pPr()
    _shade(p_pr, "F2F2F2")
    lines = code.rstrip("\n").splitlines()
    for i, line in enumerate(lines):
        r = p.add_run(line if line else " ")
        _set_run_font(r, CODE_FONT, font_size)
        if i < len(lines) - 1:
            r.add_break()


def add_table(doc: Document, headers: list[str], rows: list[list], *,
              widths: list[float] | None = None, font_size: float = 10,
              align: str | list[str] = "center", header_fill: str = "D9E2F3") -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = widths is None

    # Повтор шапки на новых страницах
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)

    if isinstance(align, str):
        aligns = [align] * len(headers)
    else:
        aligns = align

    def fill_cell(cell, text, bold=False, header=False, col_idx=0):
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = {
            "left": WD_ALIGN_PARAGRAPH.LEFT,
            "center": WD_ALIGN_PARAGRAPH.CENTER,
            "right": WD_ALIGN_PARAGRAPH.RIGHT,
        }[aligns[col_idx]]
        pf = p.paragraph_format
        pf.first_line_indent = Cm(0)
        pf.space_after = Pt(0)
        pf.space_before = Pt(0)
        pf.line_spacing = 1.0
        r = p.add_run(str(text))
        _set_run_font(r, FONT, font_size, bold=bold)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        if header:
            tc_pr = cell._tc.get_or_add_tcPr()
            _shade(tc_pr, header_fill)

    for j, head in enumerate(headers):
        fill_cell(table.rows[0].cells[j], head, bold=True, header=True, col_idx=j)
    for row in rows:
        cells = table.add_row().cells
        for j, val in enumerate(row):
            fill_cell(cells[j], val, bold=False, header=False, col_idx=j)
    if widths:
        for j, w in enumerate(widths):
            for row in table.rows:
                row.cells[j].width = Cm(w)
    # Небольшой отступ после таблицы
    para(doc, "", first_line=False, space_after=0, line_spacing=1.0)


def add_figure(doc: Document, image_path: str | Path, caption: str = "",
               width_cm: float = 15.0) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(str(image_path), width=Cm(width_cm))
    if caption:
        p2 = doc.add_paragraph()
        p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p2.paragraph_format.first_line_indent = Cm(0)
        p2.paragraph_format.space_after = Pt(8)
        p2.paragraph_format.line_spacing = 1.0
        r = p2.add_run(caption)
        _set_run_font(r, FONT, 11, italic=True)


def page_break(doc: Document) -> None:
    doc.add_page_break()


def save(doc: Document, path: str | Path) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(path))
