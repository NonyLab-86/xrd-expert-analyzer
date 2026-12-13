#!/usr/bin/env python3
"""XRD Expert Analyzer 2.0 companion toolkit.
Input: two-column 2theta(deg), intensity CSV/TXT/XY. Reference CSV: phase,two_theta[,hkl,reference_intensity,card,source].
"""
import argparse, json, math, pathlib, sys
import numpy as np
import pandas as pd
from scipy.signal import find_peaks, peak_widths
from scipy.optimize import curve_fit
from scipy.ndimage import median_filter

def load_xy(path):
    p=pathlib.Path(path)
    for sep in [None, ',', r'\s+', ';', '\t']:
        try:
            df=pd.read_csv(p,sep=sep,comment='#',header=None,engine='python')
            if df.shape[1]>=2:
                a=df.iloc[:,0:2].apply(pd.to_numeric,errors='coerce').dropna()
                if len(a)>=5: break
        except Exception: pass
    else: raise ValueError('Could not parse at least five numeric x,y rows.')
    a=a.groupby(a.columns[0],as_index=False).mean().sort_values(a.columns[0])
    x=a.iloc[:,0].to_numpy(float); y=a.iloc[:,1].to_numpy(float)
    if len(x)<5 or np.any(~np.isfinite(x)) or np.any(~np.isfinite(y)): raise ValueError('Invalid numeric data.')
    dx=np.diff(x)
    if np.any(dx<=0): raise ValueError('2theta axis must be strictly increasing after duplicate-x aggregation.')
    return x,y

def pv(x, amp, cen, fwhm, eta, b0, b1, xref):
    fwhm=max(abs(fwhm),1e-9); z=(x-cen)/(fwhm/2)
    g=np.exp(-4*np.log(2)*z*z); l=1/(1+4*z*z)
    return b0+b1*(x-xref)+amp*(eta*l+(1-eta)*g)

def fit_one(x,y,idx,halfwin):
    lo=max(0,idx-halfwin); hi=min(len(x),idx+halfwin+1)
    xx=x[lo:hi]; yy=y[lo:hi]
    if len(xx)<7: return None
    edge=np.r_[yy[:max(2,len(yy)//5)],yy[-max(2,len(yy)//5):]]
    b0=float(np.median(edge)); amp=max(float(yy.max()-b0),1e-9)
    p0=[amp,float(x[idx]),max(float(np.median(np.diff(x))*2),1e-4),0.5,b0,0.0,float(x[idx])]
    bounds=([0,xx.min(),np.median(np.diff(x))*0.5,0,-np.inf,-np.inf,float(x[idx])],
            [np.inf,xx.max(),max(xx.max()-xx.min(),np.median(np.diff(x))),1,np.inf,np.inf,float(x[idx])])
    try:
        popt,pcov=curve_fit(pv,xx,yy,p0=p0,bounds=bounds,maxfev=20000)
        pred=pv(xx,*popt); resid=yy-pred
        rmse=float(np.sqrt(np.mean(resid**2)))
        perr=np.sqrt(np.maximum(np.diag(pcov),0)) if np.all(np.isfinite(pcov)) else np.full(7,np.nan)
        return {'fit_center':popt[1],'fit_fwhm_deg':abs(popt[2]),'fit_eta_lorentzian':popt[3],
                'fit_center_se_deg':perr[1],'fit_fwhm_se_deg':perr[2],'fit_rmse':rmse,
                'fit_r2':float(1-np.sum(resid**2)/max(np.sum((yy-yy.mean())**2),1e-20)),
                'fit_x':xx,'fit_y':pred}
    except Exception: return None

def detect(x,y,prom_frac=0.015,min_distance_deg=0.12):
    n=max(5,int(round(len(y)*0.015))|1); n=min(n if n%2 else n+1, max(5,(len(y)//2)*2-1))
    base=median_filter(y,size=n,mode='nearest'); signal=y-base
    noise=1.4826*np.median(np.abs(signal-np.median(signal)))
    prominence=max(float(np.ptp(y))*max(prom_frac,0.03),noise*5,1e-12)
    dx=float(np.median(np.diff(x))); distance=max(1,int(round(min_distance_deg/dx)))
    ids,props=find_peaks(signal,prominence=prominence,distance=distance)
    widths=peak_widths(signal,ids,rel_height=0.5)[0]*dx if len(ids) else []
    return ids,props,widths,base

def bragg_d(two_theta, wavelength):
    theta=np.deg2rad(np.asarray(two_theta,dtype=float)/2)
    return wavelength/(2*np.sin(theta))

def ref_match(peaks, refpath, tol):
    ref=pd.read_csv(refpath)
    if not {'phase','two_theta'}.issubset(ref.columns): raise ValueError('Reference CSV requires phase,two_theta columns.')
    rows=[]
    for _,p in peaks.iterrows():
        for _,r in ref.iterrows():
            delta=float(p.two_theta-r.two_theta)
            if abs(delta)<=tol:
                rows.append({'observed_peak_id':p.peak_id,'observed_two_theta':p.two_theta,'reference_two_theta':r.two_theta,
                    'delta_two_theta':delta,'phase':r.phase,'hkl':r.get('hkl',''),'reference_intensity':r.get('reference_intensity',np.nan),
                    'card':r.get('card',''),'source':r.get('source',''),'screening_status':'position match only; corroboration required'})
    return pd.DataFrame(rows)

def lattice_fit(df, system):
    h,k,l=[df[c].to_numpy(float) for c in ['h','k','l']]; y=1/df.d_angstrom.to_numpy(float)**2
    if system=='cubic': X=((h*h+k*k+l*l))[:,None]; names=['1/a^2']
    elif system=='tetragonal': X=np.c_[h*h+k*k,l*l]; names=['1/a^2','1/c^2']
    elif system=='hexagonal': X=np.c_[(4/3)*(h*h+h*k+k*k),l*l]; names=['1/a^2','1/c^2']
    else: raise ValueError('Supported lattice systems: cubic, tetragonal, hexagonal.')
    coef,_,_,_=np.linalg.lstsq(X,y,rcond=None); pred=X@coef; resid=y-pred
    if np.any(coef<=0): raise ValueError('Non-positive fitted reciprocal metric; check hkl/phase/data.')
    pars={}
    for name,val in zip(names,coef): pars[name.replace('1/','').replace('^2','')]=float(1/np.sqrt(val))
    return {'system':system,'parameters_angstrom':pars,'n_reflections':len(y),'rmse_reciprocal_d2':float(np.sqrt(np.mean(resid**2))),
            'r_squared':float(1-np.sum(resid**2)/max(np.sum((y-y.mean())**2),1e-30))}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('data'); ap.add_argument('--wavelength',type=float,default=1.5406,help='Wavelength in Angstrom; default Cu Kalpha 1.5406 A, explicitly verify.')
    ap.add_argument('--prominence-fraction',type=float,default=0.015); ap.add_argument('--min-distance',type=float,default=0.12)
    ap.add_argument('--fit-window',type=float,default=0.35); ap.add_argument('--reference-csv'); ap.add_argument('--tolerance',type=float,default=0.25)
    ap.add_argument('--instrument-fwhm',type=float,help='Standard-derived instrumental FWHM in degrees 2theta; approximate Gaussian correction only.')
    ap.add_argument('--shape-factor',type=float,default=0.9); ap.add_argument('--outdir',default='xrd_results'); ap.add_argument('--no-html',action='store_true')
    args=ap.parse_args(); out=pathlib.Path(args.outdir); out.mkdir(parents=True,exist_ok=True)
    x,y=load_xy(args.data); ids,props,widths,base=detect(x,y,args.prominence_fraction,args.min_distance)
    dx=float(np.median(np.diff(x))); win=max(4,int(round(args.fit_window/dx/2)))
    rows=[]; fits=[]
    for j,i in enumerate(ids):
        fit=fit_one(x,y,int(i),win)
        cen=float(fit['fit_center']) if fit else float(x[i]); fwhm=float(fit['fit_fwhm_deg']) if fit else float(widths[j])
        rows.append({'peak_id':j+1,'two_theta':cen,'intensity_raw':float(y[i]),'prominence':float(props['prominences'][j]),
                     'fwhm_observed_deg':fwhm,'d_angstrom':float(bragg_d(cen,args.wavelength)),
                     'fit_status':'pseudo-Voigt fit' if fit else 'detected; fit unavailable',
                     'fit_r2':fit['fit_r2'] if fit else np.nan,'fit_rmse':fit['fit_rmse'] if fit else np.nan})
        if fit: fits.append((fit['fit_x'],fit['fit_y']))
    peaks=pd.DataFrame(rows)
    if args.instrument_fwhm is not None:
        obs=np.deg2rad(peaks.fwhm_observed_deg.to_numpy()); inst=np.deg2rad(args.instrument_fwhm)
        corr=np.sqrt(np.maximum(obs**2-inst**2,0)); peaks['beta_corrected_rad_gaussian_approx']=corr
        theta=np.deg2rad(peaks.two_theta.to_numpy()/2); valid=corr>0
        D=np.full(len(peaks),np.nan); D[valid]=args.shape_factor*args.wavelength/(corr[valid]*np.cos(theta[valid]))
        peaks['scherrer_D_angstrom_gaussian_approx']=D
    peaks.to_csv(out/'peak_table.csv',index=False)
    matches=pd.DataFrame()
    if args.reference_csv:
        matches=ref_match(peaks,args.reference_csv,args.tolerance); matches.to_csv(out/'reference_matches.csv',index=False)
    try:
        import plotly.graph_objects as go
        fig=go.Figure(); fig.add_trace(go.Scatter(x=x,y=y,mode='lines',name='Raw pattern'))
        fig.add_trace(go.Scatter(x=x,y=base,mode='lines',name='Detection baseline',line={'dash':'dot'}))
        if len(peaks): fig.add_trace(go.Scatter(x=peaks.two_theta,y=peaks.intensity_raw,mode='markers',name='Detected peaks'))
        for n,(fx,fy) in enumerate(fits): fig.add_trace(go.Scatter(x=fx,y=fy,mode='lines',name=f'Fit {n+1}',line={'dash':'dash'}))
        fig.update_layout(title='XRD Expert Analyzer 2.0',xaxis_title='2theta (degrees)',yaxis_title='Intensity (a.u.)',hovermode='x unified')
        if not args.no_html: fig.write_html(str(out/'interactive_xrd_plot.html'),include_plotlyjs='cdn')
        try: fig.write_image(str(out/'xrd_pattern.png'))
        except Exception: pass
    except ImportError:
        import matplotlib.pyplot as plt
        plt.figure(figsize=(10,5)); plt.plot(x,y,label='Raw'); plt.plot(x,base,':',label='Detection baseline')
        if len(peaks): plt.scatter(peaks.two_theta,peaks.intensity_raw,label='Detected peaks')
        plt.xlabel('2theta (degrees)'); plt.ylabel('Intensity (a.u.)'); plt.legend(); plt.tight_layout(); plt.savefig(out/'xrd_pattern.png',dpi=200)
    summary={'input':str(args.data),'n_points':len(x),'two_theta_range':[float(x.min()),float(x.max())],
             'median_step_deg':dx,'wavelength_angstrom':args.wavelength,'detected_peak_count':len(peaks),
             'reference_matches':len(matches),'notes':['Reference matches are positional screening only.','No full Rietveld refinement or quantitative phase fractions are performed.']}
    (out/'analysis_summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2)); print(f'Results written to: {out.resolve()}')
if __name__=='__main__': main()
