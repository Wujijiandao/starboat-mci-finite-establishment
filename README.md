# starboat-mci-finite-establishment

Reproducible linear-kinetic and EPOCH 1D3V workflows for finite-establishment accessibility and concentration-dependent nonlinear suppression of magnetoacoustic cyclotron modes driven by D-3He fusion-born protons.

## v1.9 scientific status

The repository is deliberately paper-focused. It separates portable/current manuscript workflows from the much larger internal Starboat historical archive.

The nonlinear evidence is **sequentially prospectively specified**:

- H1C `n_p/n_e=1e-3`: establishment detected.
- S4 `5e-5` and S3A `1e-5`: protocols frozen after H1C; establishment not detected.
- M1 `3e-4` and M2 `1e-4`: protocols frozen after S4/S3A; establishment not detected.

Among sampled concentrations, `1e-3` is the lowest tested detected point and `3e-4` the highest tested not-detected point. The sampled classification changes between them. A unique or universal nonlinear critical concentration is **not** inferred.

## Core result

`modal MCI existence != finite-establishment accessibility`

The linear layer recovers a known D-3He fusion-born-proton MCI positive-control class, tests resonance/harmonic structure and abundance continuation, and compares orbit-conditioned arbitrary-VDF modal searches with a reduced K1 establishment clock. The nonlinear layer tests the abundance implication directly with frozen donor-loss and magnetic-band observables rather than inferring nonlinear behaviour from linear growth alone.

## Repository scope

This public repository contains the manuscript-facing reproducibility core: current linear code, portable PIC analysis entry points, exact EPOCH decks, compact data, frozen protocols and evidence-boundary documentation. Historical P1 packaging/finalisation scripts with local-workspace assumptions are intentionally excluded from the public portable core; they remain preserved in the internal project master archive.

Read `docs/EVIDENCE_BOUNDARIES.md` and `docs/PROTOCOL_TIMELINE.md` before interpreting the results.
