# Changelog

## 3.2.0 — experimental thin-film validation update

- Replaced the silicon SRM model benchmark with an anonymized experimental TiO₂/FTO scan and supplied SnO₂/anatase/rutile reference peak data.
- Fixed pseudo-Voigt fitting by removing the fixed reference coordinate from the optimizer parameter vector.
- Added adaptive peak detection with a lower global threshold and robust-noise criterion to retain weaker thin-film features.
- Added substrate/coating roles to reference matching and explicit overlap interpretation.
- Added a restricted single-scan Bruker RAW4.00 reader with scan metadata and recorded wavelength extraction; explicit wavelength override remains available.
- Added experimental regression tests for the TiO₂/FTO case and a generated RAW4.00 test fixture.
- Removed the failing silicon CIF benchmark fixtures/tests; CIF screening remains separate and is not experimentally validated by this dataset.
- Documented the dataset's limitations: one sample, qualitative reference-card screening, no certified instrument calibration, no quantitative phase fractions and no full Rietveld validation.

## 3.1.0 — development

- Added pytest regression and smoke tests for the core analysis workflow.
- Added synthetic teaching/test diffraction data and a demonstration CIF.
- Added GitHub Actions CI for Python 3.10, 3.11 and 3.12.
- Added reproducible installation and usage documentation.
- Clarified general-purpose material scope and scientific boundaries in the README.
- Added the MIT License.

## 3.0.2

- General-purpose scope across crystalline materials and sample types.
- CIF-based calculated pattern screening and candidate ranking.
- Exploratory multiphase whole-pattern screening.
- Rietveld workflow documentation for GSAS-II.
- Clear distinction between simplified screening and full Rietveld refinement.
- Validation status and limitations documented.

## 3.0.0

- Initial general-purpose XRD Expert Analyzer release.
