"""Export the completed Sorittara storyboard Markdown as a readable PDF."""

from __future__ import annotations

import html
import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    BaseDocTemplate, Frame, Image, PageBreak, PageTemplate, Paragraph,
    Spacer, Table, TableStyle
)


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "스토리보드_소리따라.md"
OUTPUT = ROOT / "스토리보드_소리따라.pdf"
pdfmetrics.registerFont(TTFont("Malgun", "C:/Windows/Fonts/malgun.ttf"))
pdfmetrics.registerFont(TTFont("MalgunBold", "C:/Windows/Fonts/malgunbd.ttf"))

BLUE = colors.HexColor("#1b859f")
NAVY = colors.HexColor("#203f53")
CREAM = colors.HexColor("#faf7ef")

title_style = ParagraphStyle(
    "Title", fontName="MalgunBold", fontSize=21, leading=29,
    textColor=NAVY, spaceAfter=18, wordWrap="CJK"
)
heading_style = ParagraphStyle(
    "Heading", fontName="MalgunBold", fontSize=14, leading=20,
    textColor=BLUE, spaceBefore=16, spaceAfter=7, keepWithNext=True,
    wordWrap="CJK"
)
body_style = ParagraphStyle(
    "Body", fontName="Malgun", fontSize=9.2, leading=15.4,
    textColor=NAVY, spaceAfter=5, wordWrap="CJK"
)
bullet_style = ParagraphStyle(
    "Bullet", parent=body_style, leftIndent=12, firstLineIndent=-9,
    spaceAfter=5
)
caption_style = ParagraphStyle(
    "Caption", fontName="MalgunBold", fontSize=9, leading=13,
    textColor=NAVY, alignment=1, spaceAfter=7
)


def markup(text: str) -> str:
    text = html.escape(text)
    text = re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)",
                  r'<link href="\2" color="#1b859f">\1</link>', text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"`([^`]+)`", r'<font color="#1b859f">\1</font>', text)
    return text


def page_decoration(canvas, doc):
    canvas.saveState()
    width, height = A4
    canvas.setFillColor(CREAM)
    canvas.rect(0, height - 10, width, 10, fill=1, stroke=0)
    canvas.setStrokeColor(BLUE)
    canvas.setLineWidth(0.6)
    canvas.line(42, 43, width - 42, 43)
    canvas.setFont("Malgun", 8)
    canvas.setFillColor(NAVY)
    canvas.drawString(43, 29, "소리따라 | 광고 스토리보드 및 제작 기록")
    canvas.drawRightString(width - 43, 29, str(doc.page))
    canvas.restoreState()


doc = BaseDocTemplate(
    str(OUTPUT), pagesize=A4, rightMargin=43, leftMargin=43,
    topMargin=42, bottomMargin=57, title="소리따라 광고 스토리보드"
)
frame = Frame(43, 57, A4[0] - 86, A4[1] - 99, leftPadding=0,
              rightPadding=0, topPadding=0, bottomPadding=0)
doc.addPageTemplates(PageTemplate(id="normal", frames=frame, onPage=page_decoration))

story = []
for line in SOURCE.read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    if line.startswith("# "):
        story.append(Paragraph(markup(line[2:]), title_style))
        story.append(Paragraph("8초 광고 · 1280×720 · 2026-12-26", body_style))
        previews = []
        for label in ("scene01", "scene02", "scene03"):
            path = ROOT / "assets" / f"preview_{label}.png"
            img = Image(str(path), width=164, height=92)
            previews.append(img)
        table = Table([previews], colWidths=[169, 169, 169])
        table.setStyle(TableStyle([
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ("RIGHTPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
        ]))
        story.append(table)
        story.append(Paragraph("씬 1: 선택의 고민　　씬 2: 파도 선택　　씬 3: 해변 추천", caption_style))
        story.append(Spacer(1, 8))
    elif line.startswith("## "):
        if line == "## 최종 영상 검증":
            story.append(PageBreak())
        story.append(Paragraph(markup(line[3:]), heading_style))
    elif line.startswith("- "):
        story.append(Paragraph("• " + markup(line[2:]), bullet_style))
    else:
        story.append(Paragraph(markup(line), body_style))

doc.build(story)
print(OUTPUT)
