# XRD Expert Analyzer

**XRD Expert Analyzer** is a general-purpose X-ray diffraction (XRD) analysis toolkit and agent workflow, with a specialization in semiconductor thin films and other crystalline materials. It combines qualitative phase-identification support, peak analysis, crystallographic calculations, CIF-derived reference-pattern screening, and preparation guidance for full-pattern Rietveld refinement.

The intended application scope includes powders, bulk polycrystals, thin films, coatings, nanomaterials, semiconductors, ceramics, metals, minerals, catalysts, battery materials and multiphase systems.

> **Scientific-use statement:** This repository is in active v3.1.0 development. The included Python tools support peak analysis and exploratory CIF-based pattern screening. They are not a fully experimentally validated phase-identification system, a certified quantitative phase-analysis package, or a full Rietveld refinement engine. See [Validation status](docs/validation_status.md).

## Current development status

### Implemented

- General-purpose XRD analysis workflow and agent instructions, including a focus on semiconductor thin films.
- Pattern reading, peak detection and fitting, Bragg d-spacing calculations, positional reference matching and selected lattice-metric calculations.
- CIF-derived calculated-pattern screening and candidate ranking using `pymatgen`.
- Exploratory multiphase profile-mixture screening, with explicit warnings that its scores and scale factors are not Rietveld metrics or quantitative phase fractions.
- GSAS-II workflow documentation for carrying out genuine full-pattern Rietveld refinement.
- Synthetic teaching fixtures and automated regression/smoke tests.
- GitHub Actions workflow configured for Python 3.10, 3.11 and 3.12.
- MIT open-source licence.

### Current test status

The latest checked GitHub Actions matrix run (#15) **failed in all three Python versions** during test collection. The CIF module's `pymatgen` diffraction import raised an `ImportError`, which was surfaced as a `SystemExit`. An earlier CI run also exposed an incompatible use of the `Lattice.crystal_system` attribute; that code has since been corrected using the space-group information.

The dependency/import issue is not yet resolved. Therefore, **CI must not currently be described as passing**. Check the [GitHub Actions runs](https://github.com/NonyLab-86/xrd-expert-analyzer/actions) for the latest status.

The earlier local test record reported 7 passed and 1 skipped, with the CIF integration test skipped because the required CIF runtime dependency was unavailable in that local environment. These results are software checks on synthetic fixtures, not experimental validation.

## Repository structure

- `src/xrd_analysis.py` — core pattern analysis, including peak detection/fitting, d-spacing, reference-position matching and selected lattice-metric calculations.
- `src/cif_fullpattern.py` — CIF-derived calculated-pattern screening and exploratory profile-mixture comparison; requires a working `pymatgen` diffraction installation.
- `docs/agent_instructions.md` — full XRD Expert agent instructions, analytical workflow, output templates and scientific validation rules.
- `docs/installation_and_usage.md` — installation guidance and example commands.
- `docs/rietveld_refinement_gsasii.md` — workflow guidance for genuine Rietveld refinement in GSAS-II.
- `docs/validation_status.md` — software checks completed, CI status, outstanding scientific validation and limitations.
- `tests/` — automated regression and smoke tests.
- `examples/` — synthetic demonstration data and a teaching CIF; these are not certified reference data.
- `.github/workflows/tests.yml` — GitHub Actions matrix for Python 3.10–3.12.

## Installation

Use a supported Python environment and install the development requirements:

```bash
python -m venv .venv

# Linux/macOS
source .venv/bin/activate

# Windows PowerShell
.venv\\Scripts\\Activate.ps1

python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

The CIF-screening module additionally requires a working `pymatgen` XRD/diffraction installation. The dependency configuration and CI import issue are currently being resolved; successful installation of the base `pymatgen` package alone should not be assumed to guarantee that the diffraction submodule is available.

## Quick start

Run the core analysis on the synthetic demonstration scan:

```bash
python src/xrd_analysis.py examples/data/synthetic_demo.xy \\
  --wavelength 1.5406 \\
  --reference-csv examples/reference/synthetic_demo_reference.csv \\
  --outdir xrd_results
```

Run CIF candidate screening (after installing and verifying the required `pymatgen` diffraction dependencies):

```bash
python src/cif_fullpattern.py examples/data/synthetic_demo.xy \\
  --cif-dir examples/cif \\
  --wavelength 1.5406 \\
  --outdir cif_xrd_results
```

The wavelength value above is a demonstration setting only. Use the radiation source and wavelength appropriate to the actual diffractometer and measurement.

Run the automated tests:

```bash
python -m pytest -q
```

## Scientific scope and limitations

- Peak-position matches are screening evidence, not definitive phase identification.
- Phase assignments should be supported by multiple reflections and consideration of competing phases, peak overlap, substrate/sample-holder signals, preferred orientation, crystallite-size and strain broadening, sample displacement and zero shift.
- CIF-derived patterns depend on the correctness of the CIF, symmetry interpretation, radiation wavelength and measurement assumptions.
- The CIF fitting utility uses a simplified profile and background model. Its normalized residual score is **not** a Rietveld `Rwp`, and its scale factors are **not** weight or volume fractions.
- The current core-script instrumental-broadening subtraction is an approximation. Defensible crystallite-size analysis requires an appropriate instrumental standard and profile model.
- Quantitative phase analysis and publication-grade Rietveld refinement require a validated structural and instrumental model and a dedicated package such as GSAS-II or FullProf.

### Experimental validation still outstanding

The following have not been completed or confirmed for this repository update:

1. CIF integration benchmarking against independently verified crystallographic structures and calculated reference patterns.
2. Validation using an experimental scan of a certified reference material, together with its certificate and instrument metadata.
3. Instrument-profile calibration and a genuine full Rietveld refinement in GSAS-II (or FullProf), including evaluation of observed/calculated/difference curves, refinement statistics, parameter uncertainties and physical plausibility.
4. Independent experimental validation across representative materials, phases and sample geometries.

Synthetic test fixtures are for software regression and demonstration only. They must not be presented as experimental evidence of phase identity, instrument calibration, phase purity or material performance.

## Contributing

Bug reports, reproducible software examples, tests and documentation improvements are welcome. Please include the Python version, dependency versions, a minimal reproducible example and the exact error message. Do not upload confidential or unpublished experimental data without permission.

## Licence

This project is licensed under the **MIT License**. See [LICENSE](LICENSE) for the full licence text.
