#!/usr/bin/env python3
"""XRD Expert Analyzer core analysis.
Supports XY/CSV/TXT and single-scan Bruker RAW4.00 data. Reference CSV columns:
phase,two_theta[,hkl,reference_intensity,card,role,source].
"""
import argparse
import json
import pathlib
import struct

import numpy as np
import pandas as pd
from scipy.ndimage import median_filter
from scipy.optimize import curve_fit
from scipy.signal import find_peaks, peak_widths


def load_xy(path):
    p = pathlib.Path(path)
    for sep in [None, ',', r'\s+', ';', '\t']:
        try:
            df = pd.read_csv(p, sep=sep, comment='#', header=None, engine='python')
            if df.shape[1] >= 2:
                a = df.iloc[:, :2].apply(pd.to_numeric, errors='coerce').dropna()
                if len(a) >= 5:
                    break
        except Exception:
            pass
    else:
        raise ValueError('Could not parse at least five numeric x,y rows.')
    a = a.groupby(a.columns[0], as_index=False).mean().sort_values(a.columns[0])
    x = a.iloc[:, 0].to_numpy(float)
    y = a.iloc[:, 1].to_numpy(float)
    if len(x) < 5 or np.any(~np.isfinite(x)) or np.any(~np.isfinite(y)):
        raise ValueError('Invalid numeric data.')
    if np.any(np.diff(x) <= 0):
        raise ValueError('2theta axis must be strictly increasing after duplicate-x aggregation.')
    return x, y


def read_bruker_raw4(path):
    """Read a single-scan Bruker RAW4.00 file with a terminal float32 count block.

    RAW4 is a proprietary container with variants. This parser intentionally accepts
    only the single-scan layout verified against the repository's anonymized fixture.
    It rejects multi-bank/unknown layouts rather than guessing offsets.
    """
    data = pathlib.Path(path).read_bytes()
    if not data.startswith(b'RAW4.00'):
        raise ValueError('Not a Bruker RAW4.00 file.')
    scan_types = [b'Locked Coupled', b'Unlocked Coupled', b'Detector Scan']
    hits = [(data.find(s), s) for s in scan_types if data.find(s) >= 0]
    if len(hits) != 1:
        raise ValueError('Only single-scan RAW4.00 files are supported; multiple/unknown scan blocks were found.')
    scan_pos, scan_bytes = hits[0]
    # Verified RAW4.00 scan-block offsets relative to the scan-type string.
    try:
        start = struct.unpack_from('<d', data, scan_pos + 40)[0]
        step = struct.unpack_from('<d', data, scan_pos + 48)[0]
        npoints = struct.unpack_from('<I', data, scan_pos + 56)[0]
        step_time_ms = struct.unpack_from('<f', data, scan_pos + 60)[0]
        voltage_kv = struct.unpack_from('<f', data, scan_pos + 68)[0]
        current_ma = struct.unpack_from('<f', data, scan_pos + 72)[0]
        used_wavelength = struct.unpack_from('<d', data, scan_pos + 80)[0]
    except struct.error as exc:
        raise ValueError('Truncated RAW4.00 scan header.') from exc
    if not (np.isfinite(start) and np.isfinite(step) and step > 0 and 5 <= npoints <= 10_000_000):
        raise ValueError('Invalid RAW4.00 range metadata.')
    payload_offset = len(data) - 4 * npoints
    if payload_offset <= scan_pos or payload_offset + 4 * npoints != len(data):
        raise ValueError('Unsupported RAW4.00 data layout: count block is not a terminal float32 array.')
    y = np.frombuffer(data, dtype='<f4', count=npoints, offset=payload_offset).astype(float)
    if not np.all(np.isfinite(y)) or np.any(y < 0):
        raise ValueError('RAW4.00 intensity block contains invalid values.')
    x = start + np.arange(npoints, dtype=float) * step

    # Radiation metadata are stored in the source-information segment (type 30).
    kmean = ka1 = ka2 = kb = ratio = None
    segment = data.find(struct.pack('<I', 30), 61)
    if segment >= 0 and segment + 120 <= len(data):
        seglen = struct.unpack_from('<I', data, segment + 4)[0]
        if seglen >= 120 and segment + seglen <= len(data):
            kmean, ka1, ka2, kb, ratio = struct.unpack_from('<5d', data, segment + 72)
    meta = {
        'format': 'Bruker RAW4.00', 'scan_type': scan_bytes.decode('ascii'),
        'start_2theta_deg': float(start), 'step_2theta_deg': float(step),
        'n_points': int(npoints), 'end_2theta_deg': float(x[-1]),
        'step_time_ms': float(step_time_ms), 'generator_voltage_kv': float(voltage_kv),
        'generator_current_ma': float(current_ma), 'used_wavelength_angstrom': float(used_wavelength),
        'ka_mean_angstrom': kmean, 'ka1_angstrom': ka1, 'ka2_angstrom': ka2,
        'kb_angstrom': kb, 'ka2_ka1_ratio': ratio,
        'metadata_note': 'Single-scan RAW4.00 layout; metadata fields are read from the file header.'
    }
    return x, y, meta


def load_pattern(path):
    p = pathlib.Path(path)
    if p.suffix.lower() == '.raw':
        return read_bruker_raw4(p)
    x, y = load_xy(p)
    return x, y, {'format': 'two-column text', 'n_points': int(len(x)),
                  'start_2theta_deg': float(x[0]), 'end_2theta_deg': float(x[-1]),
                  'step_2theta_deg': float(np.median(np.diff(x)))}


def pv(x, amp, cen, fwhm, eta, b0, b1, xref):
    """Pseudo-Voigt peak plus linear background; xref is fixed, not optimized."""
    fwhm = max(abs(fwhm), 1e-9)
    z = (x - cen) / (fwhm / 2)
    gaussian = np.exp(-4 * np.log(2) * z * z)
    lorentzian = 1 / (1 + 4 * z * z)
    return b0 + b1 * (x - xref) + amp * (eta * lorentzian + (1 - eta) * gaussian)


def fit_one(x, y, idx, halfwin):
    lo = max(0, idx - halfwin)
    hi = min(len(x), idx + halfwin + 1)
    xx, yy = x[lo:hi], y[lo:hi]
    if len(xx) < 7:
        return None
    edge = np.r_[yy[:max(2, len(yy)//5)], yy[-max(2, len(yy)//5):]]
    b0 = float(np.median(edge))
    amp = max(float(yy.max() - b0), 1e-9)
    xref = float(x[idx])
    dx = float(np.median(np.diff(x)))
    p0 = [amp, xref, max(dx * 2, 1e-4), 0.5, b0, 0.0]
    lower = [0, float(xx.min()), dx * 0.5, 0, -np.inf, -np.inf]
    upper = [np.inf, float(xx.max()), max(float(xx.max()-xx.min()), dx), 1, np.inf, np.inf]
    try:
        popt, pcov = curve_fit(lambda z, a, c, w, e, b, m: pv(z, a, c, w, e, b, m, xref),
                               xx, yy, p0=p0, bounds=(lower, upper), maxfev=20000)
        pred = pv(xx, *popt, xref)
        resid = yy - pred
        rmse = float(np.sqrt(np.mean(resid**2)))
        perr = np.sqrt(np.maximum(np.diag(pcov), 0)) if np.all(np.isfinite(pcov)) else np.full(6, np.nan)
        return {'fit_center': float(popt[1]), 'fit_fwhm_deg': float(abs(popt[2])),
                'fit_eta_lorentzian': float(popt[3]), 'fit_center_se_deg': float(perr[1]),
                'fit_fwhm_se_deg': float(perr[2]), 'fit_rmse': rmse,
                'fit_r2': float(1 - np.sum(resid**2) / max(np.sum((yy-yy.mean())**2), 1e-20)),
                'fit_x': xx, 'fit_y': pred, 'fit_at_upper_width_bound': bool(np.isclose(popt[2], upper[2], rtol=1e-3, atol=dx*1e-3)), 'fit_at_center_bound': bool(np.isclose(popt[1], lower[1], atol=dx*1e-3) or np.isclose(popt[1], upper[1], atol=dx*1e-3))}
    except (RuntimeError, ValueError, FloatingPointError):
        return None


def detect(x, y, prom_frac=0.002, min_distance_deg=0.12, noise_sigma=5.0, baseline_fraction=0.015):
    """Adaptive peak detection less dominated by the tallest substrate reflection."""
    n = max(5, int(round(len(y) * baseline_fraction)) | 1)
    n = min(n if n % 2 else n + 1, max(5, (len(y)//2)*2 - 1))
    baseline = median_filter(y, size=n, mode='nearest')
    signal = y - baseline
    noise = 1.4826 * np.median(np.abs(signal - np.median(signal)))
    prominence = max(float(np.ptp(y)) * max(prom_frac, 0.0005), noise * noise_sigma, 1e-12)
    dx = float(np.median(np.diff(x)))
    distance = max(1, int(round(min_distance_deg / dx)))
    ids, props = find_peaks(signal, prominence=prominence, distance=distance)
    widths = peak_widths(signal, ids, rel_height=0.5)[0] * dx if len(ids) else []
    return ids, props, widths, baseline


def bragg_d(two_theta, wavelength):
    theta = np.deg2rad(np.asarray(two_theta, dtype=float) / 2)
    return wavelength / (2 * np.sin(theta))


def ref_match(peaks, refpath, tol, substrate_phases=None, coating_phases=None):
    ref = pd.read_csv(refpath)
    if not {'phase', 'two_theta'}.issubset(ref.columns):
        raise ValueError('Reference CSV requires phase,two_theta columns.')
    substrate_phases = set(substrate_phases or [])
    coating_phases = set(coating_phases or [])
    if 'role' not in ref.columns:
        ref['role'] = 'unknown'
    ref['role'] = ref['role'].fillna('unknown').astype(str).str.lower()
    if substrate_phases:
        ref.loc[ref.phase.isin(substrate_phases), 'role'] = 'substrate'
    if coating_phases:
        ref.loc[ref.phase.isin(coating_phases), 'role'] = 'coating'
    rows = []
    for _, peak in peaks.iterrows():
        found = []
        for _, r in ref.iterrows():
            delta = float(peak.two_theta - r.two_theta)
            if abs(delta) <= tol:
                found.append({'observed_peak_id': int(peak.peak_id), 'observed_two_theta': float(peak.two_theta),
                              'reference_two_theta': float(r.two_theta), 'delta_two_theta': delta,
                              'phase': r.phase, 'phase_role': r.role, 'hkl': r.get('hkl', ''),
                              'reference_intensity': r.get('reference_intensity', np.nan),
                              'card': r.get('card', ''), 'source': r.get('source', '')})
        roles = {r['phase_role'] for r in found}
        if 'substrate' in roles and 'coating' in roles:
            interpretation = 'overlap: substrate and coating candidates'
        elif 'substrate' in roles:
            interpretation = 'substrate candidate; verify with blank substrate'
        elif 'coating' in roles:
            interpretation = 'coating candidate; corroboration required'
        elif found:
            interpretation = 'position match only; phase role unspecified'
        else:
            interpretation = 'no reference match within tolerance'
        for r in found:
            r['phase_interpretation'] = interpretation
            r['screening_status'] = 'positional screening only; not definitive phase identification'
            rows.append(r)
    return pd.DataFrame(rows)


def lattice_fit(df, system):
    h, k, l = [df[c].to_numpy(float) for c in ['h', 'k', 'l']]
    y = 1 / df.d_angstrom.to_numpy(float)**2
    if system == 'cubic':
        X, names = ((h*h+k*k+l*l))[:, None], ['1/a^2']
    elif system == 'tetragonal':
        X, names = np.c_[h*h+k*k, l*l], ['1/a^2', '1/c^2']
    elif system == 'hexagonal':
        X, names = np.c_[(4/3)*(h*h+h*k+k*k), l*l], ['1/a^2', '1/c^2']
    else:
        raise ValueError('Supported lattice systems: cubic, tetragonal, hexagonal.')
    coef, _, _, _ = np.linalg.lstsq(X, y, rcond=None)
    pred = X @ coef
    resid = y - pred
    if np.any(coef <= 0):
        raise ValueError('Non-positive fitted reciprocal metric; check hkl/phase/data.')
    pars = {name.replace('1/', '').replace('^2', ''): float(1/np.sqrt(v)) for name, v in zip(names, coef)}
    return {'system': system, 'parameters_angstrom': pars, 'n_reflections': len(y),
            'rmse_reciprocal_d2': float(np.sqrt(np.mean(resid**2))),
            'r_squared': float(1-np.sum(resid**2)/max(np.sum((y-y.mean())**2), 1e-30))}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('data')
    ap.add_argument('--wavelength', type=float, default=None, help='Wavelength in Å; RAW4 uses its recorded used wavelength unless overridden; text data default to 1.5406 Å.')
    ap.add_argument('--prominence-fraction', type=float, default=0.002)
    ap.add_argument('--min-distance', type=float, default=0.12)
    ap.add_argument('--fit-window', type=float, default=0.5)
    ap.add_argument('--reference-csv')
    ap.add_argument('--tolerance', type=float, default=0.25)
    ap.add_argument('--substrate-phase', action='append', default=[])
    ap.add_argument('--coating-phase', action='append', default=[])
    ap.add_argument('--instrument-fwhm', type=float, help='Standard-derived instrumental FWHM in degrees 2theta; approximate Gaussian correction only.')
    ap.add_argument('--shape-factor', type=float, default=0.9)
    ap.add_argument('--outdir', default='xrd_results')
    ap.add_argument('--no-html', action='store_true')
    ap.add_argument('--no-plot', action='store_true')
    args = ap.parse_args()
    out = pathlib.Path(args.outdir)
    out.mkdir(parents=True, exist_ok=True)
    x, y, metadata = load_pattern(args.data)
    wavelength = args.wavelength
    if wavelength is None:
        wavelength = metadata.get('used_wavelength_angstrom') or 1.5406
    if wavelength <= 0:
        raise ValueError('Wavelength must be positive.')
    ids, props, widths, baseline = detect(x, y, args.prominence_fraction, args.min_distance)
    dx = float(np.median(np.diff(x)))
    win = max(4, int(round(args.fit_window / dx / 2)))
    rows, fits = [], []
    for j, i in enumerate(ids):
        fit = fit_one(x, y, int(i), win)
        fit_accepted = bool(fit and fit['fit_r2'] >= 0.80 and fit['fit_fwhm_deg'] < args.fit_window * 0.95 and not fit.get('fit_at_upper_width_bound', False) and not fit.get('fit_at_center_bound', False))
        center = float(fit['fit_center']) if fit_accepted else float(x[i])
        fwhm = float(fit['fit_fwhm_deg']) if fit_accepted else float(widths[j])
        rows.append({'peak_id': j+1, 'two_theta': center, 'detected_max_two_theta': float(x[i]),
                     'intensity_raw': float(y[i]), 'prominence': float(props['prominences'][j]),
                     'fwhm_observed_deg': fwhm, 'd_angstrom': float(bragg_d(center, wavelength)),
                     'fit_status': ('pseudo-Voigt fit accepted' if fit_accepted else ('fit attempted; low quality; detected maximum used' if fit else 'detected; fit unavailable; detected maximum used')),
                     'fit_center_used_for_matching': bool(fit_accepted),
                     'fit_at_upper_width_bound': bool(fit.get('fit_at_upper_width_bound', False)) if fit else False,
                     'fit_at_center_bound': bool(fit.get('fit_at_center_bound', False)) if fit else False,
                     'fit_r2': fit['fit_r2'] if fit else np.nan, 'fit_rmse': fit['fit_rmse'] if fit else np.nan})
        if fit:
            fits.append((fit['fit_x'], fit['fit_y']))
    peaks = pd.DataFrame(rows)
    if args.instrument_fwhm is not None and len(peaks):
        obs = np.deg2rad(peaks.fwhm_observed_deg.to_numpy())
        inst = np.deg2rad(args.instrument_fwhm)
        corrected = np.sqrt(np.maximum(obs**2-inst**2, 0))
        peaks['beta_corrected_rad_gaussian_approx'] = corrected
        theta = np.deg2rad(peaks.two_theta.to_numpy()/2)
        valid = corrected > 0
        size = np.full(len(peaks), np.nan)
        size[valid] = args.shape_factor*wavelength/(corrected[valid]*np.cos(theta[valid]))
        peaks['scherrer_D_angstrom_gaussian_approx'] = size
    peaks.to_csv(out/'peak_table.csv', index=False)
    matches = pd.DataFrame()
    if args.reference_csv:
        matches = ref_match(peaks, args.reference_csv, args.tolerance,
                            args.substrate_phase, args.coating_phase)
        matches.to_csv(out/'reference_matches.csv', index=False)
    try:
        if args.no_plot:
            raise ImportError('plot disabled by user')
        import matplotlib.pyplot as plt
        plt.figure(figsize=(11, 5))
        plt.plot(x, y, label='Experimental pattern', linewidth=0.8)
        plt.plot(x, baseline, ':', label='Adaptive baseline', linewidth=0.8)
        if len(peaks):
            plt.scatter(peaks.two_theta, peaks.intensity_raw, s=18, label='Detected peaks', zorder=3)
        plt.xlabel('2θ (degrees)')
        plt.ylabel('Intensity (counts)')
        plt.legend()
        plt.tight_layout()
        plt.savefig(out/'xrd_pattern.png', dpi=180)
        plt.close()
    except ImportError:
        pass
    summary = {'input': pathlib.Path(args.data).name, 'metadata': metadata,
               'n_points': len(x), 'two_theta_range': [float(x.min()), float(x.max())],
               'median_step_deg': dx, 'wavelength_angstrom': wavelength,
               'detected_peak_count': len(peaks), 'fitted_peak_count': int((peaks.fit_status == 'pseudo-Voigt fit accepted').sum()) if len(peaks) else 0,
               'reference_matches': len(matches), 'limitations': [
                   'Reference matches are positional screening only.',
                   'Substrate/coating labels are supplied by the reference CSV or CLI and do not prove phase identity.',
                   'No full Rietveld refinement or quantitative phase fractions are performed.']}
    (out/'analysis_summary.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary, indent=2))
    print(f'Results written to: {out.resolve()}')


if __name__ == '__main__':
    main()
