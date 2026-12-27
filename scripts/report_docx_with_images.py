import re, os, asyncio, micropip

async def ensure():
    for pkg in ["python-docx"]:
        try:
            await micropip.install(pkg)
            print("installed", pkg)
        except Exception as e:
            print("install fail", pkg, str(e)[:150])

try:
    import docx
    print("docx already available")
except Exception:
    asyncio.get_event_loop().run_until_complete(ensure())
    import docx

from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

with open("analysis_report.md") as fh:
    lines = fh.read().splitlines()

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Calibri"
st.font.size = Pt(10)


def add_runs(par, text):
    # handle **bold**
    for part in re.split(r"(\*\*.+?\*\*)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = par.add_run(part[2:-2])
            r.bold = True
        else:
            par.add_run(part.replace("`", ""))


i = 0
while i < len(lines):
    s = lines[i].strip()
    if not s:
        i += 1
        continue

    if s.startswith("# "):
        doc.add_heading(s[2:], level=0)
        i += 1
        continue
    if s.startswith("## "):
        doc.add_heading(s[3:], level=1)
        i += 1
        continue

    if s.startswith("|") and i + 1 < len(lines) and set(lines[i + 1].strip()) <= set("|-: "):
        header = [c.strip() for c in s.strip("|").split("|")]
        i += 2
        rows = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
            i += 1
        t = doc.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        for c, h in enumerate(header):
            cell = t.rows[0].cells[c]
            cell.text = ""
            add_runs(cell.paragraphs[0], h)
            for r in cell.paragraphs[0].runs:
                r.bold = True
        for row in rows:
            cells = t.add_row().cells
            for c, val in enumerate(row):
                cells[c].text = ""
                add_runs(cells[c].paragraphs[0], val)
        doc.add_paragraph()
        continue

    if s.startswith("- "):
        while i < len(lines) and lines[i].strip().startswith("- "):
            txt = lines[i].strip()[2:]
            par = doc.add_paragraph(style="List Bullet")
            add_runs(par, txt)
            i += 1
        continue

    para = [s]
    i += 1
    while i < len(lines) and lines[i].strip() and not lines[i].strip().startswith(("#", "- ", "| ")):
        para.append(lines[i].strip())
        i += 1
    par = doc.add_paragraph()
    add_runs(par, " ".join(para))

# embed the two plots at the end
doc.add_heading("Figures", level=1)
for path, caption in [("analysis_plots.png", "Figure 1. Full-range comparison (FFT spectra and Sonar echo profiles)."),
                      ("analysis_zoom.png", "Figure 2. Zoom: FFT 35–55 Hz and Sonar 400–540 cm."),
                      ("analysis_43hz.png", "Figure 3. The 43.5 Hz line: FFT Spectrum sheet and recomputed raw-data FFT, 43.2–44.0 Hz.")]:
    if os.path.exists(path):
        doc.add_picture(path, width=Cm(16.5))
        p = doc.add_paragraph(caption)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.italic = True
            r.font.size = Pt(9)
    else:
        print("missing", path)

out = "analysis_report.docx"
doc.save(out)
print("wrote", out, os.path.getsize(out), "bytes")
