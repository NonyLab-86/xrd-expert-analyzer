# Full Rietveld refinement hand-off (GSAS-II)

The plugin's CIF screening script is not a Rietveld engine. Use GSAS-II for an actual refinement and retain the `.gpx` project plus exported plots/tables.

## Preparation checklist
1. Use the original scan or a minimally processed profile; do not use smoothed or background-subtracted data unless the refinement model explicitly accounts for those operations.
2. Confirm wavelength/spectrum, geometry, detector, scan step and instrument parameters. Prefer an instrument parameter file calibrated with a suitable standard measured under matching conditions.
3. Verify each CIF's formula, space group, setting, occupancies, coordinates and provenance. Convert to a GSAS-II phase only after checking the model.
4. Add the measured histogram and instrument profile; define excluded regions only for documented artefacts.
5. Start with background and phase scale factors, then refine justified zero/sample displacement and cell parameters. Add profile terms, preferred orientation, size/strain, absorption and atomic parameters in stages only where identifiable.
6. Inspect observed/calculated/difference curves, Bragg markers, parameter standard uncertainties/correlations, Rwp/Rp/Rexp/chi-square and physically plausible values after each stage.
7. Compare alternative phase sets; do not add phases just to reduce Rwp marginally. Avoid over-parameterization.
8. Quantitative phase fractions require validated scale-factor treatment, suitable structural models and relevant absorption/microabsorption corrections. Do not report uncorrected scale factors as wt.%.

## Minimum reporting package
- Raw data and metadata; instrument parameter file and calibration standard details.
- GSAS-II version, `.gpx` project, phase CIF sources and model assumptions.
- Refinement range, background, excluded regions, profile function, constraints/restraints and parameter sequence.
- Observed/calculated/difference plot with Bragg positions.
- Rp, Rwp, Rexp, goodness-of-fit/chi-square, number of points and refined parameters.
- Parameter estimates with standard uncertainties and correlation/identifiability notes.
- Phase fractions and uncertainty only if quantitative phase analysis was properly validated.
