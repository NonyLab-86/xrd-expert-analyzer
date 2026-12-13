from pathlib import Path
import sys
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
