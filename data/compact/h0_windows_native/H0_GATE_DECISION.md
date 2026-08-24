# Starboat Official EPOCH H0 matched-pair decision

Date: 2026-08-22

## Frozen execution state

- Platform: Windows 11 native + portable MSYS2/UCRT64 + Microsoft MPI
- EPOCH: Official v4.20.1 with audited Windows build-only compatibility patches
- MPI ranks: 4
- H0 S5: **COMPLETE**, return code 0, 41/41 SDF
- H0 S0: **COMPLETE**, return code 0, 41/41 SDF
- Matched pair: **COMPLETE**

## Terminal values at ~2 tau_p

- fast-proton delta energy: **-0.715801 J**
- donor loss `-Delta E_p`: **+0.715801 J**
- matched D+He3 excess, S0-S5: **-0.658767 J**
- matched electron excess, S0-S5: **+0.246044 J**
- matched field-energy excess, S0-S5: **+0.492317 J**
- matched total-energy residual, S0-S5: **-0.636207 J**
- q=32 magnetic power ratio S0/S5: **5.00646**
- global total-energy residual / initial particle energy:
  - S0: **0.135646%**
  - S5: **0.535522%**

## Spectral evidence

The pre-specified q=32 endpoint separates from S5, but q=32 log-amplitude growth fits are window-sensitive and have low R^2. Therefore **stable pre-specified q=32 growth is NOT PASSED**.

A post-hoc diagnostic of the q=46--54 band gives:

- terminal S0/S5 band-power ratio: **6.6220**
- S0 fit over 0.5--2 tau_p: `gamma/Omega_p = 0.10112`, `R^2 = 0.784`
- S5 fit over the same interval: `gamma/Omega_p = 0.01058`, `R^2 = 0.0327`

This is a strong **exploratory spectral candidate**, but the band was selected after inspecting H0 and therefore is not promoted to confirmatory evidence. Frequency/polarization attribution is also not yet frozen.

## Donor evidence

The fast-proton energy decreases monotonically throughout the run and the loss accelerates at late time. This is stronger than the short-box diagnostics and is recorded as:

**fast-proton donor net loss: HAVE**

However, donor loss alone is not donor-to-target closure.

## Energy-transfer gate

At the endpoint, D+He3 gains less energy in S0 than in matched S5. The matched total-energy residual (-0.636 J) is of the same order as the donor loss (+0.716 J). Thus transfer-scale energy closure is not adequate even though global energy residuals are below 1%.

Therefore:

**target D/He3 gain above S5: NOT PASSED**

**transfer-scale energy closure: NOT PASSED**

# Final H0 gate

**H0 execution: COMPLETE**

**S0 positive-control gate: NOT PASSED**

**usable nonlinear donor-to-target transfer closure: DO NOT HAVE**

**S4/S3: NOT RUN**

This is not evidence that published proton-driven MCI is absent. H0 instead shows that increasing box/horizon reveals a fast-proton-associated magnetic spectral emergence and monotonic donor loss, while species-resolved transfer remains below the numerical-partition/closure standard required by the preregistered gate.
