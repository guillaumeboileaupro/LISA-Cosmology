# LISA-Cosmology - Architecture

## Responsibilities

LISA observation adapters for detector-independent cosmological stochastic gravitational-wave backgrounds.

LISA-projected cosmological spectra, simulated stochastic observations, foreground composition interfaces and spectral diagnostics.

## Component boundary

Own observable-level projections of cosmological spectra and mixed background simulations. GW-Cosmology owns physical spectra; LISA-TDI owns instrument response.

The implementation owns domain interfaces and scientific validation. Data formats may vary by workload but shared schema versions, units, axes and provenance remain explicit. Native implementations use stable data interfaces and are independently validated. Release dependencies are versioned only when compatible artifacts exist; the initial integration contracts do not imply that dependencies have already been released.

## Dependencies

| Repository | Integration role |
| --- | --- |
| [GW-Core](https://github.com/guillaumeboileaupro/GW-Core) | Planned required integration dependency |
| [GW-Cosmology](https://github.com/guillaumeboileaupro/GW-Cosmology) | Planned required integration dependency |
| [LISA-TDI](https://github.com/guillaumeboileaupro/LISA-TDI) | Planned required integration dependency |
| [LISA-Noise](https://github.com/guillaumeboileaupro/LISA-Noise) | Optional adapter or integration |
| [LISA-Source](https://github.com/guillaumeboileaupro/LISA-Source) | Optional adapter or integration |
| [DWDs](https://github.com/guillaumeboileaupro/DWDs) | Optional adapter or integration |
| [EMRIs](https://github.com/guillaumeboileaupro/EMRIs) | Optional adapter or integration |

```mermaid
flowchart TD
  USER[User workflow] --> API[Public interface]
  API --> IMPL[LISA-Cosmology implementation]
  IMPL --> OUT[LISA-Cosmology results and diagnostics]
  IMPL --> DEP0[GW-Core]
  IMPL --> DEP1[GW-Cosmology]
  IMPL --> DEP2[LISA-TDI]
  IMPL -. optional .-> OPT0[LISA-Noise]
  IMPL -. optional .-> OPT1[LISA-Source]
  IMPL -. optional .-> OPT2[DWDs]
  IMPL -. optional .-> OPT3[EMRIs]
```

## Execution

Python; optional Rust and C++ numerical kernels. CPU execution is the reference path when applicable. Accelerator and distributed execution are tested independently when implemented. Lightweight fixtures support independent development and avoid unnecessary runtime coupling.

## Versioning

- Independent semantic-versioned releases.
- Version constraints and schema compatibility tests before adding runtime dependencies.
- Native bindings are optional until their platform builds and numerical checks pass.
- No circular dependency between implementation packages.

## Local covariance interface

The Python reference adapter composes the GW-Cosmology physical
spectrum and LISA-TDI local response. GW-Core carries model covariance
and provenance. The native production path remains to be qualified;
do not reimplement detector or cosmological kernels in this adapter.
