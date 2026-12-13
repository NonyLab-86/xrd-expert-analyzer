# Installation, development and usage

## Requirements

- Python 3.10, 3.11 or 3.12.
- pip and a virtual environment.
- Runtime dependencies are listed in `requirements.txt`.
- Development/test dependencies are listed in `requirements-dev.txt`.
- CIF-based screening requires pymatgen. The core peak-analysis script does not need CIF parsing.

## Reproducible local setup

From the repository root:

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

For a core-only environment, install `requirements.txt`. For development, use `requirements-dev.txt`, which includes the runtime dependencies and pytest.

For strict long-term reproducibility, record the Python version and freeze the resolved environment after successful installation:

```bash
python --version
python -m pip freeze > environment-lock.txt
```

The repository does not yet pin every transitive dependency; the freeze file should be generated in the target operating system/environment and committed only after review.

## Run the core analysis

Input is a numeric two-column file containing 2theta in degrees and intensity. Comment lines beginning with `#` and nonnumeric header rows are ignored by the reader.

```bash
python src/xrd_analysis.py examples/data/synthetic_demo.xy \
  --wavelength 1.5406 \
  --reference-csv examples/reference/synthetic_demo_reference.csv \
  --outdir xrd_results
```

The output directory contains a peak table and JSON summary, positional reference matches if requested, and an interactive HTML plot when Plotly is available.

Options can be inspected with:

```bash
python src/xrd_analysis.py --help
```

## Run CIF-derived candidate screening

Place valid CIF files in a directory and run:

```bash
python src/cif_fullpattern.py examples/data/synthetic_demo.xy \
  --cif-dir examples/cif \
  --wavelength 1.5406 \
  --outdir cif_xrd_results
```

Outputs include a ranked candidate table, JSON summary and (when Plotly is available) an HTML screening plot. The simplified profile fit is an exploratory candidate-screening method only. It is not a complete Rietveld refinement, does not refine a full crystallographic model, and does not provide quantitative phase fractions.

## Run tests

```bash
python -m compileall -q src tests
python -m pytest -q
```

The CIF integration test uses `pytest.importorskip("pymatgen")`; it is skipped if pymatgen is not installed. The GitHub Actions workflow installs all runtime dependencies and is intended to run that integration test.

## Demonstration-data policy

All files in `examples/` are synthetic teaching or software-test fixtures. They are not measured laboratory scans, certified reference-material data, or authoritative phase-reference records. Do not cite them as experimental evidence or use them to claim instrument calibration.

## Experimental data checklist

Before analyzing a real pattern, record:
- radiation source and wavelength, including Kα1/Kα2 handling;
- geometry, optics, detector and scan settings;
- sample/substrate/holder and sample preparation;
- calibration standard and instrument profile, if available;
- preprocessing already applied to the scan;
- reference database/CIF source and version.

Keep original scans unchanged and preserve the metadata. Validate all phase assignments against multiple reflections and competing candidates. See `docs/agent_instructions.md` and `docs/validation_status.md`.

## Rietveld refinement

For full-profile structural refinement, use GSAS-II or FullProf. This repository provides a workflow guide but does not bundle or execute either refinement engine. See `docs/rietveld_refinement_gsasii.md`.
