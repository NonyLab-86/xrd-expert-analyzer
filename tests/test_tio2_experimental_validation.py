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

DATA = ROOT / "examples/data/tio2_fto_experimental_full.xy"
REF = ROOT / "examples/reference/tio2_fto_reference_peaks.csv"


def make_raw4_fixture(path, x, y):
    import struct
    scan_pos = 240
    payload_offset = 420
    raw = bytearray(payload_offset + 4*len(y))
    raw[:7] = b"RAW4.00"
    raw[scan_pos:scan_pos+24] = b"Locked Coupled".ljust(24, b"\0")
    struct.pack_into("<d", raw, scan_pos+40, float(x[0]))
    struct.pack_into("<d", raw, scan_pos+48, float((x[-1]-x[0])/(len(x)-1)))
    struct.pack_into("<I", raw, scan_pos+56, len(y))
    struct.pack_into("<f", raw, scan_pos+60, 187.002)
    struct.pack_into("<f", raw, scan_pos+68, 40.0)
    struct.pack_into("<f", raw, scan_pos+72, 40.0)
    struct.pack_into("<d", raw, scan_pos+80, 1.5406)
    # Source segment type 30, length 136; five radiation values begin at +72.
    struct.pack_into("<II", raw, 64, 30, 136)
    struct.pack_into("<5d", raw, 136, 1.54184, 1.5406, 1.54439, 1.39222, 0.5)
    raw[payload_offset:] = np.asarray(y, dtype="<f4").tobytes()
    path.write_bytes(raw)


def test_bruker_raw4_importer_reads_known_single_scan_layout(tmp_path):
    x, y = xa.load_xy(DATA)
    fixture = tmp_path / "fixture.raw"
    make_raw4_fixture(fixture, x, y)
    x_raw, y_raw, meta = xa.read_bruker_raw4(fixture)
    assert len(x_raw) == len(x)
    assert x_raw[0] == pytest.approx(20.0)
    assert x_raw[-1] == pytest.approx(x[-1], abs=1e-6)
    assert meta["used_wavelength_angstrom"] == pytest.approx(1.5406)
    assert meta["ka1_angstrom"] == pytest.approx(1.5406)
    assert meta["ka2_angstrom"] == pytest.approx(1.54439)
    np.testing.assert_allclose(x_raw, x, atol=1e-5)
    np.testing.assert_allclose(y_raw, y, atol=1e-3)


def test_raw4_rejects_non_raw4_file(tmp_path):
    bad = tmp_path / "bad.raw"
    bad.write_bytes(b"not a RAW4 file")
    with pytest.raises(ValueError, match="RAW4.00"):
        xa.read_bruker_raw4(bad)


def test_pseudovoigt_fit_runs_with_fixed_reference_coordinate():
    x = np.linspace(29.0, 31.0, 201)
    center, fwhm, amp, background = 30.13, 0.18, 900.0, 75.0
    z = (x-center)/(fwhm/2)
    y = background + amp*np.exp(-4*np.log(2)*z*z)
    idx = int(np.argmax(y))
    fit = xa.fit_one(x, y, idx, 40)
    assert fit is not None
    assert fit["fit_center"] == pytest.approx(center, abs=0.01)
    assert fit["fit_fwhm_deg"] == pytest.approx(fwhm, abs=0.03)
    assert fit["fit_r2"] > 0.99


def test_full_resolution_benchmark_has_expected_sampling():
    x, y = xa.load_xy(DATA)
    assert len(x) == 3513
    assert np.median(np.diff(x)) == pytest.approx(0.019931, abs=2e-6)
    assert x[0] == pytest.approx(20.0)
    assert x[-1] == pytest.approx(89.995916, abs=2e-6)


def test_adaptive_detection_recovers_weaker_tio2_fto_features():
    x, y = xa.load_xy(DATA)
    ids, props, widths, baseline = xa.detect(x, y)
    detected = x[ids]
    for expected in [25.35, 26.50, 33.67, 37.80, 48.05, 51.49, 54.58, 61.62, 65.50]:
        assert np.min(np.abs(detected - expected)) < 0.15
    assert len(ids) < 60  # avoids the excessive noise-triggered detections of an overly permissive threshold
    assert len(widths) == len(ids)
    assert baseline.shape == y.shape


def test_fit_reports_boundary_diagnostics():
    x = np.linspace(20, 30, 501)
    y = 100 + 500*np.exp(-4*np.log(2)*((x-25.35)/0.22)**2)
    idx = int(np.argmax(y))
    fit = xa.fit_one(x, y, idx, 25)
    assert fit is not None
    assert "fit_at_upper_width_bound" in fit
    assert "fit_at_center_bound" in fit


def test_substrate_aware_matching_flags_overlapping_substrate_and_coating():
    peaks = pd.DataFrame({"peak_id": [1, 2], "two_theta": [37.798, 26.497]})
    matches = xa.ref_match(peaks, REF, 0.25)
    overlap = matches[matches.observed_peak_id == 1]
    assert set(overlap.phase_role) == {"substrate", "coating"}
    assert set(overlap.phase_interpretation) == {"overlap: substrate and coating candidates"}
    substrate = matches[matches.observed_peak_id == 2]
    assert set(substrate.phase_role) == {"substrate"}
    assert set(substrate.phase_interpretation) == {"substrate candidate; verify with blank substrate"}


def test_raw4_cli_produces_analysis_and_role_aware_matches(tmp_path):
    out = tmp_path / "results"
    x, y = xa.load_xy(DATA)
    raw = tmp_path / "tio2.raw"
    make_raw4_fixture(raw, x, y)
    cmd = [sys.executable, str(ROOT / "src/xrd_analysis.py"), str(raw),
           "--reference-csv", str(REF), "--substrate-phase", "SnO2_FTO",
           "--coating-phase", "Anatase", "--coating-phase", "Rutile",
           "--outdir", str(out), "--no-plot"]
    subprocess.run(cmd, check=True, capture_output=True, text=True)
    summary = json.loads((out / "analysis_summary.json").read_text())
    peaks = pd.read_csv(out / "peak_table.csv")
    matches = pd.read_csv(out / "reference_matches.csv")
    assert summary["metadata"]["format"] == "Bruker RAW4.00"
    assert summary["wavelength_angstrom"] == pytest.approx(1.5406)
    assert summary["detected_peak_count"] >= 9
    assert "phase_role" in matches.columns
    assert "overlap: substrate and coating candidates" in set(matches.phase_interpretation)
    assert len(peaks) == summary["detected_peak_count"]
