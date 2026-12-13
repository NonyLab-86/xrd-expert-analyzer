from pathlib import Path
import sys

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
pytest.importorskip("pymatgen.core")
pytest.importorskip("pymatgen.symmetry.groups")
pytest.importorskip("pymatgen.analysis.diffraction.xrd")
sys.path.insert(0, str(ROOT / "src"))
from cif_fullpattern import cif_pattern


def test_demo_cif_generates_reflections():
    cif = ROOT / "examples/cif/silicon_demo.cif"
    two_theta, intensities, hkls, meta = cif_pattern(cif, 1.5406, 20, 80)
    assert len(two_theta) > 0
    assert len(two_theta) == len(intensities) == len(hkls)
    assert meta["formula"] == "Si"
    assert isinstance(meta["space_group"], str) and meta["space_group"]
    assert isinstance(meta["crystal_system"], str) and meta["crystal_system"]


def test_silicon_diamond_reference_model_matches_bragg_positions():
    """Check CIF symmetry expansion and peak positions against independent Bragg calculations.

    The fixture uses the NIST SRM 640g certified Si lattice parameter, but is a
    calculated structural model—not a measured SRM diffractogram.
    """
    cif = ROOT / "examples/cif/silicon_srm640g_model.cif"
    two_theta, intensities, hkls, meta = cif_pattern(cif, 1.5406, 20, 80)

    assert meta["formula"] == "Si"
    assert "Fd" in meta["space_group"].replace(" ", "")
    assert meta["crystal_system"].lower() == "cubic"
    assert meta["a"] == pytest.approx(5.431109, abs=1e-6)

    # Allowed diamond-cubic Si reflections, Cu K-alpha wavelength 1.5406 Å.
    expected = np.array([28.44152, 47.30129, 56.12059, 69.12770, 76.37360])
    np.testing.assert_allclose(two_theta[:5], expected, atol=0.03)
    assert np.all(np.asarray(intensities[:5]) > 0)
    assert len(hkls) == len(two_theta)
