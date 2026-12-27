# Changelog — Magnetic Spectrum & Sonar analysis (2026-12-27)

Session summary: four recordings (two Magnetic Spectrum, two Sonar) plus an
unrelated UniFi support log were analysed, cross-checked and packaged.

## Findings

- **The two files of each pair are exports of one session, not two runs.**
  The names are export times. Sonar: shared `START` at 21:03:35 (1798261415.4),
  identical `Chirp` sheet, `Metadata Time` of 21-26-14 is a prefix of 22-16-42.
  Magnetic: shared `START` at 22:16:53 (1798265813.5) and the `Peak History` of
  22-23-31 (3 687 rows) is an exact prefix of 22-31-36 (8 260 rows).
- **Magnetic `FFT Spectrum` is the spectrum of the 4096-sample `Raw data` buffer**
  in memory at export time (fs = 100.62 Hz, df = fs/4096 = 0.024566 Hz,
  Nyquist 50.31 Hz). Recomputed from `Raw data`, the z channel matches with
  log-amplitude correlation 0.999 and a median amplitude ratio ~1.10.
- **Magnetic 43.5 Hz line is real in the raw data**, not a tracking artefact:
  ~5x local noise floor in the y channel (704 vs 139 a.u. in 22-31-36), peak on
  the FFT bin grid (43.433 Hz = bin 1768.00; 43.494 Hz = bin 1768.01). It does not
  drift smoothly: flat plateaus at 43.6653 / 43.5117 / 43.5040 Hz, steps of ~6 bins.
- **Sonar axes contradict each other**: `Time` = d / 17000 (340 m/s round trip)
  while `Speed of sound` = 2 / t (1 m reflector) — 25.5 cm vs 1333 m/s at the
  same row; the "speed" falls to 63.6 m/s at the far end.
- **Sonar differences**: 21-26-14 is 3–4x larger in raw crosscorrelation
  throughout (median 0.179 vs 0.044) with normalized CC up to 4.14 (22-16-42 max
  1.10). Both share a near-field bump at ~29 cm; 21-26-14's far-field peaks sit at
  480–520 cm.
- **UniFi support log** (70 lines, 8 890 bytes): 8 errors (6x history-token load
  failed, 1x delete failed, 2x GSFont missing), 15x "UDP socket did close",
  BLE scans with "Bluetooth state: unknown". No credentials, SSIDs or URLs.
- **Data quality notes**: `Peak History` has 2 NaN rows at cold start and flickers
  between the near-DC line and 43.5 Hz; `peak_comparison.csv` labels the Magnetic
  columns run_14 / run_42.

## Artefacts produced

| file | what it is |
|---|---|
| `analysis_report.md` / `.pdf` (5 pp.) / `.docx` | the report, three figures, corrected to "export / one session" wording |
| `audit_report.md` | the audit: integrity, same-session proof, axis quirks, 43.5 Hz, UniFi log |
| `analysis_plots.png` | full-range FFT (linear + log) and Sonar echo profiles |
| `analysis_zoom.png` | FFT 35-55 Hz and Sonar 400-540 cm zoom |
| `analysis_43hz.png` | the 43.5 Hz line, per-bin markers, sheet vs recomputed raw FFT |
| `sonar_peaks.csv` | 192 rows, top peaks per column, both Sonar exports |
| `magnetic_fft_peaks.csv` | 24 rows, top FFT peaks per export |
| `peak_comparison.csv` | the two exports' peaks side by side |
| `README.md` | bundle index and build order |
| `build_log.txt` | last `build_all` run: sizes, mtimes, staleness |
| `analysis_bundle.zip` | 13 entries: reports, figures, log, source spreadsheets |

## Scripts

- Analysis: `analyze_spectra_sonar`, `sonar_peaks`, `magnetic_fft_peaks`,
  `peak_comparison`
- Audit evidence: `verify_fft_from_raw` (recomputes the raw FFT and the 43.5 Hz line;
  the one-off audit scripts were removed after the findings were written up)
- Build: `plot_43hz_band`, `report_to_pdf`, `report_docx_with_images`,
  `bundle_outputs`, `build_all` (ordered checklist + staleness check, writes the log)
- Verification: `verify_bundle`, `check_packed_log`

## Corrections made during the session

- An early note said the 43.5 Hz line was absent from 22-23-31; the zoom showed it
  in both (935 a.u. @ 43.458 Hz and 911 a.u. @ 43.494 Hz).
- The report was reworded from "two runs" to "two exports of one session" after
  the audit.
- `sonar_peaks` had been overwritten by the FFT-peak script; the two were split
  into `sonar_peaks` and `magnetic_fft_peaks`, and both CSVs reproduce exactly.
