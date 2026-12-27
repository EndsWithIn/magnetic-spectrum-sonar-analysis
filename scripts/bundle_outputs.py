import zipfile, os

index_md = """# Analysis bundle - Magnetic Spectrum & Sonar (2026-12-25)

Release v1.0 (report PDF and this bundle as downloads):
https://github.com/EndsWithIn/magnetic-spectrum-sonar-analysis/releases/tag/v1.0

Key findings are in `audit_report.md`: the two files of each pair are exports of ONE
session (not two runs), the Sonar "Speed of sound" axis contradicts the distance axis,
and the Magnetic 43.5 Hz line is real in the raw data and sits on the FFT bin grid.

## Reports
- `analysis_report.md` - report (Markdown source)
- `analysis_report.pdf` - report, 5 pages, with three figures
- `analysis_report.docx` - editable Word version, figures embedded
- `audit_report.md` - audit of the data and pipeline: same-session finding, axis quirks,
  the 43.5 Hz line, the UniFi support log
- `build_log.txt` - last build_all run: file sizes, mtimes and staleness check
  (regenerated on every run, so its mtime always trails the bundle by a second or two)
- `CHANGELOG.md` - session summary: findings, artefacts, scripts, corrections

## Build
Run the scripts in this order:
1. `sonar_peaks`, 2. `magnetic_fft_peaks`, 3. `peak_comparison`, 4. `analyze_spectra_sonar`,
5. `plot_43hz_band`, 6. `report_to_pdf`, 7. `report_docx_with_images`, 8. `build_all`
(writes `build_log.txt`), 9. `bundle_outputs`, 10. `verify_bundle`, 11. `check_packed_log`.

## Verification
Two scripts check the bundle: `verify_bundle` (zip integrity and every entry
byte-identical to the file on disk) and `check_packed_log` (the packed
`build_log.txt` matches disk and its timestamp is from the same build).

## Scripts (git copy)
`scripts/` in the git project holds plain copies of the collection scripts.
The versions in the Default collection are the ones that run; an edit made
in one place is not picked up in the other, so keep them in sync by hand
(re-copy from Default after changing a script).

## Figures
- `analysis_plots.png` - FFT spectra (linear + log) and Sonar echo profiles, both runs
- `analysis_zoom.png` - zoom: FFT 35-55 Hz and Sonar 400-540 cm
- `analysis_43hz.png` - the 43.5 Hz line: FFT Spectrum sheet and recomputed raw-data FFT,
  43.2-44.0 Hz, per-bin markers

## Source data (original spreadsheets, unchanged)
- `Magnetic Spectrum 2026-12-25 22-31-36.xlsx`
- `Magnetic Spectrum 2026-12-25 22-23-31.xlsx`
- `Sonar 2026-12-25 22-16-42.xlsx`
- `Sonar 2026-12-25 21-26-14.xlsx`

The derived peak tables (`sonar_peaks.csv`, `magnetic_fft_peaks.csv`, `peak_comparison.csv`)
are kept in the Default repository, not in this bundle.

Note: the UniFi support-log zip is unrelated to this analysis and is not included.
"""

with open("README.md", "w") as fh:
    fh.write(index_md)

files = [
    "README.md",
    "analysis_report.md",
    "analysis_report.pdf",
    "analysis_report.docx",
    "audit_report.md",
    "CHANGELOG.md",
    "build_log.txt",
    "analysis_plots.png",
    "analysis_zoom.png",
    "analysis_43hz.png",
    "Magnetic Spectrum 2026-12-25 22-31-36.xlsx",
    "Magnetic Spectrum 2026-12-25 22-23-31.xlsx",
    "Sonar 2026-12-25 22-16-42.xlsx",
    "Sonar 2026-12-25 21-26-14.xlsx",
]

out = "analysis_bundle.zip"
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        if os.path.exists(f):
            z.write(f, arcname=f)
            print("added %-42s %8d bytes" % (f, os.path.getsize(f)))
        else:
            print("MISSING", f)

with zipfile.ZipFile(out) as z:
    print("entries:", len(z.namelist()))
    print("testzip:", z.testzip())
print("wrote", out, os.path.getsize(out), "bytes")
