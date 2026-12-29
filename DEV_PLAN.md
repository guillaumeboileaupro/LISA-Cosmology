# LISA-Cosmology - Development plan

## 1. LC-01 - Specify cosmological observation contracts

Define spectral quantities, detector projection conventions, cosmological parameter metadata and channel response.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 2. LC-02 - Implement LISA spectral projections

Compose validated cosmological spectra with response operators using documented normalization and physical assumptions.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 3. LC-03 - Develop stochastic observation simulations

Provide reproducible mixed signal and noise scenarios, with input model identities and explicit random seeds.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 4. LC-04 - Integrate foreground model interfaces

Compose optional astrophysical foreground models without embedding statistical separation algorithms in the detector adapter.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 5. LC-05 - Qualify projected spectra and covariance

Verify spectral normalization, channel consistency, limiting behavior, numerical accuracy and reference comparisons.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## 6. LC-06 - Package reproducible workflows

Deliver independent model configuration, simulation, visualization and result export examples.

**Deliverable:** implementation, documented interface, reproducible tests and validation evidence for this capability.

**Completion:** unit and integration checks pass; any applicable numerical accuracy and resource measurements are recorded.

## Release sequence

1. Qualify the initial interface and independent synthetic fixtures.
2. Implement the domain-specific functionality and compare against documented references.
3. Integrate compatible dependency releases with contract tests.
4. Qualify Linux distribution artifacts and document limitations.

## Implementation sequence and acceptance

Own observable-level projections of cosmological spectra and mixed background simulations. GW-Cosmology owns physical spectra; LISA-TDI owns instrument response.

Start with contracts and independently runnable synthetic fixtures. Implement model families in isolation; integrate only compatible interfaces. Run scientific reference comparisons separately from software checks.

| Checkpoint | Parent | Work | Acceptance evidence |
| --- | --- | --- | --- |
| LC-02.1 | LC-02 | Develop channel and frequency response projections | Map cosmological strain spectra into LISA observables with explicit conventions; check limiting frequencies and cross-channel covariance. |
| LC-03.1 | LC-03 | Build component-separated SGWB simulations | Generate cosmological-only, instrument-only, foreground-only and combined fixtures; keep individual components and test closure in time and frequency domains. |
| LC-04.1 | LC-04 | Integrate astrophysical foreground spectra | Accept Galactic and extragalactic DWD, EMRI and compact-binary model outputs with schema, uncertainty and normalization checks. |
| LC-05.1 | LC-05 | Compare stationary and segmented observations | Validate PSD/CSD conventions, orbital segmentation, cross terms and consistency of combined and per-segment spectra. |
| LC-06.1 | LC-06 | Provide reproducible background workflows | Expose model choice, parameter domain, response metadata, plots and machine-readable spectra via CLI and notebooks. |

Record the exact test command, input/model versions, expected quantities and tolerance rationale in the validation documentation. Mark a checkpoint complete only when its required evidence exists.

## Next cross-repository qualification gate

Execute the new domain-specific milestones listed in TODO.md in their
declared dependency order. Require numerical reference comparisons,
explicit observation/calibration/geometry metadata, and independent
simulation realizations before closing a parent milestone. Do not
treat the deterministic harmonic or illustrative correlated-noise
pilot as a qualified broadband astrophysical dataset.

LC-02.2 has a numerical local-response integration on shared ESA geometry. LC-02.3 qualifies native backend integration; LC-03.3 gates actual independent sky/strain stochastic realizations. Keep parent tasks open.
