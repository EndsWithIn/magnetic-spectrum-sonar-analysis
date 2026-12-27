# Comparison of Magnetic Spectrum and Sonar exports (2026-12-25)

All figures below were computed from the shared spreadsheets in Default
(`Magnetic Spectrum …xlsx`, `Sonar …xlsx`) by the scripts `analyze_spectra_sonar`,
`sonar_peaks` and `peak_comparison`. Raw tables: `sonar_peaks.csv`,
`magnetic_fft_peaks.csv`, `peak_comparison.csv`. Plots: `analysis_plots.png` (Figure 1, full-range FFT and Sonar profiles),
`analysis_zoom.png` (Figure 2, FFT 35-55 Hz and Sonar 400-540 cm) and
`analysis_43hz.png` (Figure 3, the 43.5 Hz line with per-bin markers).

Device metadata is identical across the files: iPhone17,1, app 1.3.0 (build 18233),
file format 1.21, same Chirp sheet in both Sonar files.

## Figures

- **Figure 1** (`analysis_plots.png`) — full-range comparison: FFT spectra (linear and log)
  and Sonar echo profiles for both exports.
- **Figure 2** (`analysis_zoom.png`) — zoom: FFT 35–55 Hz and Sonar 400–540 cm.
- **Figure 3** (`analysis_43hz.png`) — the 43.5 Hz line: FFT Spectrum sheet and recomputed
  raw-data FFT, 43.2–44.0 Hz, with per-bin markers.

Both files of each pair are exports from **one** session of the recording app, not two
independent runs (see audit_report.md): the file names are export times, the session
`START` matches, the Magnetic `Peak History` of 22-23-31 is an exact prefix of 22-31-36,
and both Sonar files share the same session start and identical Chirp sheet. So the
differences below are time-window differences within a session.

## Magnetic Spectrum (FFT Spectrum sheet, 2047 points, 0.049–50.3 Hz)

| export | median | DC line | top non-DC peaks (Hz @ a.u.) |
|---|---|---|---|
| 22-31-36 | 657.8 | 923,354 @ 0.0491 Hz | 0.491 @ 54,859 · 0.786 @ 34,015 · 1.007 @ 25,402 · 1.523 @ 14,938 · 1.744 @ 11,129 · 2.039 @ 9,783 |
| 22-23-31 | 702.2 | 954,013 @ 0.0492 Hz | 0.910 @ 26,411 · 1.378 @ 17,003 · 1.574 @ 15,900 · 2.042 @ 11,158 · 2.780 @ 6,892 · 3.051 @ 6,119 |

- Both spectra are dominated by the near-DC line (~0.049 Hz, ~0.9–1.0 M a.u.); on a log
  scale the noise floors collapse onto the same curve across 0.05–50 Hz.
- The non-DC peak of 22-23-31 sits at 0.91 Hz vs 0.49 Hz for 22-31-36, and its
  amplitudes are roughly half to one quarter as large.
- A narrow line near 43.5 Hz is present in **both** exports (935 a.u. @ 43.458 Hz in
  22-31-36; 911 a.u. @ 43.494 Hz in 22-23-31) against a ~500 a.u. baseline. It is real
  in the raw data, not a tracking artefact: recomputing the FFT of the `Raw data` window
  gives the same narrow line at 43.43-43.49 Hz, ~5x the local noise floor in the y
  channel (704 vs 139 a.u. in 22-31-36; 604 vs 122 in 22-23-31) and ~1.3x in z. The
  in-phase/quadrature y channel carries it; x does not. The Peak History track follows
  this line for 24% of 22-31-36 (1 952 of 8 258 points, values 43.27-43.67 Hz, in runs
  at 11-48, 57-63, 73-80, 86-102, 523-551 and 676-809 s) and 12% of 22-23-31 (433 of
  3 685 points, only the early runs up to 102 s).
- Frequency behaviour of the 43.5 Hz line: it does not drift continuously; it wanders
  during the first ~100 s of the session (43.27-43.67 Hz, the six early runs, identical
  in both exports because they are the shared prefix), then sits on flat plateaus
  later: 43.6653 Hz (0.0005 Hz spread over 86.5-102.1 s), 43.5117 Hz (0.0007 Hz over
  523-551 s) and 43.5040 Hz (0.025 Hz over 676-809 s). The plateau values are steps of
  ~0.15 Hz, several FFT bins, so it behaves like a clock/reference line rather than an
  external field that would wander smoothly. Quantisation check: the FFT grid is
  df = fs/4096 = 0.024566 Hz (22-31-36) / 0.024600 Hz (22-23-31), the same as the raw
  data's own bin width. The tracked plateau values fall within half a bin of that grid
  (22-31-36: 43.512 Hz = bin 1771.21, 43.665 Hz = bin 1777.44; 22-23-31: 43.665 Hz =
  bin 1774.97, i.e. 0.03 bin off), and the raw-FFT line centre sits on an exact bin
  (43.433 Hz = bin 1768.00; 43.494 Hz = bin 1768.01). So the line frequency is read off
  the same 4096-point grid and the step of ~0.15 Hz is ~6 bins, not sub-bin jitter.
- The `FFT Spectrum` is the spectrum of the 4096-sample `Raw data` buffer held at export
  time (fs = 100.62 Hz, df = fs/4096 = 0.024566 Hz, Nyquist 50.31 Hz). Verified by
  recomputing the FFT of the `Raw data` window: the sheet matches the z (and x, y)
  channel with log-amplitude correlation 0.999 (z, 22-31-36), peak at the same 0.0491 Hz
  bin and median amplitude ratio ~1.10. So each `FFT Spectrum` describes the ~41 s window
  that was on screen at export (22-23-31: t = 349.7–390.3 s; 22-31-36: t = 834.2–874.9 s).

## Sonar (Echo location sheet, 1440 points, 25.5–~550 cm)

| column | 21-26-14 (top peak) | 22-16-42 (top peak) |
|---|---|---|
| Crosscorrelation | 200.1 cm @ 0.737 | 29.0 cm @ 0.233 |
| Normalized CC | 494.4 cm @ 2.053 | 508.2 cm @ 0.532 |
| Crosscorrelation history 1 | 313.8 cm @ 0.651 | 25.5 cm @ 0.437 |
| Normalized CC history 1 | 313.8 cm @ 2.043 | 272.0 cm @ 0.774 |
| Crosscorrelation history 2 | 371.5 cm @ 0.947 | 25.5 cm @ 0.192 |
| Normalized CC history 2 | 371.5 cm @ 3.520 | 415.1 cm @ 0.225 |
| Crosscorrelation history 3 | 64.1 cm @ 0.599 | 25.5 cm @ 0.163 |
| Normalized CC history 3 | 480.6 cm @ 2.817 | 372.9 cm @ 0.456 |
| Crosscorrelation history 4 | 519.9 cm @ 0.796 | 336.1 cm @ 0.260 |
| Normalized CC history 4 | 519.9 cm @ 4.141 | 498.3 cm @ 1.096 |
| Crosscorrelation history 5 | 60.9 cm @ 0.916 | 513.9 cm @ 0.197 |
| Normalized CC history 5 | 493.7 cm @ 3.828 | 513.9 cm @ 1.011 |

- All 1440 rows of the two `Echo location` sheets differ, so they are separate
  measurements taken at different times of the same session.
- 21-26-14 is 3–4× larger in raw crosscorrelation throughout (column medians 0.179
  vs 0.044 for the main channel) and its normalized CC values exceed 1 (up to 4.14),
  which 22-16-42 never does (max 1.10).
- Both share a strong near-field bump at ~29 cm (0.695 @ 29.0 cm and 0.737 @
  200.1 cm in 21-26-14; 0.233 @ 29.0 cm in 22-16-42).
- Far-field structure in 21-26-14 sits at 480–520 cm; in 22-16-42 the main-channel
  normalized CC peaks at 508 cm but more weakly.

## Session length (Metadata Time)

| export | events | span (experiment time) |
|---|---|---|
| 22-16-42 | 9 | ~1410 s (ends 21:27:21) |
| 21-26-14 | 4 | ~19 s (ends 21:03:57) |

Both Sonar files share the session `START` at 21:03:35 (1798261415.4); the Magnetic
files share a `START` at 22:16:53 (1798265813.5). The Magnetic 22-31-36 log runs to
22:31:28 (~867 s of experiment time).

## Notes

- The "Speed of sound" and "Time" sheets in each Sonar file carry the same 12
  columns as "Echo location" with the axis rescaled: `Time` is exactly
  d / 17000 (i.e. 340 m/s round trip), while `Speed of sound` is v = 2 / t
  (a 1 m reflector) — the two assumptions contradict each other (e.g. at
  t = 0.0015 s the file gives 25.5 cm but 1333 m/s; the "speed" falls to 63.6 m/s at
  the far end). Treat the `Speed of sound` axis as a derived label, not a measurement.
- The Magnetic files also contain "Peak History" (8260 / 3687 numeric rows, with 2 NaN
  rows at cold start), "Raw data" (4096 rows of time and magnetic field x/y/z in µT)
  and metadata sheets. The Peak History peak-frequency track alternates between the
  near-DC line (<0.5 Hz) and the 43.5 Hz line; its values are 0.049 and 43.666 Hz at the
  two extremes.
- `peak_comparison.csv` labels the Magnetic columns run_14 / run_42; the Magnetic
  exports are 22-23-31 and 22-31-36.
