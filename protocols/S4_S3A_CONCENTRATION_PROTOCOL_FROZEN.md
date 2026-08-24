# Starboat S4/S3A prospective concentration-suppression bridge — frozen protocol v0.1

Freeze date: 2026-08-23, after H1C analysis and before S4/S3A execution.

## Evidence class

**PROSPECTIVE CONCENTRATION-SUPPRESSION TEST.**

H1C prospectively confirmed the favourable xi_p=1e-3 positive-control response. This protocol now tests the linear abundance-continuation prediction that the same ring geometry fails to establish a comparable nonlinear response when the fast-proton abundance is reduced.

This is not an open-residence/orbit-escape test.

## Frozen geometry and execution

- Official EPOCH v4.20.1 Windows-native verified executable.
- Same homogeneous D--3He background, ring centre/width, B field, temperature, resolution, output cadence and ppc as H1C.
- L = 32 q=32 reference wavelengths; nx=6848; Delta q=1.
- t_end=3 tau_p; do not shorten.
- thermal ppc=64; fast-proton ppc=128.
- NPROC=10.
- final output restartable.
- run order: S4 first, then S3A.

Concentrations use xi_p=np/ne:

- **S4:** xi_p=5e-5, np=2.5e15 m^-3, nD=2.49975e19 m^-3.
- **S3A:** xi_p=1e-5, np=5e14 m^-3, nD=2.49995e19 m^-3.

Charge neutrality is preserved with ne=5e19 m^-3 and nHe3=1.25e19 m^-3.

## Frozen common no-proton reference

Do **not** rerun an identical S5. Reuse the already completed 10-rank H1C-S5 case because geometry, thermal ppc, nx, L, horizon and output definitions are identical.

Frozen H1C-S5 deck SHA-256:
`8d54d8881765379bd4836b4632ec2b87b2fec50d301286dbf8b53bdd7f20371d`

Frozen H1C-S5 `sdf_sha256.txt` SHA-256:
`3d12a9dff6f51ff989b9ba8484c1d1c9deb899448872b43d20c5750ed641525a`

The compact baseline energy/spectral CSVs are included under `reference/` and derive from the archived H1C raw S5 outputs.

## Primary suppression gate

For each S4 and S3A, compute the same matched quantities against the frozen H1C-S5 reference.

A low-abundance case is classified **NONLINEAR ESTABLISHMENT NOT DETECTED** only if both hold over t/taup=2.8--3.0:

1. median fast-proton fractional donor loss `< 1.0e-4`; and
2. median q=46--54 magnetic-band power ratio relative to H1C-S5 `< 5`.

The overall **CONCENTRATION-SUPPRESSION BRIDGE = PASS** only if **both S4 and S3A** satisfy both inequalities.

These thresholds deliberately invert the H1C positive-establishment thresholds and were frozen before S4/S3A execution.

## Secondary diagnostics

Report without changing the primary decision:

- q=46--54 log-amplitude gamma/Omega_p and R^2 over 0.5--3 tau_p;
- q48, q52, q32 and terminal peak q;
- D, He3, D+He3, electron and field matched excess;
- global energy residual;
- donor-scale closure only when donor loss is large enough for the ratio to be numerically meaningful;
- effect-size ratios relative to H1C xi_p=1e-3.

## Falsification

If either low-abundance case still satisfies both H1C positive-establishment thresholds (donor fractional loss >=1e-4 and q=46--54 ratio >=5), the proposed steep abundance suppression is **NOT PASSED** for this nonlinear finite-horizon test, regardless of the linear continuation result.

## Deferred Starboat-like point

xi_p=7.67e-6 is not run automatically in this stage. It is frozen as optional S3B only if S3A remains measurably above the no-proton floor or if the final manuscript specifically requires the exact Starboat-like concentration. This avoids another ~4.5 h production run when S3A already lies in the predicted deeply suppressed regime.
