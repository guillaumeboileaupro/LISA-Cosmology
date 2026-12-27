# Validation

The scientific requirements and interface design are defined. Model implementations and physical validation are planned.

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
