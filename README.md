# LISA-Cosmology

LISA observation adapters for detector-independent cosmological stochastic gravitational-wave backgrounds.

## Scope

LISA-projected cosmological spectra, simulated stochastic observations, foreground composition interfaces and spectral diagnostics.

## Development status

Reference observable projection, nonnegative independent-component aggregation and gamma-distributed averaged periodogram sampling are implemented.

## Technology

Rust-first production on Linux; independent C++20 scientific and CUDA/ROCm backends where justified. Python is a reference, notebook/CLI interface or framework-specific adapter, not the sole production engine. PyO3 binds Rust and pybind11 binds C++; common versioned data contracts, parallel CPU and distributed Slurm/HTCondor task design are required from the start. No unconditional CUDA dependency or silent backend fallback.

Compose the native GW-Cosmology spectra and LISA-TDI kernels using versioned contracts; port projection/simulation orchestration to Rust while keeping Python scientific analysis and provenance.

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

## Development

```bash
python3 scripts/check_specification.py
python3 -m pip install -r requirements-test.txt -e ".[spectral]"
python3 -m unittest discover -s tests -v
```

- [Requirements](SPECIFICATIONS.md)
- [Architecture](ARCHITECTURE.md)
- [Development plan](DEV_PLAN.md)
- [Tasks](TODO.md)
- [Validation](docs/VALIDATION.md)
- [User workflows](docs/USER_EXPERIENCE.md)
- [Notebook interface](docs/NOTEBOOK_INTERFACE.md)

## Licence

GPL-3.0-only. See [LICENSE](LICENSE).

## Local phase-transition observation model

The optional spectral integration connects the pinned GW-Cosmology
double-break Omega spectrum to the LISA-TDI generation-specific
isotropic response via total one-sided strain PSD. It returns full
complex XYZ/AET theoretical covariance per epoch with the separate
latent model and geometry provenance. See [validation](docs/VALIDATION.md).
No stationary approximation across all orbital epochs or stochastic
observation claim is implied.

Production model evaluation and angular integration now default to the explicitly pinned Rust/PyO3 engines. Install on Linux with `python -m pip install -r requirements-native.txt -e ".[spectral]"`. Select `backend="reference"` explicitly for Python validation; missing native libraries cannot silently change the algorithm. The Python adapter still orchestrates provenance and retarded geometry preparation.
