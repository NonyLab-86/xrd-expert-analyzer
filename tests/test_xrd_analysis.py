import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
import xrd_analysis as xa


def test_bragg_d_spacing_cu_kalpha():
    d = float(xa.bragg_d(28.44, 1.5406))
    assert d == pytest.approx(3.135, abs=0.01)


def test_load_xy_sorts_and_aggregates_duplicate_x(tmp_path):
    f = tmp_path / "input.xy"
    f.write_text("# comment\n30 10\n20 5\n30 14\n40 8\n50 7\n60 6\n")
    x, y = xa.load_xy(f)
    assert np.all(np.diff(x) > 0)
    assert x.tolist() == [20, 30, 40, 50, 60]
    assert y[1] == pytest.approx(12.0)


def test_load_xy_rejects_insufficient_numeric_rows(tmp_path):
    f = tmp_path / "bad.xy"
    f.write_text("20 1\n21 2\n")
    with pytest.raises(ValueError):
        xa.load_xy(f)


def test_detect_finds_synthetic_reflections():
    x, y = xa.load_xy(ROOT / "examples/data/synthetic_demo.xy")
    ids, props, widths, baseline = xa.detect(x, y)
    found = x[ids]
    expected = np.array([28.44, 47.30, 56.12, 69.13, 76.37])
    assert len(found) == 5
    for peak in expected:
        assert np.min(np.abs(found - peak)) < 0.15
    assert len(widths) == len(ids)
    assert baseline.shape == y.shape


def test_reference_matching_is_labelled_as_screening():
    x, y = xa.load_xy(ROOT / "examples/data/synthetic_demo.xy")
    ids, _, _, _ = xa.detect(x, y)
    peaks = pd.DataFrame({"peak_id": np.arange(1, len(ids)+1), "two_theta": x[ids]})
    matches = xa.ref_match(peaks, ROOT / "examples/reference/synthetic_demo_reference.csv", 0.15)
    assert len(matches) == 5
    assert set(matches.screening_status) == {"position match only; corroboration required"}


def test_cubic_lattice_fit_recovers_parameter():
    a = 5.431
    rows = []
    for h, k, l in [(1,1,1), (2,0,0), (2,2,0), (3,1,1), (2,2,2)]:
        d = a / np.sqrt(h*h+k*k+l*l)
        rows.append({"h": h, "k": k, "l": l, "d_angstrom": d})
    result = xa.lattice_fit(pd.DataFrame(rows), "cubic")
    assert result["parameters_angstrom"]["a"] == pytest.approx(a, rel=1e-10)


def test_cli_creates_peak_table_and_summary(tmp_path):
    out = tmp_path / "results"
    cmd = [sys.executable, str(ROOT / "src/xrd_analysis.py"),
           str(ROOT / "examples/data/synthetic_demo.xy"), "--wavelength", "1.5406",
           "--reference-csv", str(ROOT / "examples/reference/synthetic_demo_reference.csv"),
           "--outdir", str(out), "--no-html"]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    summary = json.loads((out / "analysis_summary.json").read_text())
    assert summary["detected_peak_count"] == 5
    assert summary["reference_matches"] >= 5
    assert (out / "peak_table.csv").exists()
    assert (out / "reference_matches.csv").exists()
