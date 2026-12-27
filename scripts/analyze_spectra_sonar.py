import zipfile, re, os
import xml.etree.ElementTree as ET
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NS = '{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'


def sheets_in_order(path):
    z = zipfile.ZipFile(path)
    wb = ET.fromstring(z.read('xl/workbook.xml'))
    rels = ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
    RNS = '{http://schemas.openxmlformats.org/package/2006/relationships}'
    rmap = {r.get('Id'): r.get('Target') for r in rels.findall(RNS + 'Relationship')}
    out = []
    for sh in wb.iter(NS + 'sheet'):
        rid = sh.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
        tgt = rmap.get(rid, '')
        if not tgt.startswith('xl/'):
            tgt = 'xl/' + tgt.lstrip('/')
        out.append((sh.get('name'), tgt))
    return z, out


def colidx(col):
    n = 0
    for ch in col:
        n = n * 26 + (ord(ch) - 64)
    return n - 1


def read_grid(z, target):
    root = ET.fromstring(z.read(target))
    grid = []
    for row in root.iter(NS + 'row'):
        cells = []
        for c in row.findall(NS + 'c'):
            ref = c.get('r')
            ci = colidx(re.match(r'[A-Z]+', ref).group(0)) if ref else len(cells)
            t = c.get('t')
            if t == 'inlineStr':
                is_ = c.find(NS + 'is')
                val = ''.join(x.text or '' for x in is_.iter(NS + 't')) if is_ is not None else None
            else:
                v = c.find(NS + 'v')
                val = v.text if v is not None else None
            while len(cells) <= ci:
                cells.append(None)
            cells[ci] = val
        grid.append(cells)
    return grid


def num(s):
    if s is None:
        return None
    try:
        return float(s)
    except Exception:
        return None


def series(grid, xcol, ycol):
    xs, ys = [], []
    for r in grid:
        if len(r) <= max(xcol, ycol):
            continue
        x, y = num(r[xcol]), num(r[ycol])
        if x is not None and y is not None:
            xs.append(x); ys.append(y)
    return xs, ys


def clip(xs, ys, lo, hi):
    return [x for x in xs if lo <= x <= hi], [y for x, y in zip(xs, ys) if lo <= x <= hi]


fig, axes = plt.subplots(2, 2, figsize=(12, 8), dpi=110)

# --- zoom FFT 40-55 Hz ---
fft = {}
for f, label in [("Magnetic Spectrum 2026-12-25 22-31-36.xlsx", "22-31-36"),
                 ("Magnetic Spectrum 2026-12-25 22-23-31.xlsx", "22-23-31")]:
    z, shs = sheets_in_order(f)
    for nm, tgt in shs:
        if nm == "FFT Spectrum":
            xs, ys = series(read_grid(z, tgt), 0, 1)
            fft[label] = (xs, ys)
            xz, yz = clip(xs, ys, 35, 55)
            axes[0][0].plot(xz, yz, '-', lw=1, label=label)
            axes[0][1].semilogy(xz, yz, '-', lw=1, label=label)
            print("FFT zoom 35-55 Hz %s: baseline median %.1f, max %.1f @ %.4f Hz" % (
                label, sorted(yz)[len(yz) // 2], max(yz), xz[yz.index(max(yz))]))

# local peak search 40-50 Hz
for label, (xs, ys) in fft.items():
    best = None
    for i, (x, y) in enumerate(zip(xs, ys)):
        if 40 <= x <= 50 and i > 0 and i < len(ys) - 1:
            if y > ys[i - 1] and y > ys[i + 1]:
                if best is None or y > best[0]:
                    best = (y, x)
    print("strongest local peak 40-50 Hz %s: %.1f @ %.4f Hz" % (label, best[0], best[1]))

axes[0][0].set_title("Magnetic Spectrum - FFT zoom 35-55 Hz (linear)")
axes[0][1].set_title("Magnetic Spectrum - FFT zoom 35-55 Hz (log y)")
for ax in (axes[0][0], axes[0][1]):
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Absolute amplitude (a.u.)")
    ax.legend()

# --- zoom Sonar 400-540 cm ---
son = {}
for f, label in [("Sonar 2026-12-25 22-16-42.xlsx", "22-16-42"),
                 ("Sonar 2026-12-25 21-26-14.xlsx", "21-26-14")]:
    z, shs = sheets_in_order(f)
    for nm, tgt in shs:
        if nm == "Echo location":
            grid = read_grid(z, tgt)
            xr, yr = series(grid, 0, 1)
            xn, yn = series(grid, 0, 2)
            son[label] = (xr, yr, xn, yn)
            xz, yz = clip(xr, yr, 400, 540)
            axes[1][0].plot(xz, yz, '-', lw=1, label=label)
            xz, yz = clip(xn, yn, 400, 540)
            axes[1][1].plot(xz, yz, '-', lw=1, label=label)
            print("Sonar zoom 400-540 cm %s: raw CC max %.3f @ %.2f cm; norm CC max %.2f @ %.2f cm" % (
                label,
                max(y for x, y in zip(xr, yr) if 400 <= x <= 540),
                [x for x, y in zip(xr, yr) if 400 <= x <= 540][
                    [y for x, y in zip(xr, yr) if 400 <= x <= 540].index(
                        max(y for x, y in zip(xr, yr) if 400 <= x <= 540))],
                max(y for x, y in zip(xn, yn) if 400 <= x <= 540),
                [x for x, y in zip(xn, yn) if 400 <= x <= 540][
                    [y for x, y in zip(xn, yn) if 400 <= x <= 540].index(
                        max(y for x, y in zip(xn, yn) if 400 <= x <= 540))]))

axes[1][0].set_title("Sonar - Crosscorrelation zoom 400-540 cm")
axes[1][1].set_title("Sonar - Normalized CC zoom 400-540 cm")
for ax in (axes[1][0], axes[1][1]):
    ax.set_xlabel("Distance (cm)")
    ax.set_ylabel("a.u.")
    ax.legend()

plt.tight_layout()
out = "analysis_zoom.png"
plt.savefig(out)
print("wrote", out, os.path.exists(out), os.path.getsize(out), "bytes")
plt.close(fig)
