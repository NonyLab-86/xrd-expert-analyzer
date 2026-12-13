# Full Rietveld refinement hand-off (GSAS-II)

The plugin's CIF screening script is not a Rietveld engine. Use GSAS-II for an actual refinement and retain the `.gpx` project plus exported plots/tables. The repository's silicon SRM 640g CIF is a calculated structural benchmark only; it is not a measured standard scan.

## Data required before refinement

Provide the following files and metadata before attempting to claim instrument or experimental validation:

- Original measured standard scan (preferably un-smoothed and un-background-subtracted), in a GSAS-II-supported format such as `.xye`, `.fxye`, `.raw`, `.brml`, `.xrdml` or a suitable two-column text file.
- Certificate corresponding to the actual certified-reference-material product and lot (for NIST SRM 640g, use the current official certificate).
- Instrument make/model, radiation source/anode, wavelength or spectral treatment, geometry, detector, optics/slits, scan range, step size, counting time, sample holder and specimen preparation.
- Instrument parameter file if available (`.instprm`, `.prm`, `.inst` or equivalent), plus any prior calibration record.
- Measurement temperature and any known zero offset, specimen displacement or transparency corrections.

Do not synthesize an experimental scan from calculated peak positions. Do not use the example synthetic scan as an instrument standard.

## Recommended calibration and refinement sequence

1. Verify the standard identity, certificate, lot and storage/handling history. Confirm that the standard was measured using the instrument configuration being calibrated.
2. Import the original powder histogram into GSAS-II and load the correct instrument parameter file. Confirm radiation and wavelength conventions.
3. Import the verified standard structure/CIF. Check space group, setting, occupancies, coordinates, composition and lattice parameter against the certificate.
4. Use the GSAS-II powder-diffractometer calibration tutorial to fit the standard's peak positions/profile and establish an instrument parameter file. Keep the calibration project and resulting `.instprm` file.
5. Inspect the fitted profile terms and resolution curves. Do not accept nonphysical widths, negative resolution functions or systematic angle-dependent residuals.
6. With the calibrated instrument profile fixed or constrained appropriately, refine the standard in stages: background and scale, justified zero/sample displacement, lattice parameter, then only those profile/structural terms that are physically identifiable.
7. Inspect observed/calculated/difference curves and Bragg markers. Evaluate Rp, Rwp, Rexp, goodness-of-fit/chi-square, refined parameter count, standard uncertainties and parameter correlations.
8. Compare the refined lattice parameter to the certificate at the corresponding temperature. Account for thermal expansion and wavelength convention before judging agreement.
9. Save the complete `.gpx` project, instrument parameter file, raw input data, exported plots/tables, logs and a record of every refinement step.

GSAS-II documentation: [official GSAS-II documentation](https://gsasii.github.io/); [powder-diffractometer calibration tutorial index](https://subversion.xray.aps.anl.gov/pyGSAS/trunk/help/Tutorials.html). GSAS-II documentation recommends instrument profile parameters derived from calibration materials rather than independently refitting unconstrained instrumental terms on every unknown sample.

## Sample analysis after calibration

1. Import the sample's original scan and apply the calibrated instrument parameter file for the matching configuration.
2. Verify candidate CIF structures independently. Do not treat a low residual score from the repository's CIF screening script as proof of phase identity.
3. Refine background and scale factors first; then add justified cell, zero/displacement and profile terms in a staged sequence.
4. Add preferred orientation, size/strain, absorption, asymmetry or atomic parameters only when supported by the data and identifiable.
5. Compare alternative phase sets; do not add phases solely to obtain a marginal reduction in Rwp. Avoid over-parameterization.
6. Quantitative phase fractions require validated scale-factor treatment, suitable structural models and relevant absorption/microabsorption corrections. Do not report uncorrected screening scale factors as wt.% or vol.%.

## Minimum reporting package

- Raw data and metadata; certificate; instrument parameter file and calibration details.
- GSAS-II version, `.gpx` project, phase CIF sources and model assumptions.
- Refinement range, background, excluded regions, profile function, constraints/restraints and parameter sequence.
- Observed/calculated/difference plot with Bragg positions.
- Rp, Rwp, Rexp, goodness-of-fit/chi-square, number of points and refined parameters.
- Parameter estimates with standard uncertainties and correlation/identifiability notes.
- Phase fractions and uncertainty only if quantitative phase analysis was properly validated.
