# Starboat M1/M2 prospective intermediate-concentration map - frozen protocol v0.1

Freeze date: 2026-08-24, after H1C confirmatory PASS and S4/S3A concentration-suppression PASS, before M1/M2 execution.

## Evidence class

**PROSPECTIVE INTERMEDIATE-CONCENTRATION MAPPING.**

Purpose: locate the finite-horizon nonlinear transition between the established H1C point xi_p=np/ne=1e-3 and the suppressed S4 point 5e-5 without changing the already-passed H1C or S4/S3A decisions.

## Frozen cases

- M1: xi_p=np/ne=3e-4; np=1.5e16 m^-3; nD=2.4985e19 m^-3.
- M2: xi_p=np/ne=1e-4; np=5e15 m^-3; nD=2.4995e19 m^-3.

All other geometry/output parameters are identical to H1C/S4/S3A: L32W, nx=6848, Delta q=1, t_end=3 tau_p, thermal ppc64, fast-proton ppc128, NPROC=10, final output restartable. Reuse the completed hash-pinned H1C-S5 reference.

## Frozen classification

For each point, compute the same terminal-window medians over 2.8--3.0 tau_p inclusive:

- donor fractional loss f_p;
- q=46--54 magnetic-band ratio R_B relative to H1C-S5.

Classify:
- **ESTABLISHMENT DETECTED** if f_p >=1e-4 AND R_B >=5;
- **ESTABLISHMENT NOT DETECTED** if f_p <1e-4 AND R_B <5;
- **MIXED / TRANSITION** otherwise.

Also report q46--54 gamma/Omega_p and R2, matched species/field energy excess, and global energy residual. No post-hoc threshold change is allowed.

This map is not required for the v0.8 manuscript claims; it is an optional quantitative refinement of the transition curve.
