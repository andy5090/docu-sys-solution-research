"""Export the ontology operations design using the existing DOCX dependency."""
from __future__ import annotations

import argparse
import re
from datetime import datetime, timezone
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Cm, Pt, RGBColor
from docx.oxml.ns import qn

from export_docx import element, inline

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs/현업_적용형_온톨로지_운영_설계안.md"
FONT = "Noto Sans KR"


def add_table(doc, lines):
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    rows = [row for row in rows if not all(re.fullmatch(r":?-+:?", cell) for cell in row)]
    if any(len(row) != 3 for row in rows):
        raise ValueError("Expected three columns")
    widths = [3.2, 6.3, 7.1]
    table = doc.add_table(rows=0, cols=3)
    table.autofit = False
    borders = element("tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        borders.append(element(side, val="single", sz=4, color="D9D9D9"))
    table._tbl.tblPr.append(borders)
    for col, width in zip(table.columns, widths):
        col.width = Cm(width)
    for index, values in enumerate(rows):
        row = table.add_row()
        row._tr.get_or_add_trPr().append(element("cantSplit"))
        if index == 0:
            row._tr.get_or_add_trPr().append(element("tblHeader"))
        for cell, value, width in zip(row.cells, values, widths):
            cell.width = Cm(width)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            properties = cell._tc.get_or_add_tcPr()
            margins = element("tcMar")
            for side in ("top", "bottom", "left", "right"):
                margins.append(element(side, w=90, type="dxa"))
            properties.append(margins)
            properties.append(element("shd", fill="203D55" if index == 0 else "F3F6F8" if index % 2 == 0 else "FFFFFF"))
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(1)
            paragraph.paragraph_format.line_spacing = Pt(13.5)
            inline(paragraph, value)
            for run in paragraph.runs:
                run.font.size = Pt(9.5)
                if index == 0:
                    run.bold = True
                    run.font.color.rgb = RGBColor(255, 255, 255)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    args = parser.parse_args()
    text = args.source.read_text(encoding="utf-8")
    visual_document = bool(re.search(r"^!\[", text, re.MULTILINE))
    date_match = re.search(r"기준일: (\d{4}-\d{2}-\d{2})", text)
    if date_match is None:
        raise ValueError("Source must include 기준일: YYYY-MM-DD")
    document_date = datetime.strptime(date_match[1], "%Y-%m-%d").replace(tzinfo=timezone.utc)
    doc = Document()
    for border in doc.styles.element.xpath(".//w:pBdr"):
        border.getparent().remove(border)
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21), Cm(29.7)
    section.top_margin, section.bottom_margin = Cm(1.8), Cm(1.8)
    section.left_margin, section.right_margin = Cm(2.2), Cm(2.2)
    section.footer_distance = Cm(.8)
    for name in ("Normal", "Title", "Heading 1", "Heading 2", "List Bullet"):
        style = doc.styles[name]
        style.font.name = FONT
        style.font.color.rgb = RGBColor(0, 0, 0)
        props = style.element.get_or_add_rPr()
        props.rFonts.set(qn("w:eastAsia"), FONT)
        for attribute in ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme"):
            props.rFonts.attrib.pop(qn(f"w:{attribute}"), None)
        props.append(element("lang", val="ko-KR", eastAsia="ko-KR"))
        style.paragraph_format.widow_control = True
        style.element.get_or_add_pPr().append(element("snapToGrid", val=0))
    normal = doc.styles["Normal"]
    normal.font.size = Pt(11 if visual_document else 10.5)
    normal.paragraph_format.line_spacing = Pt(16.5 if visual_document else 15.5)
    normal.paragraph_format.space_after = Pt(6)
    for name, size in (("Title", 24), ("Heading 1", 17), ("Heading 2", 12)):
        style = doc.styles[name]
        style.font.size = Pt(size)
        style.font.bold = True
        style.paragraph_format.line_spacing = Pt(size * 1.35)
        style.paragraph_format.space_before = Pt(8)
        style.paragraph_format.space_after = Pt(8)
        style.paragraph_format.keep_with_next = True
    footer = section.footer.paragraphs[0]
    footer.alignment = 2
    footer.add_run(f"{document_date:%Y-%m-%d}  |  ").font.size = Pt(8)
    footer._p.append(element("fldSimple", instr="PAGE"))
    doc.core_properties.title = text.splitlines()[0][2:]
    doc.core_properties.subject = next(line for line in text.splitlines()[1:] if line.strip())
    doc.core_properties.author = ""
    doc.core_properties.language = "ko-KR"
    doc.core_properties.created = document_date
    doc.core_properties.modified = doc.core_properties.created
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index].strip()
        if line.startswith("|"):
            block = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                block.append(lines[index])
                index += 1
            add_table(doc, block)
            continue
        picture = re.fullmatch(r"!\[([^]]+)\]\(([^)]+)\)", line)
        if picture:
            paragraph = doc.add_paragraph()
            paragraph.paragraph_format.line_spacing = 1
            paragraph.paragraph_format.keep_with_next = True
            shape = paragraph.add_run().add_picture(str(args.source.parent / picture[2]), width=Cm(16.6))
            shape._inline.docPr.set("descr", picture[1])
            caption = doc.add_paragraph()
            caption.paragraph_format.space_after = Pt(10)
            run = caption.add_run(picture[1])
            run.font.size = Pt(9)
            run.font.color.rgb = RGBColor.from_string("536873")
        elif line == "<!-- pagebreak -->":
            doc.add_page_break()
        elif line.startswith("# "):
            doc.add_paragraph(line[2:], "Title")
        elif line.startswith("## "):
            doc.add_paragraph(line[3:], "Heading 1")
        elif line.startswith("### "):
            doc.add_paragraph(line[4:], "Heading 2")
        elif line:
            inline(doc.add_paragraph(), line)
        index += 1
    output = args.source.with_suffix(".docx")
    doc.save(output)
    print(f"Saved {output} ({output.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
