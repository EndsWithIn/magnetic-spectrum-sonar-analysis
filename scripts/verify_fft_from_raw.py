import zipfile, re, math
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
    try:
        return float(s)
    except Exception:
        return None

def sheet(z, shs, name):
    for nm, tgt in shs:
        if nm == name:
            return read_grid(z, tgt)
    return None

for f in ["Magnetic Spectrum 2026-12-25 22-31-36.xlsx",
          "Magnetic Spectrum 2026-12-25 22-23-31.xlsx"]:
    print("=" * 70)
    print(f)
    z, shs = sheets_in_order(f)
    fft = sheet(z, shs, "FFT Spectrum")
    ph = sheet(z, shs, "Peak History")
    raw = sheet(z, shs, "Raw data")

    fx = [num(r[0]) for r in fft[1:]]
    df = fx[1] - fx[0]
    print("  FFT df = %.9f Hz, f[0] = %.9f Hz" % (df, fx[0]))

    ts = [num(r[0]) for r in raw[1:]]
    fs = (len(ts) - 1) / (ts[-1] - ts[0])
    df_raw = fs / 4096
    print("  raw fs = %.9f -> df = %.9f Hz (bins of a 4096-pt FFT)" % (fs, df_raw))

    plates = [43.6653, 43.5117, 43.5040]
    for p in plates:
        k_fft = p / df
        k_raw = p / df_raw
        print("  %.4f Hz: /df_fft = %.3f (bin %d, err %.4f Hz) | /df_raw = %.3f (bin %d, err %.4f Hz)" % (
            p, k_fft, round(k_fft), p - round(k_fft) * df, k_raw, round(k_raw), p - round(k_raw) * df_raw))

    # raw FFT lines seen earlier: 43.433 for 22-31-36, 43.49 for 22-23-31
    for line in ([43.433] if "31-36" in f else [43.494]):
        print("  raw-FFT line %.3f Hz: /df_raw = %.3f (bin %d, err %.4f Hz)" % (
            line, line / df_raw, round(line / df_raw), line - round(line / df_raw) * df_raw))

    # all distinct tracked values, bucketed at 1e-3, and their bin quotient
    vals = []
    for r in ph[1:]:
        v = num(r[1])
        if v is None or math.isnan(v):
            continue
        if 43 < v < 44:
            vals.append(v)
    from collections import Counter
    c = Counter(round(v, 3) for v in vals)
    print("  top tracked clusters and deviations from nearest FFT-sheet bin:")
    for v, n in c.most_common(8):
        k = v / df
        print("    %.3f Hz (n=%4d): bin %.2f -> offset %+6.2f bins, %+.4f Hz" % (
            v, n, k, k - round(k), v - round(k) * df))
    # compare with raw bin grid
    print("  same clusters vs raw-FFT bin grid (df=%.5f):" % df_raw)
    for v, n in c.most_common(8):
        k = v / df_raw
        print("    %.3f Hz (n=%4d): bin %.2f -> offset %+6.2f bins, %+.4f Hz" % (
            v, n, k, k - round(k), v - round(k) * df_raw))
