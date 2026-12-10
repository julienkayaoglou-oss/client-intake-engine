"""
Turns the meeting brief (Markdown text) into a clean one-page PDF the advisor can print.
No AI here: just layout with the reportlab library.
"""
import io
import re

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

NAVY = colors.HexColor("#0e3d7e")
GOLD = colors.HexColor("#b08d57")

_styles = getSampleStyleSheet()
H1 = ParagraphStyle("h1", parent=_styles["Title"], fontSize=17, textColor=NAVY, alignment=0, spaceAfter=4)
H2 = ParagraphStyle("h2", parent=_styles["Heading2"], fontSize=11.5, textColor=NAVY, spaceBefore=8, spaceAfter=3)
BODY = ParagraphStyle("body", parent=_styles["BodyText"], fontSize=8.8, leading=11.6)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=7.8, textColor=colors.grey)


def _inline(text: str) -> str:
    """Markdown bold/italic -> reportlab tags."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.+?)\*", r"<i>\1</i>", text)
    return text


def brief_to_pdf(markdown: str) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
                            topMargin=12 * mm, bottomMargin=12 * mm, title="First meeting brief")
    story, table_rows = [], []

    def flush_table():
        if not table_rows:
            return
        t = Table([[Paragraph(_inline(c), BODY) for c in r] for r in table_rows], colWidths=[95 * mm, 60 * mm])
        t.setStyle(TableStyle([
            ("LINEBELOW", (0, 0), (-1, 0), 0.8, NAVY),
            ("LINEBELOW", (0, 1), (-1, -1), 0.3, colors.lightgrey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ]))
        story.append(t)
        table_rows.clear()

    for raw in markdown.splitlines():
        line = raw.strip()
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if not all(set(c) <= set("-: ") for c in cells):
                table_rows.append(cells)
            continue
        flush_table()
        if not line:
            continue
        if line.startswith("# "):
            story.append(Paragraph(_inline(line[2:]), H1))
            story.append(Table([[""]], colWidths=[174 * mm], rowHeights=[1.2],
                               style=[("BACKGROUND", (0, 0), (-1, -1), GOLD)]))
            story.append(Spacer(1, 4))
        elif line.startswith("## "):
            story.append(Paragraph(_inline(line[3:]), H2))
        elif line.startswith("- "):
            story.append(Paragraph(_inline(line[2:]), BODY, bulletText="•"))
        elif re.match(r"^\d+\.\s", line):
            num, rest = line.split(".", 1)
            story.append(Paragraph(_inline(rest.strip()), BODY, bulletText=f"{num}."))
        elif line.startswith("*") and line.endswith("*") and not line.startswith("**"):
            story.append(Spacer(1, 6))
            story.append(Paragraph(_inline(line.strip("*")), SMALL))
        else:
            story.append(Paragraph(_inline(line), BODY))
            story.append(Spacer(1, 3))
    flush_table()
    doc.build(story)
    return buffer.getvalue()
