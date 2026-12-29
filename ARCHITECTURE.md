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

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Compose the native GW-Cosmology spectra and LISA-TDI kernels using versioned contracts; port projection/simulation orchestration to Rust while keeping Python scientific analysis and provenance.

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


## Shared physical constants

Consume [GW-Constants](https://github.com/guillaumeboileaupro/GW-Constants) at a pinned compatible catalog version when physical or detector reference values are needed. Do not introduce local duplicates. Keep explicit model parameters, actual orbits, and historical reproduction fixtures distinct from the universal catalog.

Native default: `phase_transition_spectrum` and `project_local_isotropic_background` invoke the versioned GW-Cosmology and LISA-TDI Rust/PyO3 kernels, with explicit worker count. `backend="reference"` selects independent Python numerical references. Provenance and coordinate metadata remain explicit; no silent fallback. The retarded geometry is currently prepared by the LISA-TDI Python reference layer.
