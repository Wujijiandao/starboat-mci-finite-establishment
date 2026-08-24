# S4/S3A prospective concentration-suppression decision

Evidence class: **PROSPECTIVE CONCENTRATION-SUPPRESSION TEST**.

## Primary decision

**CONCENTRATION-SUPPRESSION BRIDGE = PASS.**

The decision rule was frozen before S4/S3A execution: each low-abundance case must have (i) terminal-window median fast-proton fractional donor loss < 1.0e-4 and (ii) terminal-window median q=46--54 magnetic-band power ratio relative to the frozen H1C-S5 reference < 5. Both cases satisfy both inequalities.

| Case | xi_p=np/ne | median donor fractional loss (2.8-3.0 tau_p) | donor gate | median q46-54 ratio | spectral gate | classification |
|---|---:|---:|---|---:|---|---|
| H1C | 1e-3 | 2.034202514e-04 | >=1e-4 PASS | 22.222029 | >=5 PASS | establishment detected / confirmatory PASS |
| S4 | 5e-5 | 5.491369248e-06 | <1e-4 PASS | 0.837934 | <5 PASS | establishment not detected |
| S3A | 1e-5 | 4.251661205e-06 | <1e-4 PASS | 0.821547 | <5 PASS | establishment not detected |

Relative to H1C, the terminal donor-loss indicator is lower by factors 37.04 (S4) and 47.84 (S3A). The terminal q46--54 power-ratio indicator is lower by factors 26.52 and 27.05.

## Secondary diagnostics

S4 q46--54 log-amplitude fit: gamma/Omega_p=-0.000881686, R2=0.000819518.

S3A q46--54 log-amplitude fit: gamma/Omega_p=-0.00192956, R2=0.0060876.

These near-zero slopes with negligible R2 do not provide evidence for coherent exponential band growth. Endpoint global energy residual fractions are 0.6990% (S4) and 0.7592% (S3A), both below 1%. Donor losses are so small that donor-scale closure ratios are numerically ill-conditioned and are not used as a suppression criterion, as preregistered.

## Interpretation boundary

This PASS establishes a finite-horizon nonlinear concentration contrast for the frozen homogeneous ring family and L32W/T3 EPOCH configuration. It does **not** identify a universal nonlinear concentration threshold, does **not** prove the reduced linear K1 crossing is the exact nonlinear threshold, and does **not** test orbit escape/open-residence physics.

S3B xi_p=7.67e-6 is not required by the frozen decision because S3A is already below both suppression thresholds and its donor loss is at the transfer-scale numerical floor.
