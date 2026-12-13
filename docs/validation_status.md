# Validation status — XRD Expert Analyzer 3.0.x

This document records the boundary between completed software checks and tests that remain outstanding. Do not describe pending tests as passed.

## Completed checks

### Python syntax
- `xrd_analysis.py`: syntax compilation passed.
- `cif_fullpattern.py`: syntax compilation passed.

### Standard pipeline smoke test
- Input: synthetic demonstration dataset with 5,001 points spanning 20–70° 2theta at 0.01° steps.
- Radiation parameter: Cu Kα, 1.5406 Å.
- Outcome: the standard analysis pipeline detected 21 peaks and generated a peak table, JSON summary and interactive HTML plot.
- Interpretation: verifies execution of the standard pipeline on a synthetic input; it does not validate phase identification accuracy on experimental data.

### Silicon reference-position check
- Reference: NIST SRM 640f silicon certified lattice parameter, 0.5431144 nm at 22.5 °C.
- Input: controlled synthetic Cu Kα1 pattern generated from expected silicon reflections.
- Outcome: six expected reference reflections were detected and position-matched; the reported maximum 2theta difference was approximately 0.0163°.
- Interpretation: a synthetic peak-position check only. Because the pattern was generated from the reference structure, it is not an independent experimental validation and does not establish instrument calibration performance.

## Pending checks
1. Install and runtime-test the CIF workflow with the declared `pymatgen` dependency.
2. Build a benchmark set of independently sourced, compositionally and crystallographically verified CIFs.
3. Compare simulated patterns with measured patterns collected under documented radiation and instrument conditions.
4. Test candidate ranking with competing structures, overlapping reflections, preferred orientation, broadening and background variation.
5. Obtain a measured certified reference-material dataset and associated certificate/instrument metadata.
6. Calibrate the instrument profile in GSAS-II using the standard.
7. Perform a full Rietveld refinement using the certified structure and appropriate instrument/profile model.
8. Inspect difference curves, Rwp, Rp, goodness-of-fit, parameter uncertainties, correlations, constraints and physically meaningful refined values.
9. Repeat on an independent dataset and archive the complete refinement project and logs.

## Acceptance criteria for the next validation stage
- CIF-generated reflection positions agree with independently calculated/reference positions within a tolerance justified by radiation, instrument resolution and metadata.
- Candidate ranking is stable under reasonable background and profile variations and does not rely on a single coincident reflection.
- Full GSAS-II refinement converges without unphysical parameter values or unresolved systematic residuals.
- Refined certified-standard lattice parameter is consistent with the certificate within a justified uncertainty budget.
- All reported metrics are explicitly identified as screening metrics or genuine Rietveld metrics.

## Known environment limitation during preparation

At the time of package preparation, `pymatgen` and GSAS-II were not installed in the execution environment, and package-network access was unavailable. Therefore, CIF runtime validation and certified-standard GSAS-II refinement were not executed.
