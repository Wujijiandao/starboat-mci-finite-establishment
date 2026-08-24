# Executed source capture for the Starboat P2 LMV classical Python port.
# Generated from the live Jupyter execution history. Upstream formula provenance is documented in C0e.

# ==================== EXECUTED CELL 2 ====================
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.special import wofz, jv, ive
from scipy.optimize import root, minimize
from scipy.constants import e, epsilon_0, mu_0, c, m_e, m_p, atomic_mass
from numpy.polynomial.legendre import leggauss
import hashlib, zipfile, json, math, shutil, textwrap, time

base = Path("/mnt/data")
pkg = base/"Starboat_P2.1-C0e_LMV_classical_ringbeam_python_port_v0.1"
if pkg.exists():
    shutil.rmtree(pkg)
pkg.mkdir()

# ---------------------------------------------------------------------
# Minimal Python port of the *classical separable* subset of
# jwscook/LinearMaxwellVlasov.jl.
#
# Ported source structure:
# - FBeam / FRing: FBeams.jl, FRings.jl, FParallelNumericals.jl,
#   FPerpendicularNumericals.jl
# - parallel analytical integrals: integrals/Parallel.jl
# - generic perpendicular Bessel integrals: integrals/Perpendicular.jl
# - separable susceptibility assembly: Tensors.jl
# - curlcurl: Wavenumbers.jl
#
# The relativistic LMV path is deliberately NOT ported.
# ---------------------------------------------------------------------

SQRTPI = np.sqrt(np.pi)

def plasma_Z(z):
    return 1j*SQRTPI*wofz(z)

def plasma_Z_moments(z):
    Z0 = plasma_Z(z)
    Z1 = 1 + z*Z0
    Z2 = z + z*z*Z0
    return Z0, Z1, Z2

def beam_parallel_tuple(vth, vd, omega, kz, nOmega):
    """Exact transcription of LMV MaxwellianIntegralsParallel."""
    if abs(kz) < 1e-14:
        I0 = 1/(omega-nOmega)
        I1 = vd/(omega-nOmega)
        I2 = (vth*vth/2 + vd*vd)/(omega-nOmega)
    else:
        invsig = 1/(kz*vth)
        z = (omega - kz*vd - nOmega)*invsig
        Z0,Z1,Z2 = plasma_Z_moments(z)
        I0 = -Z0*invsig
        I1 = -(Z0*vd + Z1*vth)*invsig
        I2 = -(Z0*vd*vd + 2*Z1*vth*vd + Z2*vth*vth)*invsig
    # derivative integrals, as in LMV:
    D0 = (vd*I0 - I1) * (2/vth**2)
    D1 = (vd*I1 - I2) * (2/vth**2)
    return I0,I1,I2,D0,D1

class PerpRing:
    """LMV ShiftedMaxwellianPerpendicular/FRing in dimensionless velocity."""
    def __init__(self, vth, vd, nquad=160):
        assert vth > 0 and vd >= 0
        self.vth=float(vth); self.vd=float(vd)
        self.lo=max(0.0, vd-12*vth)
        self.hi=vd+12*vth
        x,w=leggauss(nquad)
        self.v=0.5*(self.hi-self.lo)*x+0.5*(self.hi+self.lo)
        self.w=0.5*(self.hi-self.lo)*w
        # exact LMV normalization
        norm = np.pi*(np.sqrt(np.pi)*vth*vd*(1+math.erf(vd/vth))
                      + np.exp(-(vd/vth)**2)*vth**2)
        self.F=np.exp(-((self.v-vd)/vth)**2)/norm
        self.dF=self.F*(vd-self.v)*(2/vth**2)
        self.norm=np.sum(self.w*2*np.pi*self.v*self.F)

    def integral(self, kperp_over_Omega, mu, nu, power, deriv=False):
        arg=self.v*kperp_over_Omega
        ker=2*np.pi*(self.v**power)*jv(mu,arg)*jv(nu,arg)
        f=self.dF if deriv else self.F
        return np.sum(self.w*f*ker)

def perp_tuple_generic(ring, Omega, kperp, n):
    ko = kperp/Omega
    F11   = ring.integral(ko,n+1,n+1,3,False)
    Fm1m1 = ring.integral(ko,n-1,n-1,3,False)
    F1m1  = ring.integral(ko,n+1,n-1,3,False)
    T11   = ring.integral(ko,n+1,n+1,2,True)
    Tm1m1 = ring.integral(ko,n-1,n-1,2,True)
    T1m1  = ring.integral(ko,n+1,n-1,2,True)
    if n == 0:
        F00 = ring.integral(ko,0,0,1,False)
        T10 = ring.integral(ko,1,0,1,True)
        F10 = ring.integral(ko,1,0,2,False)
        F0m1 = -F10
        T0m1 = -T10
    else:
        fac=kperp/(2*n*Omega)
        F10=(F1m1+F11)*fac
        F0m1=(F1m1+Fm1m1)*fac
        F00=(F10+F0m1)*fac
        T10=(T1m1+T11)*fac
        T0m1=(T1m1+Tm1m1)*fac
    return (F11,Fm1m1,F1m1,T11,Tm1m1,T1m1,F10,F0m1,F00,T10,T0m1)

def contribution_from_tuples(zs, ps, omega, kz, kperp):
    z0F,z1F,z2F,z0T,z1T=zs
    p3F11,p3Fm1m1,p3F1m1,p2T11,p2Tm1m1,p2T1m1,p2F10,p2F0m1,p1F00,p1T10,p1T0m1=ps

    m11=((p2T11+2*p2T1m1+p2Tm1m1)*(omega*z0F-kz*z1F)
         +(p3F11+2*p3F1m1+p3Fm1m1)*kz*z0T)/4
    m21=1j*((-p2T11+p2Tm1m1)*(kz*z1F-omega*z0F)
            +(p3F11-p3Fm1m1)*kz*z0T)/4
    m31=(kz*(-(p1T0m1+p1T10)*z2F+(p2F0m1+p2F10)*z1T)
         +(p1T0m1+p1T10)*omega*z1F)/2
    m12=-m21
    m22=(kz*(-(p2T11-2*p2T1m1+p2Tm1m1)*z1F
             +(p3F11-2*p3F1m1+p3Fm1m1)*z0T)
         +(p2T11-2*p2T1m1+p2Tm1m1)*omega*z0F)/4
    m32=-1j*((p1T0m1-p1T10)*(kz*z2F-omega*z1F)
             +(p2F10-p2F0m1)*kz*z1T)/2
    m13=m31
    m23=-m32
    m33=(kperp*(p1T0m1+p1T10)*z2F
         +(-kperp*(p2F0m1+p2F10)+2*p1F00*omega)*z1T)/2
    return np.array([[m11,m12,m13],[m21,m22,m23],[m31,m32,m33]],complex)

class RingBeamSpecies:
    def __init__(self, Pi, Omega, vthpar, vthperp, vdpar, vdperp, nharm=45, nquad=160):
        self.Pi=Pi; self.Omega=Omega
        self.vthpar=vthpar; self.vdpar=vdpar
        self.ring=PerpRing(vthperp,vdperp,nquad=nquad)
        self.nharm=nharm
        self._pcache={}
    def precompute_perp(self,kperp):
        key=round(float(kperp),14)
        if key not in self._pcache:
            self._pcache[key]={n:perp_tuple_generic(self.ring,self.Omega,kperp,n)
                               for n in range(-self.nharm,self.nharm+1)}
        return self._pcache[key]
    def susceptibility_unit(self,omega,kz,kperp):
        pc=self.precompute_perp(kperp)
        out=np.zeros((3,3),complex)
        for n in range(-self.nharm,self.nharm+1):
            zs=beam_parallel_tuple(self.vthpar,self.vdpar,omega,kz,n*self.Omega)
            out += contribution_from_tuples(zs,pc[n],omega,kz,kperp)
        return out
    def dielectric_contribution(self,omega,kz,kperp):
        return self.susceptibility_unit(omega,kz,kperp)*(self.Pi/omega)**2

class WarmSpecies:
    # Direct port of LMV WarmSpecies contribution.
    def __init__(self,Pi,Omega,soundspeed):
        self.Pi=Pi; self.Omega=Omega; self.cs=soundspeed
    def unit_contribution(self,omega,kz,kperp):
        Om=self.Omega; k2=kz*kz+kperp*kperp
        if k2==0: raise ValueError("k=0")
        ct=kz/np.sqrt(k2); st=kperp/np.sqrt(k2)
        q=k2*self.cs**2/omega**2
        denom=(1-q)-(Om/omega)**2*(1-q*ct**2)
        m11=-(1-q*ct**2)/denom
        m21=1j*Om/omega*(1-q*ct**2)/denom
        m31=-q*ct*st/denom
        m12=-m21
        m22=-(1-q)/denom
        m32=1j*Om/omega*q*ct*st/denom
        m13=m31; m23=-m32
        m33=-(1-(Om/omega)**2-q*st**2)/denom
        return np.array([[m11,m12,m13],[m21,m22,m23],[m31,m32,m33]],complex)
    def dielectric_contribution(self,omega,kz,kperp):
        return self.unit_contribution(omega,kz,kperp)*(self.Pi/omega)**2

def curlcurl(kz,kp):
    return np.array([[kz*kz,0,-kp*kz],[0,kp*kp+kz*kz,0],[-kp*kz,0,kp*kp]],float)

def dispersion_tensor(species,omega,kz,kp,c_norm):
    eps=np.eye(3,dtype=complex)
    for s in species:
        eps += s.dielectric_contribution(omega,kz,kp)
    return eps - curlcurl(kz,kp)*(c_norm/omega)**2

def det_scaled(species,omega,kz,kp,c_norm):
    T=dispersion_tensor(species,omega,kz,kp,c_norm)
    scale=max(np.max(np.abs(T)),1.0)
    return np.linalg.det(T/scale)

# ---------------------------------------------------------------------
# Regression 1: FRing normalization and vd=0 Maxwellian Bessel identities.
# Compare numerical generic quadrature to analytic LMV Maxwellian formulas.
# ---------------------------------------------------------------------
def maxwell_perp_analytic(vth,kperp_over_Omega,n):
    # LMV Perpendicular.jl, returning the same 11 generic tuple.
    v2=vth*vth/2
    lam=v2*kperp_over_Omega**2
    # scipy ive(n,lam) = exp(-abs(lam))*I_n(lam), LMV besselix
    Im=ive(abs(n-1),lam)
    Ip=ive(abs(n+1),lam)
    I0=ive(abs(n),lam)
    # I_-m=I_m for integer
    if n==0: Ip=Im
    In0 = I0 if n==0 else lam/(2*n)*(Im-Ip)
    # helper expressions copied from LMV:
    Jn2F2pv = In0
    Jn2dF2p = -In0/v2
    JndJn_dF_2pv = -kperp_over_Omega*((Im+Ip)/2-In0)
    JndJn_F_2pv2 = -JndJn_dF_2pv*v2
    dJn2_dF_2pv2 = lam*(Ip-2*In0+Im)+n*(Ip-Im)/2
    dJn2_F_2pv3 = -v2*dJn2_dF_2pv2
    nO_k = n/kperp_over_Omega if kperp_over_Omega!=0 else 0
    A=4*dJn2_dF_2pv2
    B=4*dJn2_F_2pv3
    C=4*nO_k*JndJn_dF_2pv if kperp_over_Omega!=0 else (-2 if abs(n)==1 else 0)
    D=4*nO_k*JndJn_F_2pv2 if kperp_over_Omega!=0 else (2*v2*n if abs(n)==1 else 0)
    E=2*JndJn_dF_2pv
    F=2*JndJn_F_2pv2
    G=2*nO_k*Jn2dF2p if kperp_over_Omega!=0 else 0
    H=2*nO_k*Jn2F2pv if kperp_over_Omega!=0 else 0
    I=4*nO_k*nO_k*Jn2dF2p if kperp_over_Omega!=0 else (-2 if abs(n)==1 else 0)
    J=4*nO_k*nO_k*Jn2F2pv if kperp_over_Omega!=0 else (2*v2 if abs(n)==1 else 0)
    K=Jn2F2pv
    # compressed Maxwellian tuple maps to generic combinations:
    # generic desired:
    # F11,Fm1m1,F1m1,T11,Tm1m1,T1m1,F10,F0m1,F00,T10,T0m1
    # easiest compare generic direct quadrature individually, not reconstruct compressed.
    return dict(A=A,B=B,C=C,D=D,E=E,F=F,G=G,H=H,I=I,J=J,K=K)

# Direct integral identities for vd=0 against known analytic basic pieces.
vth_test=0.37; ko_test=1.15
ring0=PerpRing(vth_test,0.0,nquad=220)
reg_rows=[]
for n in [-3,-1,0,1,3]:
    # ∫ J_n² F 2πv dv = exp(-λ) I_n(λ)
    numeric=ring0.integral(ko_test,n,n,1,False)
    lam=(vth_test**2/2)*ko_test**2
    analytic=ive(abs(n),lam)
    reg_rows.append({
        "test":"Jn2_F_2pi_v","n":n,
        "numeric":numeric,"analytic":analytic,
        "relative_error":abs(numeric-analytic)/max(abs(analytic),1e-30)
    })
reg_df=pd.DataFrame(reg_rows)
reg_df.to_csv(pkg/"LMV_port_perpendicular_regression.csv",index=False)

# Parallel moment check against direct Gauss-Hermite-like numerical quadrature on real omega+i gamma.
# Use scipy quad of Gaussian over finite wide interval, no pole issue for Im omega > 0.
from scipy.integrate import quad
vth=0.42; vd=1.3; kz=0.27; Om=1.0; n=2; omega=2.55+0.19j
zs=beam_parallel_tuple(vth,vd,omega,kz,n*Om)
par_rows=[]
def fbeam(v): return np.exp(-((v-vd)/vth)**2)/(vth*np.sqrt(np.pi))
def dfbeam(v): return fbeam(v)*(vd-v)*2/vth**2
for power, deriv, val in [(0,False,zs[0]),(1,False,zs[1]),(2,False,zs[2]),
                          (0,True,zs[3]),(1,True,zs[4])]:
    fun=dfbeam if deriv else fbeam
    # LMV kernel is -v^power/(kz*v - (omega-nOm)) = v^power/(omega-kzv-nOm)
    def re(v): return np.real(fun(v)*v**power/(omega-kz*v-n*Om))
    def im(v): return np.imag(fun(v)*v**power/(omega-kz*v-n*Om))
    lo,hi=vd-10*vth,vd+10*vth
    direct=quad(re,lo,hi,epsabs=1e-12,epsrel=1e-10,limit=300)[0]+1j*quad(im,lo,hi,epsabs=1e-12,epsrel=1e-10,limit=300)[0]
    par_rows.append({
        "power":power,"derivative":deriv,
        "analytic_real":val.real,"analytic_imag":val.imag,
        "direct_real":direct.real,"direct_imag":direct.imag,
        "relative_error":abs(val-direct)/max(abs(direct),1e-30)
    })
pd.DataFrame(par_rows).to_csv(pkg/"LMV_port_parallel_regression.csv",index=False)

# ---------------------------------------------------------------------
# NF2025 25% He3 central state, reduced linear smoke:
# warm-fluid e/D/He3 + classical kinetic proton ring-beam.
# This is NOT yet an exact LMV/NF2025 reproduction.
# ---------------------------------------------------------------------
mD=2.013553212745*atomic_mass
mHe3=3.014932247175*atomic_mass
B=3.7
ne=5e19
nD=.499*ne; nHe=.25*ne; npfast=.001*ne
rho=nD*mD+nHe*mHe3+npfast*m_p
vA=B/np.sqrt(mu_0*rho)
OD=e*B/mD
Op=e*B/m_p
OHe=2*e*B/mHe3
Oe=-e*B/m_e
def pf(n,m,Z): return np.sqrt((Z*e)**2*n/(m*epsilon_0))
Pe=pf(ne,m_e,-1)/OD; PD=pf(nD,mD,1)/OD; PHe=pf(nHe,mHe3,2)/OD; Pp=pf(npfast,m_p,1)/OD
ODn=1.0; Opn=Op/OD; OHen=OHe/OD; Oen=Oe/OD
cN=c/vA
# LMV thermalspeed = sqrt(2 eV e / m), normalized vA.
def vth(EeV,m): return np.sqrt(2*EeV*e/m)/vA
cs_e=vth(2000,m_e)*np.sqrt(5/3)
cs_D=vth(2000,mD)*np.sqrt(5/3)
cs_He=vth(2000,mHe3)*np.sqrt(5/3)

u_perp=.9
u_par=6.08
ut=np.sqrt(u_perp**2+u_par**2)
width_cases=[("W001_010",0.001*ut,0.01*ut),
             ("W010_010",0.01*ut,0.01*ut),
             ("W020_020",0.02*ut,0.02*ut)]

background=[
    WarmSpecies(Pe,Oen,cs_e),
    WarmSpecies(PD,ODn,cs_D),
    WarmSpecies(PHe,OHen,cs_He),
]

# zero-beta fast magnetoacoustic seed exactly following LMV Parameters.jl
def fast_zero_beta(kz,kp,Va=1.0,Oi=1.0):
    k2=kz*kz+kp*kp
    X=k2+kz*kz+k2*(kz*Va/Oi)**2
    disc=max(0.0,float(np.real(X*X-4*k2*kz*kz)))
    return np.sqrt(Va**2/2*(X+np.sqrt(disc)))

# Work in q=k vA/Omega_D. Scan 89° q=12..48; enough to cover paper's FAW/harmonics.
theta=np.deg2rad(89)
q_grid=np.arange(12.0,48.1,2.0)

scan_rows=[]
root_rows=[]
t0=time.time()

# smoke uses narrower harmonic cap for speed; explicit convergence checks later at selected maxima.
for wlabel,vthp,vthz in width_cases:
    proton=RingBeamSpecies(Pp,Opn,vthz,vthp,u_par,u_perp,nharm=32,nquad=150)
    species=background+[proton]
    for q in q_grid:
        kz=q*np.cos(theta); kp=q*np.sin(theta)
        w0=fast_zero_beta(kz,kp,1.0,1.0)
        # Examine a small 2D seed family around FAW; positive-control expected gamma << omega.
        seeds=[
            w0+0.002j*Opn,
            0.9*w0+0.005j*Opn,
            1.05*w0+0.01j*Opn,
        ]
        best=None
        for seed in seeds:
            def funxy(x):
                w=x[0]+1j*x[1]
                d=det_scaled(species,w,kz,kp,cN)
                return [d.real,d.imag]
            try:
                sol=root(funxy,[seed.real,seed.imag],method="hybr",
                         options={"maxfev":100,"xtol":2e-8})
                w=sol.x[0]+1j*sol.x[1]
                d=det_scaled(species,w,kz,kp,cN)
                if np.isfinite(w.real+w.imag) and abs(d)<1e-5 and w.real>0:
                    cand=(w.imag,w,abs(d),sol.success)
                    if best is None or cand[0]>best[0]:
                        best=cand
            except Exception:
                pass
        if best is not None:
            gam,w,res,success=best
            root_rows.append({
                "width_case":wlabel,"q_kvA_over_OmegaD":q,
                "omega_real_over_OmegaD":w.real,
                "gamma_over_OmegaD":w.imag,
                "omega_over_Omegap":w.real/Opn,
                "gamma_over_Omegap":w.imag/Opn,
                "det_scaled_abs":res,
                "root_success":success,
                "fast_zero_beta_seed_over_OmegaD":w0
            })
        # also store determinant along exact real FAW + small positive gamma as discovery diagnostic
        for gOp in [0.0,0.002,0.005,0.01,0.02,0.05]:
            w=w0+1j*gOp*Opn
            d=det_scaled(species,w,kz,kp,cN)
            scan_rows.append({
                "width_case":wlabel,"q_kvA_over_OmegaD":q,
                "omega_seed_over_OmegaD":w0,
                "gamma_probe_over_Omegap":gOp,
                "abs_scaled_det":abs(d)
            })

roots=pd.DataFrame(root_rows)
probes=pd.DataFrame(scan_rows)
roots.to_csv(pkg/"NF2025_reduced_ringbeam_root_smoke.csv",index=False)
probes.to_csv(pkg/"NF2025_reduced_ringbeam_FAW_probe.csv",index=False)

# Harmonic-cap convergence for up to the three strongest positive roots found.
conv_rows=[]
if len(roots):
    pos=roots[roots.gamma_over_OmegaD>0].sort_values("gamma_over_OmegaD",ascending=False).head(3)
    for _,rr in pos.iterrows():
        wlabel=rr.width_case
        vthp,vthz={x[0]:(x[1],x[2]) for x in width_cases}[wlabel]
        q=float(rr.q_kvA_over_OmegaD); kz=q*np.cos(theta); kp=q*np.sin(theta)
        seed=complex(rr.omega_real_over_OmegaD,rr.gamma_over_OmegaD)
        for nh in [20,32,45,60]:
            proton=RingBeamSpecies(Pp,Opn,vthz,vthp,u_par,u_perp,nharm=nh,nquad=180)
            species=background+[proton]
            def f(x):
                d=det_scaled(species,x[0]+1j*x[1],kz,kp,cN)
                return [d.real,d.imag]
            try:
                sol=root(f,[seed.real,seed.imag],options={"maxfev":160,"xtol":5e-9})
                w=sol.x[0]+1j*sol.x[1]
                res=abs(det_scaled(species,w,kz,kp,cN))
                conv_rows.append({"width_case":wlabel,"q":q,"nharm":nh,
                                  "omega":w.real,"gamma":w.imag,"gamma_over_Omegap":w.imag/Opn,
                                  "det_abs":res,"success":sol.success})
                seed=w
            except Exception as ex:
                conv_rows.append({"width_case":wlabel,"q":q,"nharm":nh,
                                  "omega":np.nan,"gamma":np.nan,"gamma_over_Omegap":np.nan,
                                  "det_abs":np.nan,"success":False})
pd.DataFrame(conv_rows).to_csv(pkg/"NF2025_reduced_harmonic_convergence.csv",index=False)

# Plot smoke roots.
if len(roots):
    fig,ax=plt.subplots(figsize=(7.4,4.9))
    for wlabel in roots.width_case.unique():
        s=roots[roots.width_case==wlabel]
        ax.plot(s.q_kvA_over_OmegaD,s.gamma_over_Omegap,marker="o",label=wlabel)
    ax.axhline(0,linestyle="--")
    ax.set_xlabel(r"$k v_A/\Omega_D$")
    ax.set_ylabel(r"$\gamma/\Omega_p$")
    ax.set_title("NF2025 reduced LMV-port smoke: warm-fluid background + classical ring proton")
    ax.legend()
    fig.tight_layout()
    fig.savefig(pkg/"NF2025_reduced_growth_smoke.png",dpi=300)
    fig.savefig(pkg/"NF2025_reduced_growth_smoke.pdf")
    plt.close(fig)

# Regression summary.
reg_summary={
    "perp_norm_ring_vd0":ring0.norm,
    "perp_basic_identity_max_relative_error":float(reg_df.relative_error.max()),
    "parallel_analytic_vs_direct_max_relative_error":float(pd.DataFrame(par_rows).relative_error.max()),
    "NF2025_vA_over_c":vA/c,
    "Omega_p_over_Omega_D":Opn,
    "q_scan_min":float(q_grid.min()),
    "q_scan_max":float(q_grid.max()),
    "root_count":int(len(roots)),
    "positive_root_count":int((roots.gamma_over_OmegaD>0).sum()) if len(roots) else 0,
    "max_gamma_over_Omegap":float(roots.gamma_over_Omegap.max()) if len(roots) else None,
    "elapsed_s":time.time()-t0,
    "evidence_boundary":"Python source-level port of LMV classical separable ring-beam subset. NF2025 smoke uses warm-fluid e/D/He3 backgrounds and nonrelativistic protons; it is not an exact LMV/NF2025 reproduction."
}
(pkg/"SUMMARY.json").write_text(json.dumps(reg_summary,indent=2),encoding="utf-8")

readme=f"""# Starboat P2.1-C0e — LMV classical ring-beam Python port v0.1

This package ports only the **classical separable ring-beam** subset of
`jwscook/LinearMaxwellVlasov.jl` into Python/SciPy, because Julia is not executable in the
current container.

## Source-level mapping

- `FBeam` / parallel shifted Gaussian: LMV `FBeams.jl`, `FParallelNumericals.jl`
- `FRing` / perpendicular shifted Gaussian: LMV `FRings.jl`, `FPerpendicularNumericals.jl`
- analytical parallel resonance integrals: LMV `integrals/Parallel.jl`
- Bessel-weighted perpendicular integrals: LMV `integrals/Perpendicular.jl`
- separable susceptibility tensor: LMV `Tensors.jl`
- electromagnetic curl-curl tensor: LMV `Wavenumbers.jl`

## Regression gates

Perpendicular Maxwellian identity maximum relative error:
`{reg_summary["perp_basic_identity_max_relative_error"]:.3e}`

Parallel analytical-vs-direct integral maximum relative error:
`{reg_summary["parallel_analytic_vs_direct_max_relative_error"]:.3e}`

These test the most error-prone integral conventions before any MCI interpretation.

## NF2025 smoke model

The first NF2025 calculation here is intentionally reduced:

- 25% He-3 paper state;
- e/D/He3 treated with LMV's warm-fluid tensor;
- fast proton represented by the LMV-style classical separable ring-beam;
- propagation angle 89 deg;
- q = k v_A / Omega_D from 12 to 48;
- three explicit ring-width sensitivity choices.

It is **not** an exact reproduction of the 2025 Nuclear Fusion calculation and is not used
as a physical negative result if no unstable root is found.

The purpose is to establish a source-level verified stepping stone while preserving the
evidence boundary.
"""
(pkg/"README.md").write_text(readme,encoding="utf-8")

# Save the executable port source by extracting this notebook code is awkward; write a compact provenance note.
(pkg/"SOURCE_PROVENANCE.md").write_text("""# Source provenance

The implementation follows current public `jwscook/LinearMaxwellVlasov.jl` source files
fetched during this research turn. Exact upstream file SHAs recorded:

- DistributionFunctions.jl: 6c82837aa24faac6b31c15eaa318b39e2f9fc135
- FBeams.jl: 62ffc76555ab369d1c008d25909e6f127e7e0d60
- FRings.jl: 409b12bbb4008adf9283304868f6987ce78fbbaf
- FParallelNumericals.jl: 67ae5feb8530284fac4a0644bdb6619210647629
- FPerpendicularNumericals.jl: 26f0deddf29e44118141ee15fbe8f70adce880e8
- integrals/Parallel.jl: 8183a46b61d563a3e53a8baa63302d603df3cd8c
- Tensors.jl: c5ad6743c2481af2007648742830119ae1134536
- Wavenumbers.jl: c0b09ff41be9952f0ff8a1b3f6fb659ed6d6533c

No LMV relativistic implementation is ported.
""",encoding="utf-8")

# package integrity
manifest=[]
for p in sorted(pkg.rglob("*")):
    if p.is_file():
        manifest.append((hashlib.sha256(p.read_bytes()).hexdigest(),str(p.relative_to(pkg))))
(pkg/"MANIFEST_SHA256.txt").write_text("\n".join(f"{h}  {n}" for h,n in manifest)+"\n",encoding="utf-8")
zpath=base/"Starboat_P2.1-C0e_LMV_classical_ringbeam_python_port_v0.1.zip"
with zipfile.ZipFile(zpath,"w",zipfile.ZIP_DEFLATED) as z:
    for p in sorted(pkg.rglob("*")):
        if p.is_file(): z.write(p,p.relative_to(pkg.parent))
sha=hashlib.sha256(zpath.read_bytes()).hexdigest()
Path(str(zpath)+".sha256.txt").write_text(f"{sha}  {zpath.name}\n",encoding="utf-8")

print("Regression summary:")
print(json.dumps(reg_summary,indent=2))
print("\nTop roots:")
if len(roots):
    print(roots.sort_values("gamma_over_Omegap",ascending=False).head(12).to_string(index=False))
else:
    print("No converged roots in smoke scan.")
print("\nZIP:",zpath)
print("SHA256:",sha)


# ==================== EXECUTED CELL 3 ====================
# Extend the LMV classical port with LMV's analytical Maxwellian species tensor,
# then replace the reduced warm-fluid NF2025 background by kinetic Maxwellians.

from scipy.special import ive

def maxwell_perp_compressed(vth, kperp_over_Omega, n):
    v2=vth*vth/2.0
    lam=v2*(kperp_over_Omega**2)
    # LMV besselix = exp(-|lambda|) I_n(lambda); lambda >= 0 here.
    Im=ive(abs(n-1),lam)
    Ip=ive(abs(n+1),lam)
    if n==0:
        Ip=Im
    In=ive(abs(n),lam)
    In0 = In if n==0 else lam/(2*n)*(Im-Ip)

    Jn2_F_2piv = In0
    Jn2_dF_2pi = -In0/v2

    JndJn_dF_2piv = -kperp_over_Omega*((Im+Ip)/2-In0)
    JndJn_F_2piv2 = -JndJn_dF_2piv*v2

    dJn2_dF_2piv2 = lam*(Ip-2*In0+Im)+n*(Ip-Im)/2
    dJn2_F_2piv3 = -v2*dJn2_dF_2piv2

    if abs(kperp_over_Omega) < 1e-14:
        C = -2*n if abs(n)==1 else 0.0  # code: - n*2*isone(abs(n))
        D = 2*n*v2 if abs(n)==1 else 0.0
        G=H=0.0
        I = -2.0 if abs(n)==1 else 0.0
        J = 2*v2 if abs(n)==1 else 0.0
    else:
        nO_k=n/kperp_over_Omega
        C=4*nO_k*JndJn_dF_2piv
        D=4*nO_k*JndJn_F_2piv2
        G=2*nO_k*Jn2_dF_2pi
        H=2*nO_k*Jn2_F_2piv
        I=4*nO_k**2*Jn2_dF_2pi
        J=4*nO_k**2*Jn2_F_2piv
    A=4*dJn2_dF_2piv2
    B=4*dJn2_F_2piv3
    E=2*JndJn_dF_2piv
    F=2*JndJn_F_2piv2
    K=Jn2_F_2piv
    return A,B,C,D,E,F,G,H,I,J,K

def contribution_maxwell_compressed(zs, ps, omega, kz, kp):
    z0F,z1F,z2F,z0T,z1T=zs
    A,B,C,D,E,F,G,H,I,J,K=ps
    m11=(kz*(-I*z1F+J*z0T)+I*omega*z0F)/4
    m21=1j*(kz*(C*z1F-D*z0T)-C*omega*z0F)/4
    m31=(kz*(-G*z2F+H*z1T)+G*omega*z1F)/2
    m12=-m21
    m22=(kz*(-A*z1F+B*z0T)+A*omega*z0F)/4
    m32=-1j*(kz*(E*z2F-F*z1T)-E*omega*z1F)/2
    m13=m31; m23=-m32
    m33=(kp*G*z2F+(-kp*H+2*K*omega)*z1T)/2
    return np.array([[m11,m12,m13],[m21,m22,m23],[m31,m32,m33]],complex)

class MaxwellianSpecies:
    def __init__(self,Pi,Omega,vthpar,vthperp=None,vdpar=0.0,nharm=18):
        self.Pi=Pi; self.Omega=Omega
        self.vthpar=vthpar; self.vthperp=vthpar if vthperp is None else vthperp
        self.vdpar=vdpar; self.nharm=nharm; self._pcache={}
    def precompute_perp(self,kp):
        key=round(float(kp),14)
        if key not in self._pcache:
            ko=kp/self.Omega
            self._pcache[key]={n:maxwell_perp_compressed(self.vthperp,ko,n)
                               for n in range(-self.nharm,self.nharm+1)}
        return self._pcache[key]
    def dielectric_contribution(self,omega,kz,kp):
        pc=self.precompute_perp(kp)
        out=np.zeros((3,3),complex)
        for n in range(-self.nharm,self.nharm+1):
            zs=beam_parallel_tuple(self.vthpar,self.vdpar,omega,kz,n*self.Omega)
            out += contribution_maxwell_compressed(zs,pc[n],omega,kz,kp)
        return out*(self.Pi/omega)**2

# Regression: numerical generic Maxwellian vs analytical compressed Maxwellian tensor for one ion species.
# This mirrors LMV test/tensors/NumericalVsMaxwellian.jl concept.
Pi_t=15.0; Om_t=1.0; vth_t=0.23; kz_t=0.8; kp_t=1.1; w_t=0.7+0.3j
numsp=RingBeamSpecies(Pi_t,Om_t,vth_t,vth_t,0.0,0.0,nharm=24,nquad=240)
ansp=MaxwellianSpecies(Pi_t,Om_t,vth_t,vth_t,0.0,nharm=24)
Tn=numsp.susceptibility_unit(w_t,kz_t,kp_t)
# analytical unit contribution:
Ta=ansp.dielectric_contribution(w_t,kz_t,kp_t)/(Pi_t/w_t)**2
tensor_rel=np.linalg.norm(Tn-Ta)/np.linalg.norm(Ta)

# Exact kinetic background central NF2025 model.
kin_background=[
    MaxwellianSpecies(Pe,Oen,vth(2000,m_e),nharm=8),
    MaxwellianSpecies(PD,ODn,vth(2000,mD),nharm=18),
    MaxwellianSpecies(PHe,OHen,vth(2000,mHe3),nharm=18),
]

# Refine only the strongest smoke candidates from prior scan, plus neighboring q.
candidate_specs=[
    ("W010_010",0.01*ut,0.01*ut,[28,30,32,34,36]),
    ("W001_010",0.001*ut,0.01*ut,[24,26,28,30,32]),
    ("W020_020",0.02*ut,0.02*ut,[28,30,32,34,36,40,42]),
]
kin_rows=[]
for label,vthp,vthz,qs in candidate_specs:
    for nhp in [24,36,50]:
        proton=RingBeamSpecies(Pp,Opn,vthz,vthp,u_par,u_perp,nharm=nhp,nquad=220)
        species=kin_background+[proton]
        prev=None
        for q in qs:
            kz=q*np.cos(theta); kp=q*np.sin(theta)
            # seed from reduced model if same q exists, otherwise FAW seed
            match=roots[(roots.width_case==label)&(roots.q_kvA_over_OmegaD==q)]
            seeds=[]
            if len(match):
                r=match.sort_values("gamma_over_Omegap",ascending=False).iloc[0]
                seeds.append(complex(r.omega_real_over_OmegaD,r.gamma_over_OmegaD))
            if prev is not None: seeds.append(prev)
            w0=fast_zero_beta(kz,kp,1.0,1.0)
            seeds += [w0+0.02j*Opn, 0.8*w0+0.05j*Opn, 0.65*w0+0.1j*Opn]
            best=None
            for seed in seeds:
                def ff(x):
                    if x[0]<=0 or abs(x[1])>5:
                        return [1e3+x[0],1e3+x[1]]
                    d=det_scaled(species,x[0]+1j*x[1],kz,kp,cN)
                    if not np.isfinite(d.real+d.imag): return [1e3,1e3]
                    return [d.real,d.imag]
                try:
                    sol=root(ff,[seed.real,seed.imag],options={"maxfev":140,"xtol":3e-9})
                    w=sol.x[0]+1j*sol.x[1]
                    res=abs(det_scaled(species,w,kz,kp,cN))
                    if np.isfinite(w.real+w.imag) and w.real>0 and res<2e-5:
                        cand=(w.imag,w,res,sol.success)
                        if best is None or cand[0]>best[0]: best=cand
                except Exception:
                    pass
            if best:
                gam,w,res,success=best
                prev=w
                kin_rows.append({
                    "width_case":label,"proton_nharm":nhp,"q":q,
                    "omega_over_OmegaD":w.real,"gamma_over_OmegaD":w.imag,
                    "omega_over_Omegap":w.real/Opn,"gamma_over_Omegap":w.imag/Opn,
                    "det_abs":res,"root_success":success
                })

kin=pd.DataFrame(kin_rows)
kin.to_csv(pkg/"NF2025_kinetic_background_refinement.csv",index=False)

# Quadrature convergence at strongest kinetic-background positive root.
quad_rows=[]
if len(kin) and (kin.gamma_over_OmegaD>0).any():
    rr=kin[kin.gamma_over_OmegaD>0].sort_values("gamma_over_Omegap",ascending=False).iloc[0]
    label=rr.width_case; q=float(rr.q)
    vthp,vthz={x[0]:(x[1],x[2]) for x in width_cases}[label]
    kz=q*np.cos(theta); kp=q*np.sin(theta); seed=complex(rr.omega_over_OmegaD,rr.gamma_over_OmegaD)
    for nq in [80,120,160,220,320]:
        proton=RingBeamSpecies(Pp,Opn,vthz,vthp,u_par,u_perp,nharm=50,nquad=nq)
        species=kin_background+[proton]
        def ff(x):
            d=det_scaled(species,x[0]+1j*x[1],kz,kp,cN)
            return [d.real,d.imag]
        sol=root(ff,[seed.real,seed.imag],options={"maxfev":160,"xtol":2e-10})
        w=sol.x[0]+1j*sol.x[1]
        res=abs(det_scaled(species,w,kz,kp,cN))
        quad_rows.append({"width_case":label,"q":q,"nquad":nq,
                          "omega":w.real,"gamma":w.imag,"gamma_over_Omegap":w.imag/Opn,
                          "det_abs":res,"success":sol.success})
        seed=w
pd.DataFrame(quad_rows).to_csv(pkg/"NF2025_kinetic_background_quadrature_convergence.csv",index=False)

# Plot kinetic refinement.
if len(kin):
    fig,ax=plt.subplots(figsize=(7.4,4.9))
    for (lab,nh),s in kin.groupby(["width_case","proton_nharm"]):
        ax.plot(s.q,s.gamma_over_Omegap,marker="o",label=f"{lab}, N_h={nh}")
    ax.axhline(0,linestyle="--")
    ax.set_xlabel(r"$k v_A/\Omega_D$")
    ax.set_ylabel(r"$\gamma/\Omega_p$")
    ax.set_title("NF2025 classical LMV-port refinement with kinetic Maxwellian backgrounds")
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(pkg/"NF2025_kinetic_background_growth.png",dpi=300)
    fig.savefig(pkg/"NF2025_kinetic_background_growth.pdf")
    plt.close(fig)

# Update summary.
summary2=json.loads((pkg/"SUMMARY.json").read_text())
summary2.update({
    "analytic_vs_generic_maxwellian_tensor_relative_error":float(tensor_rel),
    "kinetic_background_root_count":int(len(kin)),
    "kinetic_background_positive_root_count":int((kin.gamma_over_OmegaD>0).sum()) if len(kin) else 0,
    "kinetic_background_max_gamma_over_Omegap":float(kin.gamma_over_Omegap.max()) if len(kin) else None,
})
(pkg/"SUMMARY.json").write_text(json.dumps(summary2,indent=2),encoding="utf-8")

print("Maxwellian tensor regression rel error:", tensor_rel)
if len(kin):
    print("\nStrongest kinetic-background roots:")
    print(kin.sort_values("gamma_over_Omegap",ascending=False).head(20).to_string(index=False))
print("\nQuadrature convergence:")
print(pd.DataFrame(quad_rows).to_string(index=False))


# ==================== EXECUTED CELL 11 ====================
# Persist the executed LMV-port source from the notebook history where possible,
# and generate a consolidated C-series preregistration/report.

from pathlib import Path
import hashlib, json, zipfile, pandas as pd, numpy as np, shutil, re, textwrap

base=Path("/mnt/data")

# Save notebook-executed source cells that defined/extended the port.
# The IPython `In` history is available in this stateful kernel.
hist_path=base/"Starboat_P2_LMV_python_port_executed_source_v0.1.py"
parts=[]
for idx,src in enumerate(In):
    if isinstance(src,str) and ("class RingBeamSpecies" in src or "class MaxwellianSpecies" in src):
        parts.append(f"\n# ==================== EXECUTED CELL {idx} ====================\n{src}\n")
hist_path.write_text(
    "# Executed source capture for the Starboat P2 LMV classical Python port.\n"
    "# Generated from the live Jupyter execution history. Upstream formula provenance is documented in C0e.\n"
    + "\n".join(parts),
    encoding="utf-8"
)

# Nonlinear sentinel preregistration based on actual new results.
sentinel = r"""# Starboat P2.1-C2 Nonlinear MCI Sentinel Matrix — Preregistration v0.1

Date: 2026-08-21

## Purpose

Test whether the linear MCI accessibility trends found in the source-level LMV classical
ring-beam port predict **nonlinear donor-to-target energy transfer**, rather than merely
linear field growth.

This preregistration is deliberately small. It does not authorize a broad PIC parameter sweep.

## Common truth observable

For every nonlinear run retain separately:

\[
\Delta E_p,\quad
\Delta E_D,\quad
\Delta E_{He3},\quad
\Delta E_e,\quad
\Delta E_E,\quad
\Delta E_B.
\]

Primary transfer quantity:

\[
\eta_{p\rightarrow D}(t)
=
\frac{\Delta E_D(t)}{-\Delta E_p(t)}.
\]

Secondary:

\[
\eta_{p\rightarrow {\rm ions}}
=
\frac{\Delta E_D+\Delta E_{He3}}{-\Delta E_p}.
\]

No conclusion may be based solely on \(\gamma\).

## Sentinel S0 — published positive-control class

NF2025 25% He-3 state:
- \(\xi_p=10^{-3}\)
- \(u_{\perp0}/v_A=0.9\)
- \(u_{\parallel0}/v_A=6.08\)
- ring widths: use the explicit sensitivity family, not an invented “exact” paper width.

Purpose:
- recover strong MCI;
- verify proton loss and thermal-ion/field gain;
- verify cyclotron-harmonic / Doppler-tilted spectrum.

## Sentinel S1 — moderate pitch-displacement branch

Same physical background, same proton fraction and birth speed.
Choose the fixed-energy ring center near:
- \(u_{\perp0}/v_A=1.5\)
- \(u_{\parallel0}/v_A=\sqrt{u^2-1.5^2}\).

The linear q=32 branch is nearly null, but k-rescue finds a positive branch near q~20 with
\(\gamma/\Omega_p\sim 0.09\).

Purpose:
- test whether moving the resonant window in k changes nonlinear ion heating as predicted;
- prevent confusing “q=32 branch disappears” with “MCI disappears”.

## Sentinel S2 — high-pitch weak branch

Fixed-energy pitch near 70 degrees:
- \(u_{\perp0}/v_A\approx5.8\)
- \(u_{\parallel0}/v_A\approx2.03\)
- best sampled linear branch near q~52;
- refined \(\gamma/\Omega_p\approx1.11\times10^{-3}\).

Purpose:
- test whether a weak but converged high-pitch MCI produces appreciable nonlinear transfer.

## Sentinel S3 — concentration-suppressed positive-control geometry

Keep the **ideal NF ring geometry** but reduce proton fraction to:
\[
\xi_p=10^{-5}
\]
and separately one Starboat-like concentration:
\[
\xi_p=7.67\times10^{-6}.
\]

Linear fixed-background result:
- \(10^{-5}\): max sampled \(\gamma/\Omega_p\sim9.4\times10^{-8}\);
- \(7.67\times10^{-6}\): \(\sim5.25\times10^{-8}\).

Purpose:
- determine whether concentration suppression alone makes nonlinear transfer negligible.

## Sentinel S4 — density control

\[
\xi_p=5\times10^{-5}
\]

with the ideal NF ring.

Linear result:
\[
\gamma/\Omega_p\sim3.26\times10^{-3}.
\]

This bridges S0 and S3 and tests the steep concentration dependence.

## Sentinel S5 — no-fast-proton noise floor

Same thermal plasma, no energetic proton population.

Purpose:
- establish numerical field/heating floor;
- alpha/D/He3 heating in a positive run must exceed this floor comfortably.

## Mandatory convergence

At minimum:
- two particles-per-cell levels;
- two cell resolutions for S0 and S3;
- ring-width sensitivity for S0;
- total energy residual <=2%, target <=1% for production;
- species energy change must exceed numerical energy error and no-proton floor.

## Kill criteria

The linear-to-nonlinear hypothesis is rejected if:
- linear growth changes strongly but \(\eta_{p\to D}\) does not;
- apparent target heating is comparable to total-energy drift;
- S3 heating does not fall above the no-proton numerical floor;
- the positive control is not reproduced robustly.

## Evidence boundary

These sentinels are in the NF2025 homogeneous background. They do not yet include Starboat
orbit escape. Open-residence PIC/kinetic treatment is a later gate after this nonlinear bridge.
"""
sentinel_path=base/"Starboat_P2.1-C2_nonlinear_MCI_sentinel_PREREG_v0.1.md"
sentinel_path.write_text(sentinel,encoding="utf-8")

# Consolidated research report v0.6
report = r"""# 星舟 P2：有限驻留集体传能理论与 MCI 可达性研究 v0.6

**日期：2026-08-21**  
**状态：P2.1 canonical benchmarks PASS；D–³He MCI positive-control linear bridge established in a source-level LMV classical port; nonlinear PIC bridge remains open.**

---

## 0. 本轮最重要的结论

研究已经从：

\[
\text{“Starboat 为什么没有 K1-passing eigenmode？”}
\]

进一步收缩为：

\[
\boxed{
\text{哪些 fast-ion density / resonance / phase-space / residence structures 决定 MCI 是否成为可用的 donor-to-target energy-transfer channel？}
}
\]

本轮首次建立了一个能明确恢复强 D–³He proton-ring MCI 的、源码逐式可审计的
LMV classical separable-ring 子集 Python port。

它不是另起炉灶的新 solver：
- parallel beam integral 逐式来自 LMV `integrals/Parallel.jl`;
- perpendicular Bessel integral 来自 `integrals/Perpendicular.jl`;
- susceptibility tensor 来自 `Tensors.jl`;
- ring / beam distributions 来自 LMV `FRing` / `FBeam`.

当前没有移植 LMV 自己也标记为 “not stress tested” 的 relativistic species path。

---

# 1. 源码移植回归

### 1.1 perpendicular Maxwellian–Bessel identity

numerical ring with \(v_d=0\) 与 analytical Maxwellian Bessel identity：

\[
\max {\rm relative\ error}
=
1.62\times10^{-14}.
\]

### 1.2 parallel plasma-dispersion integral

LMV analytical drifting-Maxwellian pole integral 与直接复积分：

\[
\max {\rm relative\ error}
=
5.19\times10^{-15}.
\]

### 1.3 full Maxwellian susceptibility tensor

generic numerical separable tensor 与 LMV analytical Maxwellian tensor：

\[
\boxed{
{\rm relative\ Frobenius\ error}
=
6.55\times10^{-16}.
}
\]

因此 port 中最容易出符号、归一化和 Bessel-index 错误的三层均已通过回归。

---

# 2. NF2025 strong-MCI positive-control bridge

25% He-3 reference state：

\[
n_e=5\times10^{19}\ {\rm m^{-3}},
\quad
B=3.7\ {\rm T},
\]

\[
T_e=T_D=T_{He3}=2\ {\rm keV},
\]

\[
\xi_p=10^{-3},
\]

\[
u_{\perp0}/v_A=0.9,
\quad
u_{\parallel0}/v_A=6.08.
\]

在 kinetic Maxwellian e/D/He3 background + classical proton ring 下，得到多组强正增长根。

代表 1%/1% width：

\[
q\equiv kv_A/\Omega_D=32,
\]

\[
\omega/\Omega_D
=
25.51728,
\]

\[
\boxed{
\gamma/\Omega_p
=
0.16818.
}
\]

较窄 0.1%/1% ring：

\[
\boxed{
\gamma/\Omega_p
=
0.20170
}
\]

附近。

这些根不是 harmonic truncation artifact：

\[
N_h=24,36,50
\]

结果不变至显示精度；perpendicular Gauss quadrature：

\[
N_q=80\rightarrow320
\]

同样稳定。

因此：

\[
\boxed{
\text{positive-control strong MCI is recovered in the ported classical LMV physics.}
}
\]

注意：这仍不是 NF2025 的 exact published growth-map reproduction，因为论文未给出本 case 的 exact ring widths，
而且当前 proton 是 classical。它是**positive-control class recovery**。

---

# 3. pitch / shell 不是单调 no-go

固定 q=32 时，单独把：

\[
v_{\perp0}/v_A:
0.9\rightarrow1.2\rightarrow1.5
\]

使 tracked branch：

\[
\gamma/\Omega_p:
0.168
\rightarrow0.0578
\rightarrow\sim0.
\]

但是重新扫描 k 后，保持 proton total speed 不变的 pitch morph 表明 MCI 会换 harmonic / 换 k：

- pitch \(8.42^\circ\): max sampled \(\gamma/\Omega_p=0.168\);
- pitch \(14.13^\circ\): \(\sim0.0891\);
- pitch \(19.98^\circ\): \(\sim0.0415\);
- pitch \(29.22^\circ\): \(\sim0.01265\).

高 pitch 扫描仍存在窄 resonance windows：

- \(34.7^\circ\): \(1.28\times10^{-4}\);
- \(47.1^\circ\): \(4.07\times10^{-4}\);
- \(54.4^\circ\): \(\sim1.01\times10^{-2}\);
- \(63.5^\circ\): \(4.11\times10^{-3}\);
- \(70.7^\circ\): \(1.11\times10^{-3}\).

因此：

\[
\boxed{
\text{high pitch alone does not eliminate MCI.}
}
\]

它主要重排 cyclotron-resonance windows。

---

# 4. “净 parallel directedness”不是正确控制量

把单向 \(+6.08v_A\) ring 逐步变成等权 \(\pm6.08v_A\) counter-ring：

\[
D_{\parallel}:1\rightarrow0
\]

时 q=32 tracked growth：

\[
0.168\rightarrow0.0999.
\]

所以即使：

\[
\langle v_\parallel\rangle=0,
\]

只要仍有一半粒子占据正确 resonant \(v_\parallel\)，MCI 仍可很强。

因此废弃把：

\[
|\langle v_\parallel\rangle|/\sqrt{\langle v_\parallel^2\rangle}
\]

作为核心 accessibility parameter 的想法。

更合理的对象应是：

\[
\boxed{
\text{resonant parallel occupancy}
}
\]

而不是 signed mean drift。

---

# 5. harmonic attribution

对 q=32 positive control：

dominant proton harmonic：

\[
n=11.
\]

其 projected non-Hermitian susceptibility 在所有 harmonics 中占主导。

B20 synthetic intermediate state：

\[
(v_\perp/v_A,v_\parallel/v_A)\simeq(1.498,3.04)
\]

出现 non-monotonic resurgence：

\[
\gamma/\Omega_p\simeq0.0886.
\]

harmonic decomposition 显示：

\[
\boxed{n=12}
\]

成为主导，且 parallel resonance detuning：

\[
z_{12}
=
\frac{\omega-k_\parallel u_\parallel-12\Omega_p}
{k_\parallel v_{\parallel r}}
\simeq -0.031.
\]

即几乎精确扫过第 12 proton cyclotron resonance。

所以这不是简单数值噪声，而是一个可以由 cyclotron resonance geometry 解释的 branch reopening。

---

# 6. 当前最强的因果轴：fast-proton concentration

NF2025：

\[
\xi_p=10^{-3}.
\]

Starboat matched states：

\[
\xi_{p,B15}
=
3.29\times10^{-6},
\]

\[
\xi_{p,B20}
=
7.67\times10^{-6}.
\]

即比 NF positive control 分别低约：

\[
304\times,\qquad130\times.
\]

在**完全保持理想 NF strong-MCI ring geometry 与 NF thermal background**的情况下，仅改变 \(\xi_p\)，
最大 sampled growth：

| \(\xi_p\) | max sampled \(\gamma/\Omega_p\) |
|---:|---:|
| \(10^{-3}\) | \(1.68\times10^{-1}\) |
| \(5\times10^{-4}\) | \(1.07\times10^{-1}\) |
| \(10^{-4}\) | \(2.95\times10^{-2}\) |
| \(5\times10^{-5}\) | \(3.26\times10^{-3}\) |
| \(3\times10^{-5}\) | \(5.78\times10^{-6}\) |
| \(10^{-5}\) | \(9.37\times10^{-8}\) |
| \(7.67\times10^{-6}\) | \(5.25\times10^{-8}\) |
| \(3.29\times10^{-6}\) | \(1.26\times10^{-8}\) |

细扫 \(2\times10^{-5}\) 到 \(6\times10^{-5}\) 表明不是严格 zero-crossing transition，而是 steep continuous suppression。

因此目前最有力的新判断是：

\[
\boxed{
\text{fast-proton concentration dilution alone can suppress a known strong-MCI geometry by many orders of magnitude.}
}
\]

这是一个 fixed-background causal statement，不是 Starboat full-state calculation。

---

# 7. 对 Starboat P1 null 的新解释层次

P1 曾主要把注意力集中在：

\[
\text{orbit-derived VDF geometry}
\]

和 finite residence。

P2 当前提示应该重新排序候选瓶颈：

1. **fast-product concentration / drive density**；
2. cyclotron resonance occupancy；
3. perpendicular Bessel/ring overlap；
4. orbit-conditioned VDF shape/correlations；
5. finite wave/donor/source residence；
6. nonlinear saturated target partition。

也就是说，Starboat passive-local transfer 可能在进入复杂 open-residence 问题以前，就已经因 trace fast-product density 而大幅弱化。

但仍不能据此跳到 universal no-go，因为：
- reactor state / fast-product accumulation 可改变 \(\xi_p\)；
- global/high-Q/externally driven modes 可积累能量；
- nonlinear source replenishment 与 local temporal eigenmode 不是同一问题。

---

# 8. 新的候选 accessibility quantity

不再使用单一 K1 或 net directedness。

对 cyclotron harmonic n，候选 linear building block 应包含：

\[
v_{\parallel,\rm res}
=
\frac{\omega-n\Omega_p}{k_\parallel},
\]

以及在 resonant parallel slice 上的 population/derivative，乘以 perpendicular Bessel coupling：

\[
\mathcal O_n
\sim
\xi_p
\int
2\pi v_\perp\,dv_\perp\,
\mathcal D[f_p](v_{\parallel,\rm res},v_\perp)
J_n^2
\left(
\frac{k_\perp v_\perp}{\Omega_p}
\right).
\]

这里 \(\mathcal D[f]\) 不能事先武断规定为 \(f\) 或单个梯度；
它应从完整 susceptibility / species work 推导。

真正希望寻找的是：

\[
\boxed{
\text{drive overlap}
\times
\text{field residence}
\times
\text{source persistence}
}
\]

与 nonlinear：

\[
\eta_{p\to D}
\]

之间的关系。

---

# 9. 下一阶段已经预注册

非线性不做大网格，只做 sentinel matrix：

- S0: NF positive control;
- S1: shifted-pitch but still linearly positive;
- S2: high-pitch weak positive;
- S3: Starboat-like trace proton concentration with ideal NF ring;
- S4: intermediate concentration;
- S5: no-fast-proton noise floor.

核心判断：

\[
\boxed{
\text{does nonlinear donor→target transfer collapse together with the trace-density linear suppression?}
}
\]

如果 YES，再进入 open finite-residence / orbit VDF。

如果 NO，则线性 MCI growth 不是可用 transfer 的好 predictor，P2 必须重构。

---

# 10. 一区论文状态

当前已经具备：

- published positive control;
- independent source-level solver derivation;
- numerical integral/tensor regression;
- harmonic/quadrature convergence;
- controlled pitch/shell/directedness experiments;
- harmonic mechanism attribution;
- fast-product-density causal scan;
- prior-art bounded novelty statement.

因此已经从“准备冲一区”推进到：

\[
\boxed{
\text{Nuclear Fusion paper core hypothesis is now experimentally defined.}
}
\]

仍缺的决定性证据：

\[
\boxed{
\text{nonlinear PIC species-energy transfer across the concentration/pitch sentinels}
}
\]

以及随后至少一个：

\[
\boxed{
\text{orbit/open-residence comparison}.
}
\]

在这两项完成前，不建议提前宣称 PRX-level universal law。
"""
report_path=base/"星舟_P2_有限驻留集体传能理论_文献与缺口审计_v0.6.md"
report_path.write_text(report,encoding="utf-8")

# Cumulative report v0.50 - append compact standalone increment to v0.49 if available.
src=base/"星舟_总研究讨论报告_v0.49.md"
if src.exists():
    prev=src.read_text(encoding="utf-8")
else:
    prev="# 星舟总研究讨论报告 v0.50\n"
increment=r"""

---

# 第三号对话页增量：P2.1-C0e–C0k — MCI positive control、harmonic morphing 与 fast-product concentration

日期：2026-08-21

## 核心新增

1. 基于 `LinearMaxwellVlasov.jl` 当前公开源码逐式移植 classical separable ring-beam 子集；
2. 三层公式回归达到 \(10^{-14}\)–\(10^{-16}\)；
3. NF2025 D–³He proton ring positive-control class 恢复强 MCI：
   \[
   \gamma/\Omega_p\sim0.17-0.20;
   \]
4. harmonic 与 quadrature convergence 通过；
5. fixed-energy pitch morph 表明 MCI 会换 harmonic / 换 k，不是单调 pitch threshold；
6. symmetric counter-ring 仍可强不稳定，故 signed mean parallel drift 不是 accessibility parameter；
7. harmonic decomposition 识别 NF branch 的 \(n=11\) 与 synthetic resurgence 的 \(n=12\) exact-resonance reopening；
8. fast-proton fraction causal scan：
   \[
   10^{-3}\rightarrow10^{-5}
   \]
   使最大 growth 从 \(\sim1.7\times10^{-1}\Omega_p\) 降到 \(\sim10^{-7}\Omega_p\)；
9. Starboat matched proton fractions：
   \[
   3.29\times10^{-6},\quad7.67\times10^{-6}
   \]
   在 ideal NF-ring fixed-background control 中只给 \(\sim10^{-8}-10^{-7}\Omega_p\) growth；
10. 下一 gate 冻结为 nonlinear PIC sentinel matrix，而不是继续 broad linear scan。

## 当前候选主结论

\[
\boxed{
\text{trace energetic-product density and cyclotron-resonance occupancy jointly control whether a nominally MCI-favourable VDF can deliver appreciable collective growth.}
}
\]

这仍是 linear causal result；nonlinear donor→target efficiency 尚未关闭。
"""
cum_path=base/"星舟_总研究讨论报告_v0.50.md"
cum_path.write_text(prev+increment,encoding="utf-8")

# Hash files
def hashwrite(p):
    h=hashlib.sha256(p.read_bytes()).hexdigest()
    Path(str(p)+".sha256.txt").write_text(f"{h}  {p.name}\n",encoding="utf-8")
    return h
for p in [hist_path,sentinel_path,report_path,cum_path]:
    print(p.name,hashwrite(p))

print("Captured source length:",hist_path.stat().st_size)
