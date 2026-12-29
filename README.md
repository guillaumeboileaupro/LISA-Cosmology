# LISA-Cosmology

LISA observation adapters for detector-independent cosmological stochastic gravitational-wave backgrounds.

## Scope

LISA-projected cosmological spectra, simulated stochastic observations, foreground composition interfaces and spectral diagnostics.

## Development status

Reference observable projection, nonnegative independent-component aggregation and gamma-distributed averaged periodogram sampling are implemented.

## Technology

Python; optional Rust and C++ numerical kernels. Linux is the target platform. Releases are distributed through GitHub Releases and applicable Python and Conda package channels.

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
