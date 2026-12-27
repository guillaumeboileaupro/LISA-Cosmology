# Validation

Reference observable projection, nonnegative independent-component aggregation and gamma-distributed averaged periodogram sampling are implemented.

| Qualification | Evidence |
| --- | --- |
| Contract tests | Valid and invalid inputs, units, dimensions and schema compatibility. |
| Numerical checks | Explicit reference equations or calculations, independent fixtures and tolerances. |
| Integration | Versioned dependencies and reproducible end-to-end examples. |
| Performance | Input size, CPU/GPU model, wall time, peak memory, precision and scaling. |
| Release | Linux installation, artifact integrity and documented limitations. |

## Domain-specific checks

- LC-01: Define spectral quantities, detector projection conventions, cosmological parameter metadata and channel response.
- LC-02: Compose validated cosmological spectra with response operators using documented normalization and physical assumptions.
- LC-03: Provide reproducible mixed signal and noise scenarios, with input model identities and explicit random seeds.
- LC-04: Compose optional astrophysical foreground models without embedding statistical separation algorithms in the detector adapter.
- LC-05: Verify spectral normalization, channel consistency, limiting behavior, numerical accuracy and reference comparisons.
- LC-06: Deliver independent model configuration, simulation, visualization and result export examples.

Scientific results and performance targets are not established by documentation or contract tests alone.

## Spectral research reference

- LC-02.1 / LC-03.1: explicit supplied power response, closure of independent auto-PSDs, reproducibility and analytic Gamma mean/variance on 12,000 independent draws are tested.
- The Gamma model assumes independent proper complex coefficients and constant mean PSD in a bin. It is not a time series simulation or a full complex CSD model.
- Scientific contexts: [LISA spectral separation](https://doi.org/10.1103/PhysRevD.103.103529); [modulated DWD foreground](https://doi.org/10.1093/mnras/stab2575); [phase transitions](https://doi.org/10.1088/1475-7516/2023/02/056).
