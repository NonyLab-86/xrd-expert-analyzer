# Validation status — XRD Expert Analyzer 3.1.0 development

This record separates automated software checks from scientific validation. A passing software test does not prove that phase assignments are correct for all experimental samples or instruments.

## Local software checks performed during v3.1 development

Environment: Python runtime supplied for this development session; pymatgen was not installed.

- Source compilation: passed for src/ and tests/.
- Core pytest suite: **7 passed, 1 skipped**.
- The skipped test is the CIF integration test, because pymatgen was unavailable locally.
- The synthetic pattern regression test detected five designed reflections at 28.44°, 47.30°, 56.12°, 69.13° and 76.37° 2theta.
- The core CLI smoke test generated a peak table, analysis summary and positional reference matches.
- The lattice-metric unit test recovered a synthetic cubic lattice parameter of 5.431 Å from its constructed test inputs.

These are software regression tests using synthetic inputs. They are not measured experimental validation.

## GitHub Actions

A GitHub Actions workflow was added at .github/workflows/tests.yml, configured for Python 3.10, 3.11 and 3.12 on pushes and pull requests to main.

The GitHub Actions run triggered by commit d90cf1ad74067fb68ae5cc7661d8438629743d12 was **in progress when this document was last checked**. Its final status must be checked in the repository's Actions tab before describing CI as passing. The workflow installs runtime dependencies, compiles source/tests, and runs pytest. The CIF integration test should run in CI if pymatgen installs successfully.

## Synthetic demonstration assets

- examples/data/synthetic_demo.xy: generated demonstration scan; not experimental data.
- examples/reference/synthetic_demo_reference.csv: illustrative peak positions; not an ICDD/PDF, ICSD or certified reference database record.
- examples/cif/silicon_demo.cif: a simplified synthetic teaching CIF in P1 symmetry; not a certified or authoritative silicon reference structure.

These fixtures are intended for software tests and tutorials only. They must not be used as evidence of instrument calibration, phase purity, or material performance.

## Scientific validation still required

1. Run CIF integration tests with pymatgen and inspect calculated reflections against an independently verified structure and radiation setting.
2. Build a benchmark set of independently sourced, compositionally and crystallographically verified CIFs covering competing polymorphs and multiphase samples.
3. Compare simulated and observed patterns from real samples with documented wavelength, optics, geometry, sample preparation and scan settings.
4. Test candidate ranking under peak overlap, preferred orientation, broadening, background variation, low signal-to-noise and substrate/sample-holder contributions.
5. Obtain a measured certified reference-material dataset and its certificate and instrument metadata.
6. Calibrate the instrument profile in GSAS-II using the certified standard.
7. Perform a genuine full Rietveld refinement using the certified structure and appropriate instrument/profile model.
8. Inspect observed/calculated/difference curves, Bragg markers, Rp, Rwp, Rexp, goodness-of-fit, parameter uncertainties/correlations, constraints and physical plausibility.
9. Repeat on an independent dataset and archive the complete refinement project, logs, instrument files and processing history.

## Acceptance criteria

- CIF-generated reflection positions agree with independent reference calculations within a tolerance justified by the wavelength, instrument resolution and metadata.
- Candidate ranking is stable under reasonable background/profile variations and is supported by multiple reflections, not one coincident peak.
- Full GSAS-II refinement converges without unphysical parameter values or unexplained systematic residuals.
- The refined certified-standard lattice parameter is consistent with the certificate within a justified uncertainty budget.
- Every reported score is correctly identified as a screening score or genuine Rietveld metric.
- Any quantitative phase fractions are based on a validated quantitative phase-analysis method, not raw screening scale factors.

## Important software boundaries

- Positional peak matching is screening evidence, not definitive phase identification.
- The CIF-derived profile fit is a simplified screening utility, not full Rietveld refinement. Its residual score is not Rwp, and its scale factors are not weight or volume fractions.
- The optional Gaussian instrumental-width subtraction in the core script is an approximation; defensible size analysis requires a suitable standard and a compatible profile model.
- GSAS-II/FullProf refinement has not been executed or validated as part of this v3.1 repository update.
- No measured certified-standard validation has been completed as part of this update.
