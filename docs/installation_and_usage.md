# Installation, development and usage

## Requirements

- Python 3.10, 3.11 or 3.12.
- pip and a virtual environment.
- Runtime dependencies are listed in `requirements.txt`.
- Development/test dependencies are listed in `requirements-dev.txt`.
- CIF-based screening requires pymatgen; the core peak-analysis script does not need CIF parsing.

## Reproducible local setup

```bash
python -m venv .venv
# Linux/macOS
source .venv/bin/activate
# Windows PowerShell
.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
```

For strict reproducibility, record the Python version and freeze the resolved environment after successful installation with `python -m pip freeze > environment-lock.txt`.

## Run the core analysis

The core reader accepts numeric two-column XY/CSV/TXT files and a restricted single-scan Bruker RAW4.00 layout. For RAW4, the recorded used wavelength is applied automatically unless `--wavelength` explicitly overrides it. Multiscan/multibank RAW4 variants and other Bruker RAW versions are not currently supported.

```bash
python src/xrd_analysis.py examples/data/tio2_fto_experimental.xy \\
  --wavelength 1.5406 \\
  --reference-csv examples/reference/tio2_fto_reference_peaks.csv \\
  --substrate-phase SnO2_FTO \\
  --coating-phase Anatase --coating-phase Rutile \\
  --outdir xrd_results
```

For a supported native RAW4.00 file:

```bash
python src/xrd_analysis.py measurement.raw \\
  --reference-csv examples/reference/tio2_fto_reference_peaks.csv \\
  --substrate-phase SnO2_FTO \\
  --coating-phase Anatase --coating-phase Rutile \\
  --outdir xrd_results
```

The output directory contains a peak table, JSON summary, optional role-aware positional matches and an XRD plot.

## Run CIF-derived candidate screening

```bash
python src/cif_fullpattern.py pattern.xy --cif-dir cif_candidates --wavelength 1.5406 --outdir cif_xrd_results
```

The simplified profile fit is exploratory screening only. It is not full Rietveld refinement and does not provide quantitative phase fractions. The TiO₂/FTO reference table contains peak positions, not complete CIF structural models.

## Run tests

```bash
python -m compileall -q src tests
python -m pytest -q
```

The regression suite includes a real anonymized TiO₂/FTO XY scan, a generated RAW4.00 fixture, synthetic core tests and substrate-aware reference matching. The TiO₂/FTO case is not a certified reference-material measurement.

## Experimental data checklist

Record radiation source and wavelength, Kα1/Kα2 handling, geometry, optics, detector, scan settings, sample/substrate/holder, sample preparation, calibration standard, preprocessing history and reference database/card source. Keep original scans unchanged. Validate phase assignments against multiple reflections and competing candidates.

## Rietveld refinement

For full-profile structural refinement, use GSAS-II or FullProf. This repository provides workflow guidance but does not bundle or execute either refinement engine. See `docs/rietveld_refinement_gsasii.md`.
