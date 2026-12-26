# Directed input transfers

~~~mermaid
flowchart LR
  LAW-000026["D6-01"] -->|response| LAW-000021["D5-01"]
  LAW-000026["D6-01"] -->|response| LAW-000022["D5-02"]
  LAW-000021["D5-01"] -->|shared| LAW-000022["D5-02"]
  LAW-000021["D5-01"] -->|limit| LAW-000022["D5-02"]
  LAW-000026["D6-01"] -->|response| LAW-000031["D7-01"]
  LAW-000026["D6-01"] -->|response| LAW-000032["D7-02"]
  LAW-000026["D6-01"] -->|response| LAW-000034["D7-04"]
  LAW-000026["D6-01"] -->|response| LAW-000035["D7-05"]
  LAW-000026["D6-01"] -->|response| LAW-000041["D9-01"]
  LAW-000026["D6-01"] -->|response| LAW-000042["D9-02"]
  LAW-000041["D9-01"] -->|reader| LAW-000042["D9-02"]
  LAW-000042["D9-02"] -->|analogy| LAW-000049["C4"]
  LAW-000046["C1"] -->|requires| LAW-000047["C2"]
  LAW-000047["C2"] -->|context| LAW-000048["C3"]
  LAW-000046["C1"] -->|requires| LAW-000049["C4"]
  LAW-000047["C2"] -->|requires| LAW-000049["C4"]
  LAW-000049["C4"] -->|requires| LAW-000050["C5"]
  LAW-000031["D7-01"] -->|analogy| LAW-000035["D7-05"]
  LAW-000032["D7-02"] -->|shared| LAW-000034["D7-04"]
  LAW-000010["D2-05"] -->|requires| LAW-000051["P188"]
  LAW-000024["D5-04"] -->|requires| LAW-000051["P188"]
  LAW-000029["D6-04"] -->|shared| LAW-000003["D1-03"]
  LAW-000003["D1-03"] -->|context| LAW-000051["P188"]
  LAW-000021["D5-01"] -->|conditional| LAW-000031["D7-01"]
~~~

| From | To | Type | Domain gate |
|---|---|---|---|
| [D6-01](LAW-000026.md) | [D5-01](LAW-000021.md) | response | Recoiling point nuclei, fp and the separate deuteron response |
| [D6-01](LAW-000026.md) | [D5-02](LAW-000022.md) | response | Same local proton at fixed alpha |
| [D5-01](LAW-000021.md) | [D5-02](LAW-000022.md) | shared | Same fitted isotope energies cannot certify a radius |
| [D5-01](LAW-000021.md) | [D5-02](LAW-000022.md) | limit | Point Coulomb product only at matched mass reader |
| [D6-01](LAW-000026.md) | [D7-01](LAW-000031.md) | response | Fixed proton-normalized mass per baryon and independent composition |
| [D6-01](LAW-000026.md) | [D7-02](LAW-000032.md) | response | Burn coefficient and power history fixed |
| [D6-01](LAW-000026.md) | [D7-04](LAW-000034.md) | response | Pure ionization convention is an extra input |
| [D6-01](LAW-000026.md) | [D7-05](LAW-000035.md) | response | Additional EOS derivative required |
| [D6-01](LAW-000026.md) | [D9-01](LAW-000041.md) | response | Atomic share replaces fp when binding matters |
| [D6-01](LAW-000026.md) | [D9-02](LAW-000042.md) | response | Stiffness held in electronic units |
| [D9-01](LAW-000041.md) | [D9-02](LAW-000042.md) | reader | Positive mass density is one input to longitudinal propagation |
| [D9-02](LAW-000042.md) | [C4](LAW-000049.md) | analogy | Different thermal path and no solid shear mode in a simple gas |
| [C1](LAW-000046.md) | [C2](LAW-000047.md) | requires | Relative normal flux transports absolute velocity |
| [C2](LAW-000047.md) | [C3](LAW-000048.md) | context | Stress divergence leaves material closure unspecified |
| [C1](LAW-000046.md) | [C4](LAW-000049.md) | requires | Source-free linearization |
| [C2](LAW-000047.md) | [C4](LAW-000049.md) | requires | Smooth isotropic pressure path |
| [C4](LAW-000049.md) | [C5](LAW-000050.md) | requires | One comoving nondispersive branch |
| [D7-01](LAW-000031.md) | [D7-05](LAW-000035.md) | analogy | Shared gravitational scale and different pressure laws |
| [D7-02](LAW-000032.md) | [D7-04](LAW-000034.md) | shared | The same Thomson opacity limits an independent contrast |
| [D2-05](LAW-000010.md) | [P188](LAW-000051.md) | requires | Matched material and source gain |
| [D5-04](LAW-000024.md) | [P188](LAW-000051.md) | requires | Gain requires a calibrated alternative clock calibration |
| [D6-04](LAW-000029.md) | [D1-03](LAW-000003.md) | shared | Same positive stopped muon is a reference |
| [D1-03](LAW-000003.md) | [P188](LAW-000051.md) | context | Common proper time needed before transferring weights |
| [D5-01](LAW-000021.md) | [D7-01](LAW-000031.md) | conditional | Gravity direction survives the proposed elimination in R589 |
