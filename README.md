# XRD Expert Analyzer

A general-purpose X-ray diffraction (XRD) analysis toolkit with specialist workflows for semiconductor thin films. It supports qualitative phase identification, peak-list analysis, reference-pattern comparison, and structured reporting.

## Scope

- Qualitative phase identification from measured peak positions and intensities.
- Candidate phase comparison and explicit treatment of ambiguous or overlapping reflections.
- Thin-film interpretation with attention to substrate contributions, preferred orientation, crystallite-size broadening, and instrumental effects.
- CIF-based full-pattern candidate screening (screening aid, not a substitute for validated Rietveld refinement).
- Guidance for subsequent Rietveld refinement using GSAS-II.

## Repository layout

- `src/xrd_analysis.py` — core XRD analysis utilities.
- `src/cif_fullpattern.py` — CIF/full-pattern screening utilities.
- `docs/agent_instructions.md` — operating instructions and analytical workflow for the XRD Expert agent.
- `docs/rietveld_refinement_gsasii.md` — GSAS-II refinement workflow guidance.
- `docs/validation_status.md` — current validation record and limitations.
- `CHANGELOG.md` — version history.

## Installation

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
```

## Use

Review `docs/agent_instructions.md` for the full analytical workflow, required input checks, reporting templates, and scientific validation rules. The Python modules provide supporting utilities; inspect their docstrings and function interfaces before use.

## Scientific limitations

Qualitative matching is not definitive phase proof. Peak overlap, substrate peaks, sample displacement, zero shift, instrumental broadening, preferred orientation, and secondary phases must be considered. A CIF-based calculated-pattern comparison is a candidate-screening method; it is not full-profile Rietveld refinement. For quantitative refinement, use a validated package such as GSAS-II or FullProf and assess fit quality, parameter correlations, physical plausibility, and reference-standard performance.

See `docs/validation_status.md` for what has and has not been tested. In particular, do not interpret pending runtime checks as completed validation.

## License

No open-source license has been assigned yet. Until a license is added, all rights are reserved by default; public visibility does not itself grant permission to reuse, modify, or redistribute this code.
