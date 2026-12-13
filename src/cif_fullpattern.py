#!/usr/bin/env python3
"""CIF-based XRD reference screening and constrained full-pattern fitting.

This is a transparent screening/refinement-preparation utility. It is NOT a
substitute for a complete crystallographic Rietveld implementation (e.g.
GSAS-II/FullProf); refined variables are deliberately limited and reported.
"""
import argparse, json, pathlib
import numpy as np
import pandas as pd
from scipy.optimize import least_squares, nnls

try:
    from pymatgen.core import Structure
    from pymatgen.symmetry.groups import SpaceGroup
    from pymatgen.analysis.diffraction.xrd import XRDCalculator
    _PYMATGEN_IMPORT_ERROR = None
except ImportError as exc:
    # Keep this module importable so the core XRD tools and test collection
    # remain usable when the optional CIF dependency is unavailable.
    Structure = SpaceGroup = XRDCalculator = None
    _PYMATGEN_IMPORT_ERROR = exc


def read_xy(path):
    p=pathlib.Path(path)
    for sep in [None, ',', r'\s+', ';', '\t']:
        try:
            d=pd.read_csv(p, sep=sep, comment='#', header=None, engine='python')
            a=d.iloc[:,:2].apply(pd.to_numeric, errors='coerce').dropna()
            if len(a)>=10: break
        except Exception: continue
    else: raise ValueError('Could not read at least 10 numeric 2theta,intensity rows.')
    a=a.groupby(a.columns[0],as_index=False).mean().sort_values(a.columns[0])
    x=a.iloc[:,0].to_numpy(float); y=a.iloc[:,1].to_numpy(float)
    if np.any(np.diff(x)<=0) or not np.all(np.isfinite(y)): raise ValueError('2theta must be strictly increasing; intensities finite.')
    return x,y


def cif_pattern(cif, wavelength, tmin, tmax):
    if _PYMATGEN_IMPORT_ERROR is not None:
        raise ImportError(
            "CIF pattern generation requires a compatible pymatgen installation. "
            "Install the project dependencies with: pip install -r requirements.txt"
        ) from _PYMATGEN_IMPORT_ERROR
    structure=Structure.from_file(str(cif))
    pat=XRDCalculator(wavelength=wavelength).get_pattern(structure, two_theta_range=(tmin,tmax))
    meta={'cif':str(cif),'formula':structure.composition.reduced_formula,
          'space_group':structure.get_space_group_info()[0], 'crystal_system':SpaceGroup(structure.get_space_group_info()[0]).crystal_system,
          'a':float(structure.lattice.a),'b':float(structure.lattice.b),'c':float(structure.lattice.c),
          'alpha':float(structure.lattice.alpha),'beta':float(structure.lattice.beta),'gamma':float(structure.lattice.gamma)}
    return np.asarray(pat.x,float), np.asarray(pat.y,float), list(pat.hkls), meta


def profile(x, sticks_x, sticks_i, fwhm, shift, eta):
    out=np.zeros_like(x,dtype=float)
    sig=max(fwhm/(2*np.sqrt(2*np.log(2))),1e-5)
    gamma=max(fwhm/2,1e-5)
    for pos,inten in zip(sticks_x,sticks_i):
        z=x-(pos+shift)
        g=np.exp(-0.5*(z/sig)**2)/(sig*np.sqrt(2*np.pi))
        l=(gamma/np.pi)/(z*z+gamma*gamma)
        out += inten*((1-eta)*g+eta*l)
    return out


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('pattern'); ap.add_argument('--cif-dir',required=True)
    ap.add_argument('--wavelength',type=float,required=True)
    ap.add_argument('--range',nargs=2,type=float,default=None,metavar=('MIN','MAX'))
    ap.add_argument('--max-candidates',type=int,default=50)
    ap.add_argument('--outdir',default='cif_xrd_results')
    ap.add_argument('--fwhm',type=float,default=0.12)
    ap.add_argument('--zero-shift',type=float,default=0.0)
    ap.add_argument('--max-shift',type=float,default=0.5)
    ap.add_argument('--background-degree',type=int,default=2,choices=[0,1,2,3])
    ap.add_argument('--top',type=int,default=10)
    args=ap.parse_args()
    out=pathlib.Path(args.outdir); out.mkdir(parents=True,exist_ok=True)
    x,y=read_xy(args.pattern)
    if args.range:
        mask=(x>=args.range[0])&(x<=args.range[1]); x,y=x[mask],y[mask]
    files=sorted(pathlib.Path(args.cif_dir).glob('*.cif'))[:args.max_candidates]
    if not files: raise SystemExit('No .cif files found in --cif-dir')
    lo,hi=float(x.min()),float(x.max())
    candidates=[]; rejected=[]
    for f in files:
        try:
            px,pi,hkls,meta=cif_pattern(f,args.wavelength,lo-1,hi+1)
            if len(px): candidates.append((px,pi,meta))
        except Exception as e: rejected.append({'cif':str(f),'reason':str(e)})
    if not candidates: raise SystemExit('No CIF files could generate a pattern. Check CIF integrity and pymatgen support.')
    rows=[]; fitted=[]
    xn=(x-x.mean())/max(np.ptp(x),1.0)
    for px,pi,meta in candidates:
        def residual(p):
            scale,shift,width,eta=p[:4]; coeff=p[4:]
            calc=scale*profile(x,px,pi,width,shift,eta)
            bg=sum(coeff[k]*xn**k for k in range(len(coeff)))
            return calc+bg-y
        p0=[max(np.ptp(y),1),args.zero_shift,args.fwhm,0.25]+[float(np.percentile(y,10))]+[0.0]*args.background_degree
        lower=[0,-args.max_shift,0.01,0.0]+[-np.inf]*(args.background_degree+1)
        upper=[np.inf,args.max_shift,1.0,1.0]+[np.inf]*(args.background_degree+1)
        try:
            fit=least_squares(residual,p0,bounds=(lower,upper),max_nfev=300)
            r=residual(fit.x); score=float(np.sqrt(np.sum(r*r)/max(np.sum(y*y),1e-30))*100)
            rows.append({**meta,'normalized_residual_score_percent':score,'zero_shift_deg':float(fit.x[1]),
                         'profile_fwhm_deg':float(fit.x[2]),'lorentz_fraction':float(fit.x[3]),
                         'scale':float(fit.x[0]),'optimizer_success':bool(fit.success),
                         'interpretation':'unweighted normalized residual score for screening; not a Rietveld Rwp or phase fraction'})
            fitted.append((meta['formula'],px,pi,fit.x,score))
        except Exception as e: rejected.append({'cif':meta['cif'],'reason':str(e)})
    ranking=pd.DataFrame(rows).sort_values('normalized_residual_score_percent')
    ranking.to_csv(out/'cif_candidate_ranking.csv',index=False)
    fitted.sort(key=lambda item:item[4]); top=fitted[:min(args.top,len(fitted))]
    multi=[]
    if top:
        width=top[0][3][2]; shift=top[0][3][1]; eta=top[0][3][3]
        mats=[profile(x,px,pi,width,shift,eta) for _,px,pi,_,_ in top]
        phaseA=np.column_stack(mats)
        baseline=np.percentile(y,5); target=y-baseline
        scales,_=nnls(phaseA,np.maximum(target,0))
        pred=phaseA@scales+baseline
        score=float(np.sqrt(np.sum((y-pred)**2)/max(np.sum(y*y),1e-30))*100)
        for (formula,_,_,_,_),scale in zip(top,scales):
            multi.append({'formula':formula,'relative_scale_nonquantitative':float(scale)})
        pd.DataFrame(multi).to_csv(out/'multi_candidate_scales.csv',index=False)
        (out/'multi_candidate_summary.json').write_text(json.dumps({'candidate_formulas':[m['formula'] for m in multi],
            'normalized_residual_score_percent':score,'zero_shift_deg':shift,'common_profile_fwhm_deg':width,
            'warning':'Exploratory nonnegative profile mixture with simplified baseline; NOT quantitative phase analysis or full Rietveld refinement.'},indent=2))
    summary={'pattern':str(args.pattern),'wavelength_angstrom':args.wavelength,'two_theta_range':[lo,hi],
             'cif_files_found':len(files),'cif_patterns_generated':len(candidates),'cif_files_rejected':rejected,
             'top_single_phase_candidates':ranking.head(args.top).to_dict(orient='records'),
             'limitations':['CIF-derived whole-pattern screening with a simplified common profile and background model.',
               'Not full Rietveld refinement: atomic coordinates, occupancies, anisotropic displacement, preferred orientation, absorption, asymmetry and phase-specific profile terms are not jointly refined.',
               'Scale factors are not weight fractions; no quantitative phase fractions are reported.',
               'A low screening score does not prove phase identity. Validate candidates and refine with GSAS-II or FullProf.']}
    (out/'cif_screening_summary.json').write_text(json.dumps(summary,indent=2,default=str))
    try:
        import plotly.graph_objects as go
        fig=go.Figure(); fig.add_scatter(x=x,y=y,mode='lines',name='Observed')
        if top:
            formula,px,pi,p,score=top[0]
            calc=p[0]*profile(x,px,pi,p[2],p[1],p[3])
            bg=sum(p[4+k]*xn**k for k in range(args.background_degree+1))
            fig.add_scatter(x=x,y=calc+bg,mode='lines',name=f'Best CIF screening fit: {formula}')
            fig.add_scatter(x=x,y=y-calc-bg,mode='lines',name='Residual',yaxis='y2')
        fig.update_layout(title='CIF-derived whole-pattern screening (not full Rietveld)',xaxis_title='2θ (degrees)',yaxis_title='Intensity',yaxis2={'overlaying':'y','side':'right','title':'Residual'})
        fig.write_html(str(out/'cif_screening_plot.html'),include_plotlyjs='cdn')
    except ImportError: pass
    print(json.dumps({'cif_patterns_generated':len(candidates),'top_candidates':ranking.head(args.top)[['formula','normalized_residual_score_percent']].to_dict('records'),'output':str(out.resolve())},indent=2))

if __name__=='__main__': main()
