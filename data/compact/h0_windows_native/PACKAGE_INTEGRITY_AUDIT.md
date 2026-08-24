# H0 source package integrity audit

Source archive SHA-256:
`222c1726589a556ecb8acb9cf67024ce8235384f4b0c2027393250c5184ed926`

## Result

- ZIP readable: **PASS**
- Total files extracted: **128**
- H0 S5 SDF: **41/41**
- H0 S0 SDF: **41/41**
- Per-run SDF SHA-256 lists: **PASS, 41/41 + 41/41**
- `BUILD_GATE_PASS.txt`: present
- `PAIR_RUN_COMPLETE.txt`: present
- Official Landau gate evidence: present, 15 SDF
- Original top-level manifest hash values: **127/127 match actual archived file content**
- Original top-level manifest path strings: **BUG — first path character is missing**
- Corrected manifest generated in this checkpoint: `CORRECTED_SOURCE_MANIFEST_SHA256.txt`

The manifest path bug is a packaging-metadata defect only. It does not alter the files or their recorded SHA-256 values. The cause is consistent with a PowerShell path-substring offset error in the Windows result packager. Future runner packaging must fix this before another formal result archive.

## Runtime warnings

Both production cases returned code 0 and generated all scheduled outputs. `IEEE_INVALID_FLAG` appears after `Final runtime`, consistent with the previously observed EPOCH exit-time flag pattern. It is retained as a warning with unresolved origin and is not used as evidence of physical failure.

The run log also contains `NaN (pre-load balance)` before particle loading. This is a load-balancing diagnostic before population, not a NaN in the evolved physical fields. No evolved-output NaN was detected by the energy/spectrum reader.
