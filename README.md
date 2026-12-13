# XRD Expert Analyzer

**General-purpose X-ray diffraction analysis toolkit and agent workflow**, with workflows for phase identification, peak analysis, crystallographic calculations, CIF reference screening, and preparation/review of full-pattern Rietveld refinement.

The project is intended for crystalline materials broadly: powders, bulk polycrystals, thin films, coatings, nanomaterials, ceramics, metals, minerals, catalysts, battery materials and multiphase systems.

> **Research-use caution:** The current Python utilities provide peak detection/fitting and CIF-derived candidate screening. They do not constitute a complete, validated Rietveld refinement or certified quantitative phase-analysis package. See [validation status](docs/validation_status.md).

## Repository contents

- `src/xrd_analysis.py` — two-column pattern reader, peak detection, pseudo-Voigt peak fitting, Bragg d-spacing, positional reference matching and selected lattice-metric fits.
- `src/cif_fullpattern.py` — CIF-derived calculated-pattern screening and exploratory profile-mixture comparison (requires pymatgen).
- `docs/agent_instructions.md` — full XRD Expert agent instructions, analytical workflow, templates and scientific validation rules.
- `docs/installation_and_usage.md` — reproducible setup and example commands.
- `docs/rietveld_refinement_gsasii.md` — workflow for genuine Rietveld refinement in GSAS-II.
- `docs/validation_status.md` — completed checks, pending tests and scientific limitations.
- `tests/` — automated regression and smoke tests.
- `examples/` — clearly labelled synthetic teaching/test data and a demonstration CIF.
- `.github/workflows/tests.yml` — GitHub Actions test workflow for Python 3.10–3.12.

## Quick start

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Run the core analysis on the synthetic demonstration scan:

```bash
python src/xrd_analysis.py examples/data/synthetic_demo.xy \
  --wavelength 1.5406 \
  --reference-csv examples/reference/synthetic_demo_reference.csv \
  --outdir xrd_results
```

Run CIF candidate screening:

```bash
python src/cif_fullpattern.py examples/data/synthetic_demo.xy \
  --cif-dir examples/cif \
  --wavelength 1.5406 \
  --outdir cif_xrd_results
```

Confirm the actual radiation and wavelength for your own instrument; the value above is a demonstration setting only.

## Automated testing

GitHub Actions runs source compilation and pytest on Python 3.10, 3.11 and 3.12 for pushes and pull requests to `main`. The CIF integration test runs when pymatgen is installed; the workflow installs the declared runtime dependencies.

A green CI run confirms that the included software tests passed in that CI environment. It does **not** establish scientific validity for every instrument, material, phase or sample geometry.

## Scientific boundaries

- Positional reference matches are screening evidence, not definitive phase identification.
- CIF-generated patterns depend on correct CIF metadata, symmetry, radiation and instrument assumptions.
- The simplified CIF fitting model is not a full Rietveld engine. Its residual score is not Rwp, and its scale factors are not weight or volume fractions.
- The core script's optional Gaussian instrumental-width subtraction is an approximation; use a suitable standard and profile model for defensible size analysis.
- Quantitative phase analysis and publication-grade Rietveld refinement require validated structural/instrument models and software such as GSAS-II or FullProf.
- Do not assign a phase from one coincident reflection. Assess multiple lines, overlaps, substrate/sample-holder contributions, texture, broadening, sample displacement and zero shift.

Read [the complete analytical workflow](docs/agent_instructions.md) and [validation record](docs/validation_status.md) before using results in a manuscript or thesis.

## Contributing

Bug reports, reproducible examples, tests and documentation improvements are welcome. See [installation and usage](docs/installation_and_usage.md) for development setup. Please do not submit confidential or unpublished experimental data without permission.

## License

No open-source licence has been assigned yet. Until the copyright holder adds a licence, all rights are reserved by default. Public visibility does not itself grant permission to reuse, modify or redistribute this repository.
