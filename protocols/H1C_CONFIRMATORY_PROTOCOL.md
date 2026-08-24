# Starboat H1C prospective confirmatory nonlinear replication — frozen protocol v0.1

Freeze date: 2026-08-23, before H1C execution.

## Evidence class

**PROSPECTIVE CONFIRMATORY REPLICATION** of the specific nonlinear signatures discovered in H0 and replicated exploratorily in H1.

This is **not** a retroactive pass of the original C2/S0 positive-control gate. H0 was NOT PASSED and H1 was explicitly exploratory. H1C tests a narrower hypothesis prospectively: whether the fast-proton donor loss and q=46--54 magnetic response seen in H1 reproduce in an independent box length with donor-scale matched accounting.

## Frozen physical setup

Matched pair, S5 before S0:

- Official EPOCH v4.20.1 Windows-native verified executable.
- Homogeneous NF-like D--3He background and favourable fast-proton ring exactly as H1.
- L = 32 wavelengths of the q=32 reference mode.
- Lx = 0.30598007771122038 m.
- nx = 6848, preserving H1 spatial resolution.
- Spectral spacing: Delta q = 1.
- t_end = 3 tau_p. Do not shorten the horizon.
- thermal ppc = 64 for electron, D and He3.
- S0 fast-proton ppc = 128.
- NPROC = **10**, frozen from the completed 2026-08-23 rank benchmark.
- dt_snapshot = 0.05 tau_p, 61 expected SDF outputs including the initial output.
- final output forced restartable so a later horizon extension need not repeat 0--3 tau_p.

Only box length/nx and restartability differ from H1 physics/output geometry. Density, temperatures, ring centre/width, fields, dt multiplier and ppc are unchanged.

## Frozen primary confirmatory observables

All endpoint/window metrics must be computed from the matched S0 and S5 pair with the same analysis definitions used for H1.

1. **Fast-proton donor loss**
   - Define fractional donor loss: `f_p = -Delta E_p / E_p(t0)` in S0.
   - Pass criterion: median `f_p` over t/taup = 2.8--3.0 is **>= 1.0e-4** and Delta E_p is negative at all five final snapshots.

2. **q=46--54 magnetic-band replication**
   - Primary spectral band is frozen as q in [46,54]; no post-hoc replacement by a different band is allowed for the primary decision.
   - Pass criterion A: median matched terminal-window power ratio `P_S0/P_S5` over 2.8--3.0 tau_p is **>= 5**.
   - Pass criterion B: S0 log-amplitude fit over 0.5--3.0 tau_p has gamma/Omega_p > 0 and R^2 **>= 0.75**.
   - q=32, q=48, q=52 and terminal peak q are secondary diagnostics only.

3. **Donor-scale matched energy accounting**
   - Recipient excess = matched S0-S5 excess in D + He3 + electron + field energy.
   - Closure residual = recipient excess - donor loss.
   - Pass criterion: median `abs(closure residual)/donor loss` over 2.8--3.0 tau_p is **<= 0.30**.
   - Global total-energy residual / initial particle energy must remain **<= 1% in both S0 and S5** at the endpoint.

## Secondary / falsification observables

- Matched D excess, He3 excess, and D+He3 excess are reported separately.
- **No positive thermal-ion-heating threshold is imposed for H1C.** If D+He3 remains <=0, then donor-to-thermal-ion heating remains NOT PASSED even if the narrower donor/field spectral replication passes.
- Electron and field excess are reported separately; they must not be silently relabelled as thermal-ion heating.

## Decision logic

- **H1C CONFIRMATORY REPLICATION PASS** only if primary items 1, 2A, 2B and 3 all pass.
- If donor/spectral criteria pass but donor-scale closure fails: spectral/donor replication is HAVE, nonlinear energy-partition confirmation is NOT PASSED.
- If closure passes but D+He3 target heating is not positive: confirm only donor-to-plasma/field energy redistribution, not proton-to-thermal-ion efficiency.
- No S4/S3 concentration claim is unlocked automatically. A new S4/S3 protocol must be frozen after H1C interpretation.

## Why no 4-vs-10 invariance run

The user elected to proceed directly to the new physics task. MPI-rank dependence is therefore treated as an execution-provenance change rather than an independently tested numerical-invariance gate. H1C is a new, prospectively frozen 10-rank realization and is not required to be bitwise comparable to the 4-rank H0/H1 realization.
