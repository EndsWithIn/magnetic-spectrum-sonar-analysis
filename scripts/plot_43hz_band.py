import zipfile, re, math, os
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
    try:
        return float(s)
    except Exception:
        return None


def sheet(z, shs, name):
    for nm, tgt in shs:
        if nm == name:
            return read_grid(z, tgt)
    return None


def dft_abs(sig):
    n = len(sig)
    a = [complex(v, 0) for v in sig]
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j ^= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    length = 2
    while length <= n:
        ang = -2 * math.pi / length
        wl = complex(math.cos(ang), math.sin(ang))
        for i in range(0, n, length):
            w = 1 + 0j
            for k in range(length // 2):
                u = a[i + k]
                v = a[i + k + length // 2] * w
                a[i + k] = u + v
                a[i + k + length // 2] = u - v
                w *= wl
        length <<= 1
    return a


fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), dpi=110)

files = [("Magnetic Spectrum 2026-12-25 22-31-36.xlsx", "22-31-36"),
         ("Magnetic Spectrum 2026-12-25 22-23-31.xlsx", "22-23-31")]

for f, label in files:
    z, shs = sheets_in_order(f)
    fft = sheet(z, shs, "FFT Spectrum")
    raw = sheet(z, shs, "Raw data")
    fx = [num(r[0]) for r in fft[1:]]
    fy = [num(r[1]) for r in fft[1:]]
    df = fx[1] - fx[0]

    lo, hi = 43.2, 44.0
    band_x = [x for x in fx if lo <= x <= hi]
    band_y = [fy[fx.index(x)] for x in band_x]
    axes[0].plot(band_x, band_y, '-o', ms=2.2, lw=0.9, label="%s (df=%.5f)" % (label, df))
    # mark raw-FFT peak bin
    ts = [num(r[0]) for r in raw[1:]]
    fs = (len(ts) - 1) / (ts[-1] - ts[0])
    dfr = fs / 4096
    sig = [num(r[2]) for r in raw[1:]]   # y channel
    m = sum(sig) / len(sig)
    sp = dft_abs([v - m for v in sig])
    mags = [abs(v) for v in sp]
    kpeak = max((k for k in range(len(mags) // 2) if lo <= k * dfr <= hi), key=lambda k: mags[k])
    axes[1].plot([k * dfr for k in range(len(mags) // 2) if lo <= k * dfr <= hi],
                 [mags[k] for k in range(len(mags) // 2) if lo <= k * dfr <= hi],
                 '-o', ms=2.2, lw=0.9, label="%s raw y (peak %.3f Hz = bin %d)" % (label, kpeak * dfr, kpeak))

axes[0].set_title("FFT Spectrum sheet, 43.2-44.0 Hz (bins marked)")
axes[1].set_title("Recomputed FFT of Raw data (y channel), 43.2-44.0 Hz")
for ax in axes:
    ax.set_xlabel("Frequency (Hz)")
    ax.set_ylabel("Amplitude (a.u.)")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7.5)

plt.tight_layout()
out = "analysis_43hz.png"
plt.savefig(out)
print("wrote", out, os.path.exists(out), os.path.getsize(out), "bytes")
plt.close(fig)
