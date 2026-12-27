"""Peak table for the two Sonar files -> sonar_peaks.csv

Reads the 'Echo location' sheet of both Sonar exports, finds local maxima
per column and writes dataset/time/sheet/column/rank/distance_cm/value/median.
"""
import zipfile, re, os, csv
import xml.etree.ElementTree as ET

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


def find_peaks(xs, ys, min_sep=5.0, top=8, win=4):
    cand = []
    for i in range(len(ys)):
        lo = max(0, i - win); hi = min(len(ys), i + win + 1)
        if ys[i] == max(ys[lo:hi]):
            cand.append((ys[i], xs[i]))
    cand.sort(key=lambda t: -t[0])
    chosen = []
    for val, x in cand:
        if all(abs(x - cx) >= min_sep for _, cx in chosen):
            chosen.append((val, x))
        if len(chosen) >= top:
            break
    return chosen


rows = []
for f in ["Sonar 2026-12-25 22-16-42.xlsx", "Sonar 2026-12-25 21-26-14.xlsx"]:
    z, shs = sheets_in_order(f)
    for nm, tgt in shs:
        if nm != "Echo location":
            continue
        grid = read_grid(z, tgt)
        hdr = grid[0]
        print("== %s (sheet %s)" % (f, nm))
        for ci in range(1, len(hdr)):
            if not hdr[ci]:
                continue
            xs, ys = series(grid, 0, ci)
            if len(xs) < 10:
                continue
            med = sorted(ys)[len(ys) // 2]
            pk = find_peaks(xs, ys)
            print("  %-36s median %.3f | top: %s" % (
                hdr[ci][:36], med,
                ", ".join("%.3f@%.1f" % (v, x) for v, x in pk[:5])))
            for rank, (v, x) in enumerate(pk, 1):
                rows.append(["Sonar",
                             f.split("-")[-1].replace(".xlsx", ""),
                             nm, hdr[ci], rank, "%.2f" % x, "%.6g" % v, "%.6g" % med])

out = "sonar_peaks.csv"
with open(out, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["dataset", "time", "sheet", "column", "rank", "distance_cm", "value", "column_median"])
    w.writerows(rows)
print("wrote", out, os.path.getsize(out), "bytes,", len(rows), "rows")
