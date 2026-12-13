# Validation status — XRD Expert Analyzer 3.1.0 development

This record separates automated software checks, calculated crystallographic benchmarks and experimental/instrument validation. Passing software tests does not prove that phase assignments are correct for all experimental samples or instruments.

## Automated software validation

GitHub Actions is configured for Python 3.10, 3.11 and 3.12.

- Workflow run #19: all three Python versions passed dependency installation, source compilation and pytest.
- Workflow run #20: all three Python versions passed dependency installation, source compilation and pytest.
- The #20 job logs report **8 passed** on each Python version.
- The CIF integration test executed with pymatgen installed; it was not skipped.
- The CIF integration test generated reflections from the existing silicon teaching CIF.

The silicon SRM 640g structural benchmark and its additional Bragg-position assertions were committed after run #20. A new workflow run must pass on all three Python versions before those newly added tests are marked as CI-verified.

## Calculated crystallographic benchmark: silicon

A separate fixture, `examples/cif/silicon_srm640g_model.cif`, was added to check a diamond-cubic silicon structural model and calculated Cu Kα Bragg positions.

The model uses the NIST SRM 640g certified lattice parameter at 22.5 °C:

- a = 0.5431109 nm = 5.431109 Å.
- Expanded uncertainty: ±0.0000080 nm (k = 2).
- Space group: Fd-3m (No. 227).
- Benchmark wavelength used in the regression test: 1.5406 Å (explicitly a nominal Cu Kα demonstration wavelength).

For the stated model and wavelength, the first five expected allowed reflections in the test range are approximately:

| hkl | Calculated 2θ (degrees) |
|---|---:|
| 111 | 28.44152 |
| 220 | 47.30129 |
| 311 | 56.12059 |
| 400 | 69.12770 |
| 331 | 76.37360 |

These are Bragg-law calculations from the certified lattice parameter and nominal wavelength, not observed positions measured by NIST. The CIF is a project benchmark model, not a NIST-issued CIF. The test validates symmetry expansion and calculated peak positions; it does not validate diffractometer zero shift, instrument profile, line shape or quantitative phase analysis.

NIST certificate: [SRM 640g certificate (2024)](https://tsapps.nist.gov/srmext/certificates/640g.pdf). NIST states that SRM 640g is intended for calibration of powder diffraction line position and line shape. Its certified lattice parameter and uncertainty are stated on page 1.

## Existing synthetic software fixtures

- `examples/data/synthetic_demo.xy`: generated demonstration scan; not experimental data.
- `examples/reference/synthetic_demo_reference.csv`: illustrative peak positions; not an ICDD/PDF, ICSD or certified reference database record.
- `examples/cif/silicon_demo.cif`: simplified teaching CIF in P1 symmetry; not a certified or authoritative silicon reference structure.
- `examples/cif/silicon_srm640g_model.cif`: internally prepared diamond-cubic model using the SRM 640g lattice parameter; calculated reference only, not a measured SRM scan.

## Experimental and instrument validation: outstanding

The following cannot be truthfully completed from the repository's synthetic files alone:

1. Acquire or obtain a measured scan from an actual certified reference material (preferably NIST SRM 640g for line position and line shape).
2. Retain the exact certificate matching the SRM lot/version and document sample handling, measurement temperature and measurement geometry.
3. Collect the original un-smoothed, un-background-subtracted scan and instrument metadata: instrument make/model, radiation/anode, Kα1/Kα2 treatment or monochromator, wavelength(s), geometry, optics/slits, detector, scan range, step size, counting time, sample holder and specimen preparation.
4. Obtain the instrument parameter file or sufficient calibration data to derive one. Calibration must match the instrument configuration and measurement geometry.
5. Calibrate the instrument profile in GSAS-II using the standard, following its powder-diffractometer calibration workflow.
6. Perform a genuine full Rietveld refinement with the certified silicon structural model and the calibrated instrument profile.
7. Inspect observed/calculated/difference curves, Bragg markers, Rp, Rwp, Rexp, goodness-of-fit/chi-square, parameter uncertainties/correlations, constraints and physical plausibility.
8. Compare refined lattice parameter with the certificate at the correct temperature, with a justified uncertainty budget and wavelength convention.
9. Repeat on an independent standard scan or another independently measured sample and archive the complete GSAS-II project, logs, instrument files and processing history.

## Acceptance criteria

- Calculated reflection positions agree with independent Bragg-law calculations within numerical tolerance.
- Experimental peak positions and refined lattice parameter are consistent with the certified value within a justified uncertainty budget after accounting for temperature and wavelength conventions.
- The calibrated instrument profile is physically plausible and appropriate to the instrument configuration.
- Full GSAS-II refinement converges without unphysical parameter values or unexplained systematic residuals.
- Reported Rietveld metrics are taken from a genuine refinement and are not confused with the CIF screening residual score.
- Any quantitative phase fractions use a validated quantitative phase-analysis method; raw screening scale factors are not reported as weight or volume fractions.

## Important software boundaries

- Positional peak matching is screening evidence, not definitive phase identification.
- The CIF-derived profile fit is a simplified screening utility, not full Rietveld refinement. Its residual score is not Rwp, and its scale factors are not weight or volume fractions.
- The optional Gaussian instrumental-width subtraction in the core script is an approximation; defensible size analysis requires an appropriate standard and compatible profile model.
- GSAS-II refinement has not yet been executed for this repository using a measured certified-standard scan.
- No measured certified-standard validation has yet been completed for this repository.
