"""Build-order check for every derived artefact, including staleness.

Collection scripts cannot be imported from each other, so this script does not
run them; it documents the order, checks every output exists, and compares
modification times so an output older than its input is flagged as stale.

Run each script in Tester in the order listed at the top.
"""
import os, sys, time

# tee everything printed into build_log.txt as well as the Result pane
_real_stdout = sys.stdout


class _Tee:
    def __init__(self):
        self.parts = []

    def write(self, s):
        self.parts.append(s)
        _real_stdout.write(s)

    def flush(self):
        _real_stdout.flush()


_tee = _Tee()
sys.stdout = _tee

# step name -> (script that produces it, files it writes)
STEPS = [
    ("sonar_peaks",         ["sonar_peaks.csv"]),
    ("magnetic_fft_peaks",  ["magnetic_fft_peaks.csv"]),
    ("peak_comparison",     ["peak_comparison.csv"]),
    ("analyze_spectra_sonar", ["analysis_plots.png", "analysis_zoom.png"]),
    ("plot_43hz_band",      ["analysis_43hz.png"]),
    ("report_to_pdf",       ["analysis_report.pdf"]),
    ("report_docx_with_images", ["analysis_report.docx"]),
    ("build_all (writes the log; run again after any rebuild)", ["build_log.txt"]),
    ("bundle_outputs",      ["analysis_bundle.zip"]),
    ("verify_bundle",       []),
    ("check_packed_log",    []),
]

# which files each output depends on (for the staleness check)
DEPS = {
    "sonar_peaks.csv": ["Sonar 2026-12-25 22-16-42.xlsx", "Sonar 2026-12-25 21-26-14.xlsx"],
    "magnetic_fft_peaks.csv": ["Magnetic Spectrum 2026-12-25 22-31-36.xlsx",
                               "Magnetic Spectrum 2026-12-25 22-23-31.xlsx"],
    "peak_comparison.csv": ["sonar_peaks.csv", "magnetic_fft_peaks.csv"],
    "analysis_plots.png": ["Magnetic Spectrum 2026-12-25 22-31-36.xlsx",
                           "Magnetic Spectrum 2026-12-25 22-23-31.xlsx",
                           "Sonar 2026-12-25 22-16-42.xlsx", "Sonar 2026-12-25 21-26-14.xlsx"],
    "analysis_zoom.png": ["Magnetic Spectrum 2026-12-25 22-31-36.xlsx",
                          "Magnetic Spectrum 2026-12-25 22-23-31.xlsx",
                          "Sonar 2026-12-25 22-16-42.xlsx", "Sonar 2026-12-25 21-26-14.xlsx"],
    "analysis_43hz.png": ["Magnetic Spectrum 2026-12-25 22-31-36.xlsx",
                          "Magnetic Spectrum 2026-12-25 22-23-31.xlsx"],
    "analysis_report.pdf": ["analysis_report.md", "analysis_plots.png",
                            "analysis_zoom.png", "analysis_43hz.png"],
    "analysis_report.docx": ["analysis_report.md", "analysis_plots.png",
                             "analysis_zoom.png", "analysis_43hz.png"],
    # build_log.txt is written by this script after the bundle step, so it is
    # deliberately not a freshness dependency of the bundle
    "analysis_bundle.zip": ["README.md", "analysis_report.md", "analysis_report.pdf",
                            "analysis_report.docx", "audit_report.md",
                            "analysis_plots.png", "analysis_zoom.png", "analysis_43hz.png"],
}

now = time.time()

# transitive dependency chain among derived files, so a change upstream flags
# everything downstream (e.g. a regenerated CSV flags the report and bundle)
CHAIN = {
    "peak_comparison.csv": ["sonar_peaks.csv", "magnetic_fft_peaks.csv"],
    "analysis_report.pdf": ["analysis_report.md", "analysis_plots.png",
                            "analysis_zoom.png", "analysis_43hz.png",
                            "sonar_peaks.csv", "magnetic_fft_peaks.csv",
                            "peak_comparison.csv"],
    "analysis_report.docx": ["analysis_report.md", "analysis_plots.png",
                             "analysis_zoom.png", "analysis_43hz.png",
                             "sonar_peaks.csv", "magnetic_fft_peaks.csv",
                             "peak_comparison.csv"],
    "analysis_bundle.zip": ["README.md", "analysis_report.md", "analysis_report.pdf",
                            "analysis_report.docx", "audit_report.md",
                            "analysis_plots.png", "analysis_zoom.png", "analysis_43hz.png",
                            "sonar_peaks.csv", "magnetic_fft_peaks.csv",
                            "peak_comparison.csv"],
}


def mt(path):
    return os.path.getmtime(path)


print("files (mtime):")
for f in ["analysis_report.md", "analysis_report.pdf", "analysis_report.docx",
          "analysis_plots.png", "analysis_zoom.png", "analysis_43hz.png",
          "sonar_peaks.csv", "magnetic_fft_peaks.csv", "peak_comparison.csv",
          "audit_report.md", "README.md", "build_log.txt", "analysis_bundle.zip"]:
    if os.path.exists(f):
        age = now - mt(f)
        print("  %-28s %9d bytes  %6.0f s ago  %s" % (f, os.path.getsize(f), age,
                                                       time.strftime("%H:%M:%S", time.gmtime(mt(f)))))
    else:
        print("  %-28s MISSING" % f)

# staleness
stale = []
missing = []
for out, deps in DEPS.items():
    if not os.path.exists(out):
        missing.append(out)
        continue
    for d in deps:
        if not os.path.exists(d):
            missing.append(d)
            continue
        if mt(out) + 1 < mt(d):
            stale.append((out, d, mt(d) - mt(out)))
    # transitive: also flag anything upstream in the derived-file chain
    for d in CHAIN.get(out, []):
        if os.path.exists(d) and mt(out) + 1 < mt(d):
            if not any(s[0] == out and s[1] == d for s in stale):
                stale.append((out, d, mt(d) - mt(out)))

# who has to be rebuilt if a given file changes
dependents = {}
for out, deps in CHAIN.items():
    for d in deps:
        dependents.setdefault(d, set()).add(out)

print()
print("staleness (output older than an input, transitive):")
if stale:
    for out, d, delta in stale:
        print("  STALE %-26s is %.0f s older than %s" % (out, delta, d))
        downs = sorted(dependents.get(out, []))
        if downs:
            print("    -> also rebuild downstream: %s" % ", ".join(downs))
else:
    print("  none - every output is newer than its inputs")

if missing:
    print()
    print("MISSING:", missing)

print()
print("build order (%d steps):" % len(STEPS))
for i, (name, outputs) in enumerate(STEPS, 1):
    print("  %d. %-24s -> %s" % (i, name, ", ".join(outputs) if outputs else "(no file output)"))

print()
print("note: run this script before bundle_outputs so the packed build_log.txt is")
print("      the log of the same build; the bundle mtime shown above predates the repack.")

print()
print("RESULT:", "PASS" if not stale and not missing else "CHECK ABOVE")

# save the log
sys.stdout = _real_stdout
with open("build_log.txt", "w") as fh:
    fh.write(time.strftime("build_all run %Y-%m-%d %H:%M:%S UTC\n\n", time.gmtime()))
    fh.write("".join(_tee.parts))
print("wrote build_log.txt", os.path.getsize("build_log.txt"), "bytes")
