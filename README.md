# XRD Expert Analyzer

**XRD Expert Analyzer** is a general-purpose X-ray diffraction analysis toolkit and agent workflow, specialized for semiconductor thin films and other crystalline materials. It provides peak detection and fitting, Bragg d-spacing calculations, positional reference matching, substrate-aware screening and preparation guidance for full-pattern refinement.

The intended application scope includes powders, bulk polycrystals, thin films, coatings, nanomaterials, semiconductors, ceramics, metals, minerals, catalysts, battery materials and multiphase systems.

> **Scientific-use statement:** This repository is under active v3.2.0 development. The TiO₂/FTO experimental dataset provides one real thin-film regression case. The software is not a universally experimentally validated phase-identification system, certified quantitative phase-analysis package or full Rietveld refinement engine. See [Validation status](docs/validation_status.md).

## Current development status

### Implemented

- Pattern reading from two-column XY/CSV/TXT and a restricted single-scan Bruker RAW4.00 layout.
- RAW4 metadata extraction, including the recorded used wavelength and Kα1/Kα2 values; an explicit CLI wavelength overrides the recorded value.
- Adaptive peak detection intended to retain weaker reflections in patterns dominated by intense substrate peaks.
- Pseudo-Voigt peak fitting with the fixed reference coordinate removed from the optimizer parameter vector.
- Bragg d-spacing calculations, positional reference matching and selected lattice-metric calculations.
- Substrate/coating role-aware matching using a `role` field in the reference CSV or CLI phase-role overrides.
- Experimental TiO₂/FTO regression data and supplied SnO₂/anatase/rutile reference peak lists, with anonymized derived scan data.
- GitHub Actions workflow configured for Python 3.10, 3.11 and 3.12.
- MIT open-source licence.

### Important boundaries

- The Bruker reader supports only the single-scan RAW4.00 layout exercised by the regression fixture. It does not claim support for all Bruker RAW versions, multiscan or multibank files.
- The included TiO₂/FTO measurement is an experimental sample, not a certified reference standard. It tests data handling and analysis behavior; it does not calibrate the instrument.
- Reference matching is positional screening. Role labels help distinguish substrate and coating candidates but do not prove phase identity or automatically subtract the substrate pattern.
- The supplied reference-card peak lists are not complete CIF structures.
- The CIF-derived screening utility remains separate and is not experimentally validated by the TiO₂/FTO case.
- No quantitative phase fractions, validated crystallite sizes or full Rietveld metrics are produced by the core workflow.

## Repository structure

- `src/xrd_analysis.py` — XY and restricted RAW4.00 import, adaptive peak detection, pseudo-Voigt fitting, d-spacing and role-aware reference matching.
- `src/cif_fullpattern.py` — CIF-derived calculated-pattern screening and exploratory profile-mixture comparison; not full Rietveld refinement.
- `docs/agent_instructions.md` — XRD Expert agent workflow and scientific validation rules.
- `docs/installation_and_usage.md` — installation guidance and example commands.
- `docs/rietveld_refinement_gsasii.md` — workflow guidance for genuine full-pattern Rietveld refinement.
- `docs/validation_status.md` — TiO₂/FTO validation case, tests, interpretation and limitations.
- `tests/` — automated regression and smoke tests.
- `examples/data/` — synthetic test data and anonymized experimental TiO₂/FTO scan.
- `examples/reference/` — synthetic and TiO₂/FTO reference peak tables.
- `.github/workflows/tests.yml` — GitHub Actions matrix for Python 3.10–3.12.

## Installation

```bash
python -m venv .venv

# Linux/macOS
source .venv/bin/activate

# Windows PowerShell
.venv\\Scripts\\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

## Quick start

Analyze the included TiO₂/FTO experimental XY fixture:

```bash
python src/xrd_analysis.py examples/data/tio2_fto_experimental.xy \
  --wavelength 1.5406 \
  --reference-csv examples/reference/tio2_fto_reference_peaks.csv \
  --substrate-phase SnO2_FTO \
  --coating-phase Anatase --coating-phase Rutile \
  --outdir tio2_results
```

Analyze a supported single-scan Bruker RAW4.00 file (the recorded wavelength is used automatically unless overridden):

```bash
python src/xrd_analysis.py measurement.raw \
  --reference-csv examples/reference/tio2_fto_reference_peaks.csv \
  --substrate-phase SnO2_FTO \
  --coating-phase Anatase --coating-phase Rutile \
  --outdir xrd_results
```

Run tests:

```bash
python -m pytest -q
```

## Scientific scope and limitations

- Multiple reflections and competing phases must be considered; a single positional match is not definitive identification.
- Thin-film patterns must be interpreted with substrate/sample-holder contributions, peak overlap, preferred orientation, sample displacement, zero shift, and instrument broadening in mind.
- Adaptive detection may identify noise-related local maxima; inspect prominence, signal-to-noise and fit quality.
- The CIF fitting utility uses a simplified profile and background model. Its normalized residual score is not Rietveld `Rwp`, and its scale factors are not weight or volume fractions.
- The optional instrumental-width subtraction in the core script is an approximation. Defensible crystallite-size analysis requires a suitable instrumental standard and profile model.
- Quantitative phase analysis and publication-grade Rietveld refinement require a validated structural/instrumental model and a dedicated package such as GSAS-II or FullProf.

## Licence

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for the full licence text.
