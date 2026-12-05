"""Render the overview and the seven stage write-ups in docs/ into FINAL_REPORT.pdf."""
from pathlib import Path
import re
from xml.sax.saxutils import escape
import matplotlib
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate,
                                Spacer, Table, TableStyle, XPreformatted)

ROOT = Path(__file__).resolve().parent
AUTHORS = "Serhat Yaylacam, Elisa Goncalves, Akshay Kapal"
INK = colors.Color(.137255, .231373, .286275)
HEADER = colors.Color(.882353, .937255, .937255)
RULE = colors.Color(.827451, .827451, .827451)
MARGIN = 56
WIDTH = A4[0] - 2 * MARGIN

FONTS = Path(matplotlib.get_data_path()) / "fonts" / "ttf"
pdfmetrics.registerFont(TTFont("DejaVuSans", FONTS / "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVuSans-Bold", FONTS / "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFontFamily("DejaVuSans", normal="DejaVuSans", bold="DejaVuSans-Bold",
                              italic="DejaVuSans", boldItalic="DejaVuSans-Bold")

BODY = ParagraphStyle("body", fontName="DejaVuSans", fontSize=9, leading=13.05,
                      textColor=INK, spaceAfter=6)
SMALL = ParagraphStyle("small", parent=BODY, fontSize=7.2, leading=9.4, spaceAfter=0)
SMALL_RIGHT = ParagraphStyle("small_right", parent=SMALL, alignment=TA_RIGHT)
EQUATION = ParagraphStyle("equation", parent=BODY, leftIndent=18, spaceBefore=2, spaceAfter=8)
HEADINGS = {
    1: ParagraphStyle("h1", parent=BODY, fontName="DejaVuSans-Bold", fontSize=18,
                      leading=26.1, spaceBefore=0, spaceAfter=6, alignment=TA_LEFT),
    2: ParagraphStyle("h2", parent=BODY, fontName="DejaVuSans-Bold", fontSize=12,
                      leading=17.4, spaceBefore=6, spaceAfter=4),
    3: ParagraphStyle("h3", parent=BODY, fontName="DejaVuSans-Bold", fontSize=10,
                      leading=14, spaceBefore=4, spaceAfter=3),
}
LATEX = [(r"\,\mathrm{mm}", " mm"), (r"\quad\Longleftrightarrow\quad", "  ⇔  "),
         (r"\le", "≤"), (r"\ge", "≥"), ("\\", "")]


def inline(text):
    """Escape XML and convert **bold** and `code` spans."""
    text = escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"(https?://[^\s<]+)", r'<link href="\1" color="#2f6db5">\1</link>', text)
    return re.sub(r"`(.+?)`", r"\1", text)


def table(lines):
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in lines]
    header, rule, body = rows[0], rows[1], rows[2:]
    right = [cell.endswith(":") and not cell.startswith(":") for cell in rule]
    # Size columns by their contents; long headers may wrap onto a second line.
    # Cap long prose columns so short ones such as file names stay on one line.
    shares = [min(max([len(row[i]) for row in body if i < len(row)]
                      + [min(len(header[i]), 14), 6]), 40)
              for i in range(len(header))]
    widths = [WIDTH * share / sum(shares) for share in shares]
    cells = [[Paragraph(inline(cell), SMALL_RIGHT if right[i] else SMALL)
              for i, cell in enumerate(row)] for row in [header, *body]]
    result = Table(cells, colWidths=widths, repeatRows=1, hAlign="LEFT")
    result.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HEADER),
        ("LINEBELOW", (0, 0), (-1, -1), 0.5, RULE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]))
    if len(body) <= 8:
        return [KeepTogether([result, Spacer(1, 8)])]
    return [result, Spacer(1, 8)]


def figure(target, base):
    path = (base / target).resolve()
    with PILImage.open(path) as img:
        ratio = img.height / img.width
    return [Spacer(1, 2), Image(str(path), width=WIDTH, height=WIDTH * ratio), Spacer(1, 8)]


def flowables(markdown, base):
    """Convert the Markdown subset used in docs/ into ReportLab flowables."""
    # The credit line ending each write-up is printed once, at the end of the report.
    lines = [line for line in markdown.splitlines()
             if not line.strip().startswith(("Author: ", "Authors: "))]
    story, i = [], 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif heading := re.match(r"(#{1,3}) (.*)", line):
            story.append(Paragraph(inline(heading[2]), HEADINGS[len(heading[1])]))
            i += 1
        elif image := re.match(r"!\[(.*?)\]\((.*?)\)", line.strip()):
            story.extend(figure(image[2], base))
            i += 1
        elif line.startswith("|"):
            block = []
            while i < len(lines) and lines[i].startswith("|"):
                block.append(lines[i])
                i += 1
            story.extend(table(block))
        elif line.strip() == "$$":
            block = []
            i += 1
            while lines[i].strip() != "$$":
                block.append(lines[i].strip())
                i += 1
            i += 1
            text = " ".join(block)
            for latex, plain in LATEX:
                text = text.replace(latex, plain)
            story.append(Paragraph(inline(re.sub(r"\s+", " ", text)), EQUATION))
        elif line.startswith("    "):
            block = []
            while i < len(lines) and (lines[i].startswith("    ") or not lines[i].strip()):
                block.append(lines[i][4:])
                i += 1
            story.append(XPreformatted(escape("\n".join(block).strip("\n")), EQUATION))
        else:
            block = []
            while (i < len(lines) and lines[i].strip() and not lines[i].startswith(("#", "|", "    "))
                   and lines[i].strip() != "$$" and not lines[i].strip().startswith("![")):
                block.append(lines[i].strip())
                i += 1
                if re.match(r"\d+\. ", lines[i - 1]) and i < len(lines) and re.match(r"\d+\. ", lines[i]):
                    break
            story.append(Paragraph(inline(" ".join(block)), BODY))
    # Keep each heading on the same page as what follows it.
    grouped = []
    for item in story:
        if grouped and isinstance(grouped[-1], Paragraph) and grouped[-1].style.name in ("h2", "h3"):
            # Nested KeepTogether reports a huge height and always forces a page break.
            content = item._content if isinstance(item, KeepTogether) else [item]
            grouped[-1] = KeepTogether([grouped[-1], *content])
        else:
            grouped.append(item)
    return grouped


def page_number(canvas, document):
    canvas.saveState()
    canvas.setFont("DejaVuSans", 7.5)
    canvas.setFillColor(INK)
    canvas.drawCentredString(A4[0] / 2, MARGIN / 2, str(document.page))
    canvas.restoreState()


def main(output=ROOT / "FINAL_REPORT.pdf"):
    docs = sorted((ROOT / "docs").glob("[0-7]_*.md"))
    if len(docs) != 8:
        raise ValueError("Expected the overview and seven stage write-ups in docs/.")
    story = []
    for number, path in enumerate(docs):
        if number:
            story.append(PageBreak())
        story.extend(flowables(path.read_text(encoding="utf-8"), path.parent))
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"Authors: {AUTHORS}", BODY))
    document = SimpleDocTemplate(str(output), pagesize=A4, leftMargin=MARGIN,
                                 rightMargin=MARGIN, topMargin=MARGIN, bottomMargin=MARGIN,
                                 title="MRI-guided robot navigation", author=AUTHORS)
    document.build(story, onFirstPage=page_number, onLaterPages=page_number)
    print(f"Wrote {output.name} from {len(docs)} write-ups.")


if __name__ == "__main__":
    main()

# Authors: Serhat Yaylacam, Elisa Goncalves
