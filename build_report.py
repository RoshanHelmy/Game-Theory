"""Build the merged project PDF from docs/final_report.md."""
import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, PageTemplate,
                                PageBreak, Paragraph, Spacer, Table, TableStyle)

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "docs" / "final_report.md"
DEST = ROOT / "docs" / "final_report.pdf"


def inline(text):
    text = html.escape(text.strip(), quote=False)
    text = re.sub(r"`([^`]+)`", r"<font name='ProjectMono'>\1</font>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
    text = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r"<link href='\2'>\1</link>", text)
    return text


def cell_text(value):
    return Paragraph(inline(value), STYLES["BodyText"])


def build():
    fonts = Path("C:/Windows/Fonts")
    pdfmetrics.registerFont(TTFont("ProjectSans", str(fonts / "arial.ttf")))
    pdfmetrics.registerFont(TTFont("ProjectSans-Bold", str(fonts / "arialbd.ttf")))
    pdfmetrics.registerFont(TTFont("ProjectMono", str(fonts / "consola.ttf")))
    global STYLES
    STYLES = getSampleStyleSheet()
    STYLES["BodyText"].fontName = "ProjectSans"
    STYLES["BodyText"].fontSize = 9
    STYLES["BodyText"].leading = 12
    STYLES["BodyText"].spaceAfter = 5
    STYLES.add(ParagraphStyle(name="TitleProject", parent=STYLES["Title"], fontName="ProjectSans-Bold",
                              fontSize=23, leading=29, alignment=TA_CENTER, spaceAfter=20))
    for level, size in ((1, 17), (2, 13), (3, 10.5)):
        STYLES.add(ParagraphStyle(name=f"Heading{level}Project", parent=STYLES[f"Heading{level}"],
                                  fontName="ProjectSans-Bold", fontSize=size, leading=size + 3,
                                  spaceBefore=12, spaceAfter=7, keepWithNext=True))

    def footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("ProjectSans", 8)
        canvas.setFillColor(colors.HexColor("#555555"))
        canvas.drawString(20 * mm, 12 * mm, "Smart Traffic Control | Game Theory Final Project")
        canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, str(doc.page))
        canvas.restoreState()

    doc = BaseDocTemplate(str(DEST), pagesize=A4, rightMargin=20 * mm, leftMargin=20 * mm,
                          topMargin=18 * mm, bottomMargin=20 * mm, title="Smart Traffic Control: Game Theory Project")
    frame = Frame(doc.leftMargin, doc.bottomMargin, doc.width, doc.height, id="main")
    doc.addPageTemplates([PageTemplate(id="report", frames=frame, onPage=footer)])
    lines = SOURCE.read_text(encoding="utf-8-sig").splitlines()
    story, paragraph, i = [], [], 0

    def flush():
        if paragraph:
            story.append(Paragraph(inline(" ".join(paragraph)), STYLES["BodyText"]))
            paragraph.clear()

    while i < len(lines):
        line = lines[i].strip()
        if not line:
            flush(); i += 1; continue
        if line.startswith("# "):
            flush()
            style = "TitleProject" if not story else "Heading1Project"
            story.append(Paragraph(inline(line[2:]), STYLES[style])); i += 1; continue
        if line.startswith("## ") or line.startswith("### "):
            flush(); level = len(line) - len(line.lstrip("#"))
            story.append(Paragraph(inline(line[level + 1:]), STYLES[f"Heading{level}Project"]))
            i += 1; continue
        if line.startswith("!["):
            flush()
            match = re.match(r"!\[([^]]*)\]\(([^)]+)\)", line)
            if match:
                path = (SOURCE.parent / match.group(2)).resolve()
                if path.exists():
                    picture = Image(str(path))
                    scale = min((doc.width - 8 * mm) / picture.imageWidth,
                                85 * mm / picture.imageHeight, 1)
                    picture.drawWidth *= scale; picture.drawHeight *= scale
                    picture.hAlign = "CENTER"; story.extend([Spacer(1, 4), picture,
                                                             Paragraph(inline(match.group(1)), STYLES["BodyText"])])
            i += 1; continue
        if line.startswith("|"):
            flush(); table_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip()); i += 1
            matrix = []
            for n, row in enumerate(table_lines):
                cells = [c.strip() for c in row.strip("|").split("|")]
                if n == 1 and all(re.fullmatch(r":?-{3,}:?", c) for c in cells):
                    continue
                matrix.append([cell_text(c) for c in cells])
            if matrix:
                widths = [(doc.width / len(matrix[0]))] * len(matrix[0])
                table = Table(matrix, colWidths=widths, repeatRows=1, hAlign="LEFT")
                table.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e7edf5")),
                    ("FONTNAME", (0, 0), (-1, 0), "ProjectSans-Bold"),
                    ("GRID", (0, 0), (-1, -1), .35, colors.HexColor("#aab4c0")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 5),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 5),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]))
                story.extend([table, Spacer(1, 6)])
            continue
        if line.startswith("- ") or re.match(r"\d+\. ", line):
            flush()
            text = re.sub(r"^(?:- |\d+\. )", "", line)
            story.append(Paragraph("&#8226; " + inline(text), STYLES["BodyText"]))
            i += 1; continue
        paragraph.append(line); i += 1
    flush()
    doc.build(story)
    print(DEST)


if __name__ == "__main__":
    build()
