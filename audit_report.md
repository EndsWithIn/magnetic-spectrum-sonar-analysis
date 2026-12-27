# Audit of the analysis pipeline and source data (2026-12-25 recordings)

Scripts used: `audit_everything` (checks) and `audit_deep` (findings).

## 1. Integrity

- All four source .xlsx files pass a zip integrity test; sizes match the originals.
- `analysis_bundle.zip`: 10 entries, integrity test passes, every entry is byte-identical
  to the file on disk.
- Recomputed peaks reproduce the stored CSVs exactly: 0 mismatches in `sonar_peaks.csv`
  (top peak for each of 12 columns x 2 runs), 0 mismatches in `magnetic_fft_peaks.csv`
  (12 peaks x 2 runs).
- All numbers quoted in `analysis_report.md` are present in the derived CSVs.

## 2. The two files of each pair are snapshots of ONE session, not two runs

Magnetic Spectrum:

- Both files have the same session `START` (system time 1798265813.5 = 2026-12-25 22:16:53
  UTC-8) and identical device metadata.
- `Peak History` of 22-23-31 (3 687 rows, 0–390.3 s) is an exact prefix of 22-31-36
  (8 260 rows, 0–874.9 s): all 3 687 overlapping rows are identical.
- `Metadata Time`: 22-23-31 holds events up to 22:22:25 (export at 22:23:31), 22-31-36 up
  to 22:31:28 (export at 22:31:36). The filename timestamps are export times.
- `Raw data` is a 4096-sample rolling buffer (~40.7 s at 100.62 Hz): 22-23-31 holds
  t = 349.7–390.3 s, 22-31-36 holds t = 834.2–874.9 s.
- The FFT grid matches that buffer: df = 0.024566 Hz = fs/4096, fmax 50.31 Hz = Nyquist,
  so each `FFT Spectrum` is the spectrum of the 40-s window that was in the buffer at
  export time. The spectral differences between the two files are therefore a
  time-window difference within one session, not run-to-run variability.

Sonar:

- Both files share the same session `START` (1798261415.4 = 21:03:35 UTC-8) and the
  `Chirp` sheets are byte-identical (2049 rows).
- `Metadata Time` of 21-26-14 is a prefix (START, PAUSE 18.886 s, START) of 22-16-42
  (8 events to 1410.3 s). Export times fit: 21:26:14 vs 22:16:42.
- `Echo location` profiles differ in all 1440 rows, so they are separate measurements
  taken at different times of the session, not two exports of the same measurement.

## 3. Axis quirks in the Sonar sheets

- Distance axis: d[cm] = 17000 * t[s], i.e. it assumes a round-trip speed of 340 m/s.
- "Speed of sound" axis: v[m/s] = 2 / t[s], i.e. it assumes a 1 m reflector (2 m path).
- The two assumptions contradict each other: at t = 0.0015 s the file gives
  d = 25.5 cm (-> 340 m/s) but v = 1333.3 m/s; at the far end v falls to 63.6 m/s.
  The Speed of sound sheet is therefore not derived from the distance axis, and its
  values above ~1000 m/s are not physical air speeds.
- `Time` sheet is exactly d / 17000, so it carries no extra information.

## 4. Normalized CC

- 21-26-14 reaches 4.14 in `Normalized CC history 4`; 22-16-42 never exceeds 1.10.
  A normalized cross-correlation above 1 means the normalisation denominator changed
  between the two measurements (different reference energy), not a larger echo only.

## 5. Anomalies in the derived files

- `peak_comparison.csv` labels the Magnetic block's columns `run_14` / `run_42`
  (the Sonar suffixes); the Magnetic runs are 22-23-31 and 22-31-36.
- `Peak History` in both Magnetic files has 2 NaN peak-frequency rows at t = 0 and
  0.02 s (cold start), and the "peak frequency" jumps between <0.5 Hz and ~43.7 Hz
  (bimodal histogram: 6 303 low vs 1 952 near 43.7 Hz in 22-31-36) — the tracker is
  flickering between the DC-leakage line and the 43.5 Hz line.

## 6. UniFi support log (previously unopened)

- Zip holds `UniFi_SupportLog_2026-12-26T11-49-49Z/2026-12-26T11-49-49Z.log`, 8 890 bytes,
  70 lines, ~11:49:33–11:49:49Z.
- Severities: 43 NOTICE, 10 INFO, 8 ERROR, 2 FAULT.
- Errors: 6x "PersistentHistoryTokenManager: Loading history token failed" (Cocoa 260,
  file missing), 1x "DataStack: Loading history token failed", 1x "Deleting history token
  failed" (Cocoa 4), 2x "GSFont: file doesn't exist".
- Repetition: 15x "LANUbiquitiDeviceDiscoverer: UDP socket did close", 4x "Starting BLE
  discovery scan" with "Bluetooth state: unknown", 3x "Starting discovery".
- Header: iPhone17,1, iOS 27.3 (24C69), app 11.1.2 (4), report key UUID — no credentials,
  no SSIDs, no URLs other than the Firebase debug-log hint.
