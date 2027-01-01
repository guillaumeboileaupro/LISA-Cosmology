# LISA-Cosmology - Backlog

- [ ] **LC-01 - Specify cosmological observation contracts**: Define spectral quantities, detector projection conventions, cosmological parameter metadata and channel response.
- [ ] **LC-02 - Implement LISA spectral projections**: Compose validated cosmological spectra with response operators using documented normalization and physical assumptions.
- [ ] **LC-03 - Develop stochastic observation simulations**: Provide reproducible mixed signal and noise scenarios, with input model identities and explicit random seeds.
- [ ] **LC-04 - Integrate foreground model interfaces**: Compose optional astrophysical foreground models without embedding statistical separation algorithms in the detector adapter.
- [ ] **LC-05 - Qualify projected spectra and covariance**: Verify spectral normalization, channel consistency, limiting behavior, numerical accuracy and reference comparisons.
- [ ] **LC-06 - Package reproducible workflows**: Deliver independent model configuration, simulation, visualization and result export examples.

## Implementation checkpoints

Complete these checkpoints within their parent tasks; keep the parent open until its acceptance checks are satisfied.

- [ ] **LC-02.1 - Develop channel and frequency response projections**: Map cosmological strain spectra into LISA observables with explicit conventions; check limiting frequencies and cross-channel covariance.
- [x] **LC-03.1 - Build component-separated SGWB simulations**: Generate cosmological-only, instrument-only, foreground-only and combined fixtures; keep individual components and test closure in time and frequency domains.
- [ ] **LC-04.1 - Integrate astrophysical foreground spectra**: Accept Galactic and extragalactic DWD, EMRI and compact-binary model outputs with schema, uncertainty and normalization checks.
- [ ] **LC-05.1 - Compare stationary and segmented observations**: Validate PSD/CSD conventions, orbital segmentation, cross terms and consistency of combined and per-segment spectra.
- [ ] **LC-06.1 - Provide reproducible background workflows**: Expose model choice, parameter domain, response metadata, plots and machine-readable spectra via CLI and notebooks.

## Current spectral research implementation

- Reference observable projection, nonnegative independent-component aggregation and gamma-distributed averaged periodogram sampling are implemented. See [validation](docs/VALIDATION.md). Further acceptance criteria remain open.

## Observation and spectral qualification checkpoints

- [x] Compare the GW-Cosmology phase-transition total strain PSD projected into fractional-frequency XYZ/AET covariance; unit tests check DC and the low-frequency analytic limit without dividing by the response.
- [ ] Qualify separately noise-only, signal-only and foreground-only small realizations, followed by mixed samples and their measured periodograms and cross-spectra.

### Dependent observation milestones

- [x] **LC-02.2**: Consume LISA-TDI polarization-resolved generation-specific response only after independent simulator and sky quadrature qualification. Validate sky-averaged isotropic CSD with total strain/polarization convention, transfer-zero and long-wavelength behavior; never invert a nominal null response.
- [ ] **LC-03.2**: Generate a calibrated broadband isotropic GW-only observation and independent LISA-Noise drivers before adding DWD and EMRI components. Preserve latent strain spectra and projected fractional-frequency spectra separately; verify finite-record cross terms and ensemble CSD.
- [ ] **LC-04.2**: Ingest Galactic/extragalactic DWD and unresolved EMRI foregrounds with population weights, sky/time modulation, subtraction convention and uncertainty. Require separate physical spectra and detector response versions.
- [ ] **LC-05.2**: Test orbital segmentation convergence and moving-arm versus frozen local covariance; use GW-Core metadata to distinguish modeled covariance, single periodogram and empirical averages before supplying LISA-Classical.


### LC-02.2 implementation evidence and next gate

- [x] Consume the pinned GW-Cosmology double-break model with its total one-sided strain convention, retaining Omega, strain, parameter/grid manifest and model identity.
- [x] Project on four CReMA 2.0 epochs, 16 bins over 0.1-100 mHz, with full complex AET covariance and geometry metadata. Quadrature refinement max relative difference 3.05e-13; maximum imaginary cross term relative to strongest matrix entry 1.94e-2. See [validation](docs/VALIDATION.md).
- [ ] **LC-02.3**: Qualify native production kernels and shared constants according to the agreed Rust-first architecture; keep Python as the reference/interface, not the sole production implementation.
- [ ] **LC-03.3**: Implement and validate physically normalized independent sky Fourier draws in LISA-TDI; preserve realization identity and separate latent sky/strain from the observed segment covariance before introducing foregrounds.

## Native-first architecture correction

- [ ] **Native production gate**: Compose the native GW-Cosmology spectra and LISA-TDI kernels using versioned contracts; port projection/simulation orchestration to Rust while keeping Python scientific analysis and provenance. Record owned native API, shared data schema, independent scientific parity, Linux build, parallel CPU and bounded-memory measurements. Qualify CUDA/ROCm and distributed execution by workload; do not close this gate on documentation or Python-only tests.
- [ ] **Constants and configuration gate**: Audit all physical literals and consume versioned GW-Constants where applicable; retain explicit configuration, reference fixtures and historical parameter sets; test unit and binary64 parity.

- [ ] Native integration gate: Rust-default phase-transition spectrum and angular covariance connected to pinned engines. Verify end-to-end parity in CI, then run CReMA native pilot, measure process RSS and wall time, and port remaining geometry/observation orchestration. Do not mark the entire native production gate done.
