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


def synthetic_pattern(path):
    x = np.arange(20.0, 80.01, 0.05)
    y = np.full_like(x, 100.0)
    for center, amp, width in [(28.44, 900, .18), (47.30, 500, .22), (56.12, 400, .20), (69.13, 300, .25), (76.37, 220, .24)]:
        y += amp*np.exp(-4*np.log(2)*((x-center)/width)**2)
    np.savetxt(path, np.c_[x, y])
    return x, y


def test_bragg_d_spacing_cu_kalpha():
    assert float(xa.bragg_d(28.44, 1.5406)) == pytest.approx(3.135, abs=0.01)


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


def test_detect_finds_synthetic_reflections(tmp_path):
    f = tmp_path / "synthetic.xy"
    x, y = synthetic_pattern(f)
    ids, props, widths, baseline = xa.detect(x, y)
    found = x[ids]
    expected = np.array([28.44, 47.30, 56.12, 69.13, 76.37])
    assert len(found) == 5
    for peak in expected:
        assert np.min(np.abs(found - peak)) < 0.15
    assert len(widths) == len(ids)
    assert baseline.shape == y.shape


def test_reference_matching_is_labelled_as_screening(tmp_path):
    f = tmp_path / "synthetic.xy"
    x, y = synthetic_pattern(f)
    ids, _, _, _ = xa.detect(x, y)
    ref = tmp_path / "ref.csv"
    pd.DataFrame({'phase':['test']*5,'two_theta':[28.44,47.30,56.12,69.13,76.37]}).to_csv(ref,index=False)
    peaks = pd.DataFrame({"peak_id": np.arange(1, len(ids)+1), "two_theta": x[ids]})
    matches = xa.ref_match(peaks, ref, 0.15)
    assert len(matches) == 5
    assert set(matches.screening_status) == {"positional screening only; not definitive phase identification"}


def test_cubic_lattice_fit_recovers_parameter():
    a = 5.431
    rows = []
    for h, k, l in [(1,1,1), (2,0,0), (2,2,0), (3,1,1), (2,2,2)]:
        d = a / np.sqrt(h*h+k*k+l*l)
        rows.append({"h": h, "k": k, "l": l, "d_angstrom": d})
    result = xa.lattice_fit(pd.DataFrame(rows), "cubic")
    assert result["parameters_angstrom"]["a"] == pytest.approx(a, rel=1e-10)


def test_cli_creates_peak_table_and_summary(tmp_path):
    f = tmp_path / "synthetic.xy"
    synthetic_pattern(f)
    ref = tmp_path / "ref.csv"
    pd.DataFrame({'phase':['test']*5,'two_theta':[28.44,47.30,56.12,69.13,76.37]}).to_csv(ref,index=False)
    out = tmp_path / "results"
    cmd = [sys.executable, str(ROOT / "src/xrd_analysis.py"), str(f),
           "--wavelength", "1.5406", "--reference-csv", str(ref),
           "--outdir", str(out), "--no-plot"]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    summary = json.loads((out / "analysis_summary.json").read_text())
    assert summary["detected_peak_count"] == 5
    assert summary["reference_matches"] >= 5
    assert (out / "peak_table.csv").exists()
    assert (out / "reference_matches.csv").exists()
