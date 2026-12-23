"""Generate the five synthetic, untagged sample PDFs (g1..g5).

The correct structure is known by construction and is written separately in
phase0/truth/. Usage: make_samples.py OUTDIR
"""
import io
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, Table, TableStyle

W, H = A4
OUT = Path(sys.argv[1])
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(size):
    try:
        return ImageFont.truetype(FONT, size)
    except OSError:
        return ImageFont.load_default(size)


def para(c, text, x, y, w, size=10.5, bold=False, lead=None, color="#111111", face=None):
    """Draw a paragraph with its top at y; return the y below it."""
    st = ParagraphStyle("s", fontName=face or ("Helvetica-Bold" if bold else "Helvetica"),
                        fontSize=size, leading=lead or size * 1.35, textColor=color)
    p = Paragraph(text, st)
    _, h = p.wrap(w, 2000)
    p.drawOn(c, x, y - h)
    return y - h


def table(c, data, x, y, widths, style):
    t = Table(data, colWidths=widths)
    t.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 9.5)] + style))
    _, h = t.wrap(500, 800)
    t.drawOn(c, x, y - h)
    return y - h


def img(c, im, x, y, w, h):
    b = io.BytesIO()
    im.save(b, "PNG")
    b.seek(0)
    c.drawImage(ImageReader(b), x, y - h, w, h)
    return y - h


def bar_chart():
    im = Image.new("RGB", (900, 520), "white")
    d = ImageDraw.Draw(im)
    d.text((250, 15), "Library visits by branch, 2025 (thousands)", font=font(22), fill="black")
    vals = [("Central", 84), ("Harbour", 52), ("Northside", 37), ("Mill Road", 61)]
    d.line((90, 60, 90, 450), fill="black", width=3)
    d.line((90, 450, 860, 450), fill="black", width=3)
    for i, (n, v) in enumerate(vals):
        x = 140 + i * 180
        top = 450 - v * 4
        d.rectangle((x, top, x + 100, 450), fill="#2f6f9f")
        d.text((x + 32, top - 30), str(v), font=font(22), fill="black")
        d.text((x, 462), n, font=font(20), fill="black")
    return im


def flow():
    im = Image.new("RGB", (1000, 240), "white")
    d = ImageDraw.Draw(im)
    for i, t in enumerate(["Apply online", "Staff review", "Decision letter", "Appeal (30 days)"]):
        x = 20 + i * 250
        d.rounded_rectangle((x, 70, x + 200, 170), 14, outline="#224", width=4, fill="#e8eef7")
        d.text((x + 16, 106), t, font=font(21), fill="black")
        if i < 3:
            d.line((x + 200, 120, x + 244, 120), fill="#224", width=5)
            d.polygon([(x + 250, 120), (x + 234, 110), (x + 234, 130)], fill="#224")
    return im


def scene():
    im = Image.new("RGB", (640, 400), "#9fd0f0")
    d = ImageDraw.Draw(im)
    d.ellipse((500, 40, 580, 120), fill="#ffd84a")
    d.rectangle((0, 280, 640, 400), fill="#5fa052")
    d.rectangle((80, 180, 260, 320), fill="#c0563b")
    d.polygon([(60, 180), (170, 90), (280, 180)], fill="#5b3324")
    d.rectangle((150, 240, 195, 320), fill="#3b2418")
    for x in (380, 470):
        d.rectangle((x + 20, 220, x + 38, 310), fill="#6b4a2b")
        d.ellipse((x - 20, 130, x + 78, 240), fill="#2f7a35")
    return im


def swirl():
    im = Image.new("RGB", (900, 40), "white")
    d = ImageDraw.Draw(im)
    for i in range(0, 900, 30):
        d.arc((i, 5, i + 30, 35), 0 if (i // 30) % 2 else 180, 180 if (i // 30) % 2 else 360,
              fill="#b9a7d6", width=4)
    return im


def g1():
    """Report: three heading levels, lists, running header and footer."""
    c = canvas.Canvas(str(OUT / "g1_report.pdf"), pagesize=A4)

    def furniture(n):
        c.setFont("Helvetica", 8)
        c.drawString(60, H - 35, "Riverton Council - Street Tree Report")
        c.drawRightString(W - 60, 30, f"Page {n}")

    furniture(1)
    y = para(c, "Street Trees in Riverton", 60, H - 70, 470, 24, True)
    y = para(c, "This report describes the condition of the street trees that the council looks after, "
             "and sets out the work planned for the next two years.", 60, y - 12, 470)
    y = para(c, "1. Summary", 60, y - 20, 470, 17, True)
    y = para(c, "The council surveyed 4,210 trees between March and June. Most are healthy, but "
             "one in nine needs work within a year.", 60, y - 8, 470)
    y = para(c, "<b>Note:</b> trees on private land were not part of the survey.", 60, y - 8, 470)
    y = para(c, "2. Findings", 60, y - 20, 470, 17, True)
    y = para(c, "2.1 Condition", 60, y - 10, 470, 13, True)
    y = para(c, "Inspectors gave each tree one of three grades. The main causes of poor grades were:",
             60, y - 6, 470)
    for t in ["damage from vehicles and building work", "compacted soil around the roots",
              "honey fungus, mostly in the old town"]:
        y = para(c, "\u2022  " + t, 78, y - 5, 440)
    y = para(c, "2.2 Species", 60, y - 14, 470, 13, True)
    y = para(c, "Lime and plane trees make up more than half of the total. Relying on so few species "
             "raises the risk that a single disease causes heavy losses.", 60, y - 6, 470)
    y = para(c, "Planting mix", 60, y - 12, 470, 10.5, True)
    y = para(c, "New planting should include at least eight species in every ward.", 60, y - 4, 470)
    c.showPage()
    furniture(2)
    y = para(c, "3. Planned work", 60, H - 70, 470, 17, True)
    y = para(c, "Work will be carried out in this order:", 60, y - 8, 470)
    for t in ["1.  Remove the 38 trees graded unsafe.", "2.  Prune the 430 trees graded poor.",
              "3.  Plant 600 new trees by spring 2027."]:
        y = para(c, t, 78, y - 5, 440)
    y = para(c, "3.1 Cost", 60, y - 14, 470, 13, True)
    para(c, "The work is expected to cost 412,000 euros over two years.", 60, y - 6, 470)
    c.save()


def g2():
    """Two-column newsletter with a sidebar; text is drawn in a scrambled order."""
    c = canvas.Canvas(str(OUT / "g2_newsletter.pdf"), pagesize=A4)
    lx, rx, cw = 50, 310, 235
    # sidebar first in the content stream although it should be read last
    c.setFillColor(colors.HexColor("#eef3e6"))
    c.rect(rx - 8, 70, cw + 16, 170, stroke=0, fill=1)
    y = para(c, "Dates for your diary", rx, 228, cw, 13, True, color="#33531a")
    for t in ["\u2022  4 May: seed swap, village hall", "\u2022  18 May: pond clean-up",
              "\u2022  1 June: open gardens"]:
        y = para(c, t, rx, y - 6, cw)
    # right column before left column
    y = para(c, "Volunteers wanted", rx, 640, cw, 15, True, color="#33531a")
    y = para(c, "We need help with watering on weekday evenings from June to August. No experience is "
             "needed and tools are provided.", rx, y - 6, cw)
    y = para(c, "If you can spare one hour a week, speak to Ines at the gate on any Saturday morning.",
             rx, y - 8, cw)
    y = para(c, "Compost update", rx, y - 18, cw, 15, True, color="#33531a")
    y = para(c, "The three new bays are full. Please do not add cooked food, because it attracts rats.",
             rx, y - 6, cw)
    # left column
    y = para(c, "New greenhouse opens", lx, 640, cw, 15, True, color="#33531a")
    y = para(c, "After two years of fundraising, the greenhouse opened on 12 April. More than ninety "
             "people came to see it.", lx, y - 6, cw)
    y = img(c, scene(), lx, y - 10, cw, 147)
    y = para(c, "The garden on opening day.", lx, y - 4, cw, 8.5, face="Helvetica-Oblique")
    y = para(c, "The building has twelve benches. Members can book half a bench for the season, and "
             "schools can use it free of charge.", lx, y - 10, cw)
    y = para(c, "What it cost", lx, y - 18, cw, 15, True, color="#33531a")
    y = para(c, "The total was 18,400 euros. Local shops gave a third of this, and the rest came from "
             "plant sales.", lx, y - 6, cw)
    # masthead last
    para(c, "Green Lane Garden News", 50, H - 50, 495, 28, True, color="#33531a")
    para(c, "Spring 2026, issue 14", 50, H - 100, 495, 11)
    c.line(50, H - 125, W - 50, H - 125)
    c.save()


def g3():
    """Tables: ruled, borderless, row headers, two-level header."""
    c = canvas.Canvas(str(OUT / "g3_tables.pdf"), pagesize=A4)
    grid = [("GRID", (0, 0), (-1, -1), 0.6, colors.black)]
    y = para(c, "Swimming Pool Prices and Hours", 60, H - 60, 470, 22, True)
    y = para(c, "Opening hours", 60, y - 18, 470, 15, True)
    y = para(c, "Hours change on public holidays.", 60, y - 6, 470)
    y = table(c, [["Day", "Opens", "Closes"], ["Monday", "07:00", "21:00"], ["Wednesday", "07:00", "21:00"],
                  ["Saturday", "09:00", "18:00"]], 60, y - 10, [130, 90, 90],
              grid + [("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                      ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey)])
    y = para(c, "Ticket prices", 60, y - 20, 470, 15, True)
    y = para(c, "All prices are in euros.", 60, y - 6, 470)
    y = table(c, [["Ticket", "Single", "Ten visits", "Annual"], ["Adult", "6.50", "55.00", "310.00"],
                  ["Child", "3.00", "25.00", "140.00"], ["Family", "15.00", "130.00", "690.00"]],
              60, y - 10, [130, 90, 90, 90], [("LINEBELOW", (0, 0), (-1, 0), 0.8, colors.black)])
    y = para(c, "Visitors by season", 60, y - 20, 470, 15, True)
    y = table(c, [["Season", "2024", "", "2025", ""], ["", "Adults", "Children", "Adults", "Children"],
                  ["Spring", "4,100", "2,300", "4,450", "2,610"], ["Summer", "9,800", "8,750", "10,200", "9,020"],
                  ["Autumn", "3,900", "2,050", "4,020", "2,200"]], 60, y - 10, [100, 75, 75, 75, 75],
              grid + [("SPAN", (1, 0), (2, 0)), ("SPAN", (3, 0), (4, 0)), ("SPAN", (0, 0), (0, 1)),
                      ("FONTNAME", (0, 0), (-1, 1), "Helvetica-Bold"),
                      ("FONTNAME", (0, 2), (0, -1), "Helvetica-Bold"),
                      ("ALIGN", (1, 0), (-1, -1), "CENTER")])
    para(c, "Figures come from the turnstile counters.", 60, y - 12, 470)
    c.save()


def g4():
    """Images: chart, diagram, picture, decorative rule."""
    c = canvas.Canvas(str(OUT / "g4_images.pdf"), pagesize=A4)
    y = para(c, "Library Services Review", 60, H - 55, 470, 22, True)
    y = img(c, swirl(), 60, y - 8, 470, 21)
    y = para(c, "Visits", 60, y - 14, 470, 15, True)
    y = para(c, "Visits rose at every branch compared with the year before.", 60, y - 6, 470)
    y = img(c, bar_chart(), 90, y - 8, 380, 220)
    y = para(c, "Figure 1. Visits to each branch in 2025.", 90, y - 4, 380, 9)
    y = para(c, "How membership works", 60, y - 16, 470, 15, True)
    y = para(c, "Most applications are decided within five working days.", 60, y - 6, 470)
    y = img(c, flow(), 75, y - 8, 420, 101)
    y = para(c, "Figure 2. The membership process.", 90, y - 4, 380, 9)
    y = para(c, "Summer reading", 60, y - 16, 470, 15, True)
    y = para(c, "The summer programme takes place in the park next to the Mill Road branch.",
             60, y - 6, 470)
    img(c, scene(), 180, y - 8, 160, 100)
    c.save()


def g5():
    """Spanish leaflet: headings the same size as the text, pull quote, numbered steps."""
    c = canvas.Canvas(str(OUT / "g5_leaflet_es.pdf"), pagesize=A4)
    x, w = 70, 455
    y = para(c, "Ayudas para el alquiler", x, H - 60, w, 20, True, color="#7a1f3d")
    y = para(c, "Gu\u00eda para solicitantes", x, y - 4, w, 13, color="#7a1f3d")
    y = para(c, "QUI\u00c9N PUEDE SOLICITARLA", x, y - 22, w, 11, color="#7a1f3d")
    y = para(c, "Pueden pedir la ayuda las personas mayores de edad que vivan de alquiler y cuyos ingresos "
             "no superen los 24.000 euros al a\u00f1o.", x, y - 5, w, 11)
    y = para(c, "\u00abCon esta ayuda pude quedarme en mi barrio.\u00bb", x + 40, y - 16, w - 80, 16,
             face="Helvetica-Oblique", color="#555555")
    y = para(c, "DOCUMENTOS NECESARIOS", x, y - 18, w, 11, color="#7a1f3d")
    y = para(c, "Con la solicitud hay que presentar:", x, y - 5, w, 11)
    for t in ["documento de identidad", "contrato de alquiler en vigor", "\u00faltima declaraci\u00f3n de la renta"]:
        y = para(c, "\u2013  " + t, x + 15, y - 4, w - 15, 11)
    y = para(c, "C\u00d3MO PRESENTAR LA SOLICITUD", x, y - 18, w, 11, color="#7a1f3d")
    for t in ["1)  Rellene el formulario en la web municipal.", "2)  Adjunte los documentos.",
              "3)  Guarde el justificante."]:
        y = para(c, t, x + 15, y - 4, w - 15, 11)
    y = para(c, "<b>Importante:</b> el plazo termina el 30 de septiembre.", x, y - 14, w, 11)
    y = para(c, "CONTACTO", x, y - 18, w, 11, color="#7a1f3d")
    para(c, "Oficina de Vivienda, plaza Mayor 3. Tel\u00e9fono 900 000 000.", x, y - 5, w, 11)
    c.save()


for f in (g1, g2, g3, g4, g5):
    f()
