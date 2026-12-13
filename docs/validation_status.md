# Validation status — XRD Expert Analyzer 3.2.0

This document distinguishes automated software tests from scientific interpretation. The TiO₂/FTO case is a real experimental thin-film scan with supplied reference-card peak data. It is not a certified reference-material measurement and does not validate instrument calibration, quantitative phase fractions or universal phase-identification accuracy.

## Experimental case used for regression

The former silicon structural-model benchmark has been removed and replaced by an anonymized TiO₂-on-FTO experimental dataset.

Included fixtures:

- `examples/data/tio2_fto_experimental.xy`: converted, un-smoothed two-column experimental scan derived from the user's Bruker RAW4 measurement. Acquisition identity fields are not included in this XY fixture.
- `examples/reference/tio2_fto_reference_peaks.csv`: reflection positions transcribed from the supplied reference cards, with phase roles explicitly marked.
- The original RAW4 binary and the full RTF/PDF reference-card files are not published in this repository. A small generated RAW4 fixture is constructed in the tests to exercise the importer without publishing the original acquisition file.

The supplied measurement metadata were: single locked-coupled scan; 2θ start 20.000°; step 0.0199305°; 3513 points; end approximately 89.9959°; recorded used wavelength 1.5406 Å; Kα1 1.5406 Å; Kα2 1.54439 Å; Kα2/Kα1 ratio 0.5; generator 40 kV and 40 mA; step time approximately 187.002 ms. The software reads wavelength from RAW4 metadata unless the user explicitly overrides it. The XY fixture does not embed personal/site/date metadata.

### Reference data

The test reference table contains these supplied phase groups:

- SnO₂ (FTO substrate), PDF 00-041-1445 — role `substrate`.
- Anatase TiO₂, PDF 00-021-1272 — role `coating`.
- Rutile TiO₂, PDF 00-021-1276 — role `coating`.

These are positional reference data supplied for qualitative screening. They are not raw database files, certified reference materials or complete CIF structural models. Card peak positions depend on the stated card and radiation convention; the software does not infer or correct a systematic zero shift from these matches.

## Implemented validation and regression checks

The new test suite covers:

1. Bragg d-spacing calculation.
2. XY import, sorting, duplicate-angle aggregation and invalid input rejection.
3. Synthetic peak detection and CLI output regression.
4. Pseudo-Voigt fitting with the reference coordinate fixed outside the optimizer parameter vector.
5. Detection of weaker experimental features in the TiO₂/FTO scan, including features near 48.05° and 54.58°.
6. Substrate-aware reference matching, including the overlapping SnO₂ (200)/anatase (004) region near 37.8°.
7. Single-scan Bruker RAW4.00 parsing, wavelength metadata and unsupported-file rejection.
8. End-to-end CLI analysis from RAW4 input, role-aware reference matching and output generation.

The RAW4 parser intentionally supports only the single-scan RAW4.00 layout verified against the supplied acquisition. It rejects files with multiple or ambiguous scan blocks and unsupported terminal-data layouts rather than guessing. It is not a general parser for every Bruker RAW version or every RAW4 multi-bank variant.

## Scientific interpretation demonstrated by the dataset

The strongest measured reflections around 26.5°, 33.7°, 37.8°, 51.5°, 61.6° and 65.5° are consistent with major SnO₂/FTO substrate contributions. The feature around 25.34° is positionally consistent with anatase (101), and the weaker feature near 48.08° is close to anatase (200). The region near 37.8° contains overlapping SnO₂ (200) and anatase (004) reference positions. These matches are screening evidence only; a blank FTO substrate scan and further independent coating reflections are needed to make stronger phase claims. The current fixture does not establish rutile as a present phase merely because a reference reflection can be matched within tolerance.

## Known limitations and remaining work

- Peak detection is more sensitive to weak peaks than the former global threshold, but it can return noise-related candidates. Review local signal-to-noise, fit quality and repeatability before assigning phases.
- Pseudo-Voigt fitting is now executable; weak or overlapping peaks may still have low fit quality. The output marks fits as low quality when the fit statistic or width bound is inadequate.
- Substrate-aware matching depends on the user-provided `role` column or CLI phase-role overrides. It does not automatically learn the substrate composition or subtract a blank-substrate pattern.
- The RAW4 reader supports the verified single-scan RAW4.00 layout only. Multiscan, multibank and other RAW formats remain unsupported.
- The reference-card data are qualitative peak lists, not CIF structures. CIF-based full-pattern screening remains a separate experimental feature and is not validated by this TiO₂ case.
- No instrument-profile calibration, Scherrer size validation, quantitative phase analysis or full GSAS-II/FullProf Rietveld refinement has been completed.
- This experimental dataset is one thin-film/FTO case. Independent samples, blank substrates, additional phases and certified standards are required before broad experimental validation can be claimed.

## Acceptance boundary

A passing GitHub Actions matrix establishes that the implemented tests run on the supported Python versions. It does not establish that every phase assignment is correct. Scientific claims must remain proportional to the evidence and explicitly account for substrate peaks, overlap, reference uncertainty, wavelength convention, sample displacement and instrumental effects.
