import os, re
import matplotlib
from fpdf import FPDF

fontdir = os.path.join(os.path.dirname(matplotlib.__file__), "mpl-data", "fonts", "ttf")

with open("analysis_report.md") as fh:
    lines = fh.read().splitlines()


def inline(s):
    s = s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`(.+?)`", r"\1", s)
    return s


html = []
i = 0
while i < len(lines):
    s = lines[i].strip()
    if not s:
        i += 1
        continue
    if s.startswith("# "):
        html.append("<h1>%s</h1>" % inline(s[2:]))
        i += 1
    elif s.startswith("## "):
        html.append("<h2>%s</h2>" % inline(s[3:]))
        i += 1
    elif s.startswith("|") and i + 1 < len(lines) and set(lines[i + 1].strip()) <= set("|-: "):
        header = [c.strip() for c in s.strip("|").split("|")]
        i += 2
        body = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            body.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
            i += 1
        w = 100.0 / len(header)
        html.append("<table border='1' cellpadding='3' width='100%'>")
        html.append("<thead><tr>")
        for c in header:
            html.append("<th width='%.1f%%'><b>%s</b></th>" % (w, inline(c)))
        html.append("</tr></thead><tbody>")
        for r in body:
            html.append("<tr>")
            for c in r:
                html.append("<td>%s</td>" % inline(c))
            html.append("</tr>")
        html.append("</tbody></table>")
    elif s.startswith("- "):
        items = []
        while i < len(lines) and lines[i].strip().startswith("- "):
            items.append("<li>%s</li>" % inline(lines[i].strip()[2:]))
            i += 1
        html.append("<ul>%s</ul>" % "".join(items))
    else:
        para = [s]
        i += 1
        while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith(("#", "- ", "| ")):
            para.append(lines[i].strip())
            i += 1
        html.append("<p>%s</p>" % inline(" ".join(para)))

html_doc = "<font face='DejaVu' size='9.5'>" + "".join(html) + "</font>"

pdf = FPDF(format="A4")
pdf.add_font("DejaVu", "", os.path.join(fontdir, "DejaVuSans.ttf"))
pdf.add_font("DejaVu", "B", os.path.join(fontdir, "DejaVuSans-Bold.ttf"))
pdf.add_font("DejaVu", "I", os.path.join(fontdir, "DejaVuSans-Oblique.ttf"))
pdf.add_font("DejaVu", "BI", os.path.join(fontdir, "DejaVuSans-BoldOblique.ttf"))
pdf.set_margins(15, 15, 15)
pdf.set_auto_page_break(True, margin=15)
pdf.add_page()
pdf.write_html(html_doc, font_family="DejaVu")

# figures
pdf.add_page()
pdf.set_font("DejaVu", "B", 13)
pdf.cell(0, 8, "Figures", new_x="LMARGIN", new_y="NEXT")
pdf.ln(2)
for path, caption in [
    ("analysis_plots.png", "Figure 1. Full-range comparison (FFT spectra and Sonar echo profiles)."),
    ("analysis_zoom.png", "Figure 2. Zoom: FFT 35-55 Hz and Sonar 400-540 cm."),
    ("analysis_43hz.png", "Figure 3. The 43.5 Hz line: FFT Spectrum sheet and recomputed raw-data FFT, 43.2-44.0 Hz."),
]:
    if not os.path.exists(path):
        print("missing", path)
        continue
    w = 180
    pdf.image(path, x=(210 - w) / 2, w=w)
    pdf.set_font("DejaVu", "I", 8.5)
    pdf.multi_cell(0, 5, caption, align="C")
    pdf.ln(4)

pdf.output("analysis_report.pdf")
print("wrote analysis_report.pdf", os.path.getsize("analysis_report.pdf"), "bytes, pages:", pdf.page_no())
