# H1C terminal-window reporting correction

During preparation of the S4/S3A bridge, the H1C terminal-window implementation was re-audited. The frozen window is t/tau_p = 2.8--3.0 inclusive. Earlier v1.6 status/handoff prose accidentally used a strict numerical upper bound <=3.0 and therefore excluded the final snapshot at t/tau_p=3.000007.

Correct inclusive-window H1C medians (five snapshots) are:
- donor fractional loss: **0.0002034202513857**;
- q46--54 S0/S5 power ratio: **22.22202933059821**;
- |closure residual|/donor: **0.0351212050710667**.

The previously reported values 1.9410e-4, 24.5669 and 0.046257 came from four snapshots with the endpoint omitted. **The H1C PASS decision is unchanged under either calculation**, but v1.7 and all later manuscript/project artifacts use the correct inclusive-window values.
