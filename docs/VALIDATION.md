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

## Local physical model projection

The optional spectral integration uses immutable Git commits in
requirements-test.txt. Tests cover total one-sided strain convention,
model peak and independent Omega-to-strain relation, exact manifest hash,
observable/normalization rejection, analytic equilateral low-frequency
limit, DC, AET/XYZ equivalence, and source/geometry metadata. The
phase-transition model is the double-break reference in GW-Cosmology,
not a new microphysics model.

Run `python -m pip install -r requirements-test.txt -e ".[spectral]"`
and `python -m unittest discover -s tests -v` (8 tests).
Run `OPENBLAS_NUM_THREADS=1 python scripts/local_background_pilot.py /path/to/esa-orbits --backend reference`
with the same three SHA-256-pinned ESA OEM files as LISA-TDI's directional
pilot. 4 epochs (0,91,182,273 days), 16 frequencies (0.1-100 mHz), TDI-2,
12x24 and 24x48 quadrature. Illustrative parameters: peak 3 mHz,
Omega_peak=1e-10, break ratio 0.3, intermediate slope 1,
H0=2.2e-18 s^-1 (not a fit or an inferred cosmology).
The maximum relative complex covariance refinement difference was
3.05e-13; the maximum imaginary off-diagonal entry / largest matrix
entry was 1.94e-2. Runtime 0.75 s; peak RSS 29,604 KiB.
Local model only; neither an actual observed GW background nor a
nonstationary realization. Input model and geometry remain separate.
The pilot reports all complex cross-spectra and model provenance as JSON.

Native path: install `requirements-native.txt` and run the same pilot with `--backend rust --workers 4`. The native CI compares an end-to-end synthetic phase-transition spectrum and local covariance to the explicitly independent reference backend. The native CReMA pilot has not yet been executed; previous measured CReMA figures describe the Python reference.

## Component-separated simulations (LC-03.1)

`python -m lisa_cosmology.observation_evidence` generates cosmological-only, foreground-only and instrument-only records and their sum, at three epochs. It checks closure of the records, closure of the estimated CSD with cross terms, the complex CSD of each component and the independence of components. All checks passed for 41 seeds. Components that share random numbers are detected by a test. Limits: frozen arms within each epoch, assumed foreground and noise spectra, Gaussian data.
