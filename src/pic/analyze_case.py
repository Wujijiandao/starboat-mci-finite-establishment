#!/usr/bin/env python3
import argparse, glob, os, sys, json, math
from pathlib import Path
import numpy as np, pandas as pd
sdf_util=os.environ.get('EPOCH_SDF_UTIL')
if sdf_util:
    sys.path.insert(0,sdf_util)
try:
    import sdf
except ImportError as exc:
    raise ImportError('Python SDF reader not found. Set EPOCH_SDF_UTIL to the EPOCH SDF/utilities directory or install a compatible sdf module.') from exc
TAUP=1.7728236474924085e-08
VA=8634022.7904
MPME=1836.1526734215265
MDME=3670.4829676875165
OMEGAP=2*np.pi/TAUP
OMEGAD=OMEGAP*MPME/MDME

def arr(d,name): return np.asarray(getattr(d,name).data)
def scalar(d,name): return float(getattr(d,name).data)

def analyze(case_dir):
    case_dir=Path(case_dir); files=sorted(case_dir.joinpath('out').glob('*.sdf'))
    rows=[]; specrows=[]
    for f in files:
        d=sdf.read(str(f))
        t=float(d.Header['time'])
        x=arr(d,'Grid_Grid_mid')[0]
        dx=float(x[1]-x[0]); L=dx*len(x)
        row={'file':f.name,'time_s':t,'time_over_taup':t/TAUP,'particle_J':scalar(d,'Total_Particle_Energy_in_Simulation__J_'),'field_J':scalar(d,'Total_Field_Energy_in_Simulation__J_')}
        species=[]
        for k in d.__dict__:
            if k.startswith('Derived_Average_Particle_Energy_'):
                species.append(k.removeprefix('Derived_Average_Particle_Energy_'))
        for s in sorted(species):
            ek=arr(d,'Derived_Average_Particle_Energy_'+s); nd=arr(d,'Derived_Number_Density_'+s)
            row['E_'+s+'_J']=float(np.sum(ek*nd)*dx)
        bx=arr(d,'Magnetic_Field_Bx'); by=arr(d,'Magnetic_Field_By'); bz=arr(d,'Magnetic_Field_Bz')
        # spatial-mean-subtracted magnetic perturbation spectra
        F=[]
        for b in [bx,by,bz]:
            bb=b-np.mean(b); F.append(np.fft.rfft(bb))
        power=(np.abs(F[0])**2+np.abs(F[1])**2+np.abs(F[2])**2)/(len(x)**2)
        n=np.arange(len(power)); k=2*np.pi*n/L; q=k*VA/OMEGAD
        # exclude DC
        if len(power)>1:
            imax=1+int(np.argmax(power[1:]))
            row['Bspec_peak_q']=float(q[imax]); row['Bspec_peak_power_T2']=float(power[imax])
        i32=int(np.argmin(np.abs(q-32.0)))
        row['Bspec_q32_actual']=float(q[i32]); row['Bspec_q32_power_T2']=float(power[i32])
        # rms perturbation
        row['dB_rms_T']=float(np.sqrt(np.mean((bx-np.mean(bx))**2+(by-np.mean(by))**2+(bz-np.mean(bz))**2)))
        rows.append(row)
    df=pd.DataFrame(rows).sort_values('time_s').reset_index(drop=True)
    if len(df):
        for c in [c for c in df.columns if c.startswith('E_') and c.endswith('_J')] + ['particle_J','field_J']:
            df['d'+c]=df[c]-df[c].iloc[0]
        df['total_J']=df.particle_J+df.field_J
        df['dtotal_J']=df.total_J-df.total_J.iloc[0]
        df['dtotal_over_initial_particle']=df.dtotal_J/df.particle_J.iloc[0]
        # q32 log-amplitude growth estimate from positive powers, using second half but excluding zero/noise zeros
        p=df.Bspec_q32_power_T2.to_numpy(); tt=df.time_s.to_numpy()
        mask=(p>0)&np.isfinite(p)
        if mask.sum()>=5:
            inds=np.where(mask)[0]; inds=inds[len(inds)//3:]
            if len(inds)>=3:
                slope=np.polyfit(tt[inds],0.5*np.log(p[inds]),1)[0]
                df.attrs['gamma_q32_s-1']=float(slope); df.attrs['gamma_q32_over_Omegap']=float(slope/OMEGAP)
    return df

if __name__=='__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('case_dir'); ap.add_argument('--out'); a=ap.parse_args()
    df=analyze(a.case_dir)
    out=Path(a.out) if a.out else Path(a.case_dir)/'energy_spectrum.csv'; df.to_csv(out,index=False)
    print('rows',len(df),'out',out)
    if len(df):
        cols=[c for c in ['time_over_taup','dE_electron_J','dE_D_J','dE_He3_J','dE_proton_fast_J','dparticle_J','dfield_J','dtotal_J','dtotal_over_initial_particle','Bspec_peak_q','Bspec_q32_power_T2','dB_rms_T'] if c in df.columns]
        print(df[cols].tail(1).to_string(index=False))
        print('attrs',dict(df.attrs))
