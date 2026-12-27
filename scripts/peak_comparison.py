import csv, os

def load(path):
    out = {}
    with open(path, newline="") as fh:
        for r in csv.DictReader(fh):
            out.setdefault(r["column"], []).append(r)
    return out

son = load("sonar_peaks.csv")
mag = load("magnetic_fft_peaks.csv")

# --- Magnetic: non-DC peaks side by side ---
print("MAGNETIC SPECTRUM - top non-DC peaks")
m_col = "Absolute Amplitude (a.u.)"
runs = {}
for r in mag.get(m_col, []):
    runs.setdefault(r["time"], []).append(r)
print("magnetic time keys:", sorted(runs))
keys = sorted(runs)
a = [r for r in runs.get(keys[0], []) if float(r["frequency_hz"]) > 0.3][:6]
b = [r for r in runs.get(keys[1], []) if float(r["frequency_hz"]) > 0.3][:6]
print("run_a =", keys[0], " run_b =", keys[1])
print("%-3s  %-26s  %-26s" % ("#", keys[0], keys[1]))
rows = []
for i in range(max(len(a), len(b))):
    la = a[i] if i < len(a) else None
    lb = b[i] if i < len(b) else None
    sa = "%.4f Hz @ %.0f" % (float(la["frequency_hz"]), float(la["amplitude"])) if la else ""
    sb = "%.4f Hz @ %.0f" % (float(lb["frequency_hz"]), float(lb["amplitude"])) if lb else ""
    print("%-3d  %-26s  %-26s" % (i + 1, sa, sb))
    rows.append(["Magnetic Spectrum", i + 1, sa, sb])

print()
print("SONAR - top peak per column (distance cm @ value)")
s_runs = {}
for col, lst in son.items():
    for r in lst:
        s_runs.setdefault((r["time"], col), []).append(r)
times = sorted({k[0] for k in s_runs})
print("sonar time keys:", times)
tA, tB = times[0], times[1]
print("%-36s  %-24s  %-24s" % ("column", tA, tB))
srows = []
for col in son:
    cells = []
    for t in (tA, tB):
        lst = [r for r in s_runs.get((t, col), []) if r["rank"] == "1"]
        if lst:
            r = lst[0]
            cells.append("%.1f cm @ %s" % (float(r["distance_cm"]), r["value"]))
        else:
            cells.append("")
    print("%-36s  %-24s  %-24s" % (col[:36], cells[0], cells[1]))
    srows.append(["Sonar", col] + cells)

with open("peak_comparison.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["dataset", "item", "run_" + tA, "run_" + tB])
    w.writerows(rows)
    w.writerow([])
    w.writerow(["Sonar", "column", "run_" + tA, "run_" + tB])
    w.writerows(srows)
print()
print("wrote peak_comparison.csv", os.path.getsize("peak_comparison.csv"), "bytes")
