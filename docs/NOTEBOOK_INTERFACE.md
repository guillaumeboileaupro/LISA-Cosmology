# Notebook interface

This page lists the LISA-Cosmology interfaces that scientific notebooks can use, the evidence available for them and what remains unqualified. Notebooks call these functions; they do not reimplement them.

## Installation

LISA-Cosmology has no published release. Pin a full commit SHA and record it with the notebook output:

```bash
git clone https://github.com/guillaumeboileaupro/LISA-Cosmology.git && cd LISA-Cosmology
git checkout <commit>
python -m pip install -r requirements-native.txt ".[spectral]"
```

`requirements-native.txt` pins GW-Core, GW-Cosmology, LISA-TDI and their native engines, and needs a Rust toolchain. `requirements-test.txt` installs the Python reference only. Rust is the default backend; `backend="reference"` selects Python explicitly. There is no silent fallback.

## Reproducible evidence

```bash
python -m lisa_cosmology.observation_evidence results/lisa-cosmology --seed 20270101
```

The command creates a new directory, prints the evidence and exits with status 1 if a check fails. It needs no network, about two seconds and 50 MB of memory. Without the native engines, add `--backend reference`; the two native comparisons are then absent.

| File | Content |
| --- | --- |
| `evidence.json` | Configuration, seed, software versions, model and geometry provenance, check values with limits, file digests; schema `lisa-cosmology/observation-evidence/1` |
| `spectra.npz` | `frequency_hz`, `epochs_s`, `signal_omega`, `signal_strain_psd`, `foreground_strain_psd`; `signal_csd`, `foreground_csd`, `noise_csd`, `measured_mean_csd` (epoch, frequency, channel, channel); `measured_component_pairs_csd` (component, component, epoch, frequency, channel, channel) |
| `samples.npz` | First realization of `signal`, `foreground` and `noise` (epoch, sample, channel) |

The three components are never merged in the files; their sum is the observation. Strain PSDs are total strain in Hz^-1. CSDs are fractional-frequency densities in Hz^-1 for A, E, T and second-generation TDI.

| Check | Limit | Meaning |
| --- | --- | --- |
| Long-wavelength limit | 1e-4 relative | For equal static arms, the A and E responses equal 288/5 (2 pi f L/c)^6 |
| Angular convergence | 2e-10 | Sky grids of 12 x 24 and 16 x 32 nodes agree |
| Native spectrum, native covariance | 2e-12, 2e-10 | Rust and Python agree for the model and the projected CSD |
| Component linearity | 1e-12 | Projecting the summed strain equals summing the projected components |
| Component auto sum | 1e-12 | Component auto spectra sum to the total auto spectra |
| Measured component autos | 5 standard errors | Each component record has its own expected power at every epoch; 64 realizations per epoch |
| Time-domain closure | 1e-12 | The observation minus two components gives back the third |
| Estimated CSD closure | 1e-12 | The nine component pairs, including cross terms, sum to the CSD of the observation |
| Single-component CSD | 5 standard errors | Each component alone reproduces its complex theoretical CSD |
| Component cross CSD | 5 standard errors | Cross spectra between different components are consistent with zero |
| Measured total | 5 standard errors | The periodogram of the summed records reproduces the complex total CSD at every epoch |

The sum of estimated component spectra is not the estimated total: without the cross terms the difference reaches about 30 % of the largest element with 64 realizations.

Matrix errors are relative to the largest element at each epoch and frequency. Every component, epoch and realization has its own random stream. Repeated runs in the same environment give identical files. Other NumPy, CPU or FFT versions can change the last digits, so compare values with tolerances and digests only within one environment.

## Supported interfaces

| Interface | Input | Output |
| --- | --- | --- |
| `phase_transition.phase_transition_spectrum` | Positive frequencies in Hz and `PhaseTransitionParameters` | Omega, total strain PSD record and hashed manifest |
| `local_background.project_local_isotropic_background` | Total strain record, epochs in s, LISA-TDI geometry with `GeometryProvenance`, sky nodes, TDI generation 1 or 2 | One theoretical CSD record per epoch, in XYZ or AET |
| `observations.project_strain_psd`, `independent_component_psd` | Nonnegative PSDs on matched bins | Projected PSD; sum of independent auto spectra |
| `observations.averaged_periodogram` | Mean PSD, number of independent averages, `random.Random` | Gamma-distributed averaged powers |

Conventions: spectra are one-sided per Hz with S_ij = E[X_i X_j*]. The strain PSD is summed over sky and both polarizations; apply no further factor. The phase-transition model rejects 0 Hz. Results are theoretical CSDs local to each epoch, not the spectrum of a moving-arm record. Invalid input raises `ValueError`; a missing native engine raises `ImportError`.

## Qualification status and blockers

The evidence level is **numerical fixture**. The spacecraft move on straight synthetic lines, arms are frozen within each epoch, the foreground is an assumed isotropic power law and the noise is an assumed smooth correlated spectrum. No detection, separation or forecast is supported. All content is generated under GPL-3.0-only; no external data are used. The pilot with ESA orbits needs separately licensed files and is not part of this command.

| Open item | Consequence for notebooks |
| --- | --- |
| LC-03.2, calibrated mixture | Replace the assumed noise with LISA-Noise drivers before any scientific mixture |
| LC-03.3, independent sky draws | Records are drawn from the channel CSD, not from sky maps or a moving response |
| LC-04.1, LC-04.2, foregrounds | No Galactic binary or EMRI spectrum, anisotropy, modulation or uncertainty is included |
| LC-05.1, LC-05.2, segmentation | Agreement between frozen epochs and moving arms is not established |
| LC-06.1, packaging | Pin commits; no wheel is published |
