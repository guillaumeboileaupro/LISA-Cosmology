# SPDX-License-Identifier: GPL-3.0-only
"""Deterministic component-separated LISA fixture with machine-readable evidence.

    python -m lisa_cosmology.observation_evidence OUTPUT_DIRECTORY [--seed SEED] [--backend reference]

A synthetic numerical fixture for notebooks. Arms, foreground and noise are
assumed; each epoch uses frozen arms. It is not a forecast or a mission
simulation.
"""
import argparse
import hashlib
from importlib.metadata import PackageNotFoundError, version
import json
from math import sqrt
from pathlib import Path
import platform

import numpy as np

from gw_core.contracts import FrequencyAxis, SampleAxis
from gw_core.periodogram import Observable
from gw_core.spectral_matrix import SpectralMatrix
from gw_core.spectral_provenance import SpectralProvenance, SpectralRecord, SpectrumKind
from gw_core.stochastic import GaussianSpectrumSampler
from lisa_tdi.channel_basis import xyz_to_aet
from lisa_tdi.ephemeris import GeometricDelays, HermiteOrbit
from lisa_tdi.sky_response import gauss_legendre_sky

from .local_background import (GeometryProvenance, TOTAL_STRAIN_CALIBRATION,
                               project_local_isotropic_background)
from .observations import independent_component_psd
from .phase_transition import PhaseTransitionParameters, phase_transition_spectrum

SCHEMA = "lisa-cosmology/observation-evidence/1"
COMPONENTS = ("signal", "foreground", "noise")
CHANNELS = ("A", "E", "T")
AXIS = SampleAxis(.1, 256)
BAND_HZ = (1e-3, .03)  # excludes DC and Nyquist
EPOCHS_S = (0., 5e6, 1e7)
GENERATION, SKY_NODES, FINE_SKY_NODES = 2, (12, 24), (16, 32)
REALIZATIONS = 64
# Synthetic spacecraft with linear motion: unequal arms that slowly change.
POSITIONS_LIGHT_S = ((0., 0., 0.), (8.3, 0., 0.), (4., 7.4, 0.))
VELOCITIES_M_S = ((0., 0., 0.), (20., 0., 0.), (-8., -15., 0.))
SPEED_OF_LIGHT_M_S = 299792458.
SIGNAL = PhaseTransitionParameters(.003, 1e-10, .3, 1., 2.2e-18)
FOREGROUND_PSD_3MHZ, FOREGROUND_SLOPE = 2e-39, -7/3     # total strain, Hz^-1
NOISE_PSD_10MHZ, NOISE_SLOPE, NOISE_COHERENCE = 3e-41, 4., -.3+.1j
# Acceptance limits, chosen before evaluation: those of the native parity
# tests, the leading-order error of the long-wavelength limit, and five
# standard errors for sampled statistics.
SPECTRUM, COVARIANCE, ROUNDOFF, LONG_WAVELENGTH, STANDARD_ERRORS = 2e-12, 2e-10, 1e-12, 1e-4, 5.


def _geometry(positions_light_s, velocities_m_s):
    """Exact linear orbits and their hashed definition."""
    t = np.array([-1e6, 4e6, 7e6, 1.2e7])
    orbits = []
    for x, v in zip(np.array(positions_light_s)*SPEED_OF_LIGHT_M_S, np.array(velocities_m_s)):
        orbits.append(HermiteOrbit(t, x+t[:, None]*v, np.broadcast_to(v, (4, 3)).copy()))
    digest = hashlib.sha256(json.dumps([positions_light_s, velocities_m_s]).encode()).hexdigest()
    return GeometricDelays(tuple(orbits)), GeometryProvenance(
        "synthetic-linear-triangle", "synthetic-cartesian", "synthetic-origin",
        "synthetic-uniform", "synthetic-epoch", (digest,))


def _strain(axis, psd, source_id):
    f = axis.frequencies_hz
    spectrum = SpectralMatrix(axis, ("total_strain",), "strain", np.asarray(psd)[:, None, None])
    digest = hashlib.sha256(np.asarray(psd, dtype="<f8").tobytes()).hexdigest()
    return SpectralRecord(spectrum, SpectralProvenance(
        SpectrumKind.MODEL, Observable.STRAIN, (f[0], f[-1]), TOTAL_STRAIN_CALIBRATION,
        source_id, (digest,)))


def _noise(axis):
    """Assumed XYZ noise with equal autos and one complex coherence."""
    f = np.array(axis.frequencies_hz)
    c = NOISE_COHERENCE
    shape = np.array([[1, c, c.conjugate()], [c.conjugate(), 1, c], [c, c.conjugate(), 1]])
    return xyz_to_aet(SpectralMatrix(axis, ("X", "Y", "Z"), "fractional_frequency",
                                     NOISE_PSD_10MHZ*((f/.01)**NOISE_SLOPE)[:, None, None]*shape))


def _scaled(values, reference):
    scale = np.max(np.abs(reference), axis=(-2, -1), keepdims=True)
    return float(np.max(np.abs(values-reference)/scale))


def _whitened_errors(mean, model, count):
    """Whitened mean periodogram minus identity, in standard errors."""
    scale = np.sqrt(np.einsum("fii->fi", model).real)
    norm = scale[:, :, None]*scale[:, None, :]
    lower = np.linalg.cholesky(model/norm)
    half = np.linalg.solve(lower, mean/norm)
    white = np.linalg.solve(lower, half.conj().swapaxes(1, 2)).mean(axis=0)
    return float(np.max(np.abs(white-np.eye(len(CHANNELS))))*sqrt(count*len(model)))


def _cross_errors(mean, first, second, count):
    """Whitened cross spectrum of two independent components, in standard errors."""
    def factor(model):
        scale = np.sqrt(np.einsum("fii->fi", model).real)
        return np.linalg.cholesky(model/(scale[:, :, None]*scale[:, None, :]))*scale[:, :, None]
    half = np.linalg.solve(factor(first), mean)
    white = np.linalg.solve(factor(second), half.conj().swapaxes(1, 2)).mean(axis=0)
    return float(np.max(np.abs(white))*sqrt(count*len(mean)))


def _periodogram(samples):
    """One-sided X X^H per Hz; the modeled band excludes DC and Nyquist."""
    x = np.fft.rfft(samples, axis=0)
    return 2*x[:, :, None]*x[:, None, :].conj()/(AXIS.sample_rate_hz*AXIS.sample_count)


def _long_wavelength_error(sky, backend):
    """Equal static arms at x = 2 pi f L/c = 0.002: R_AA = R_EE = 288/5 x^6."""
    x, light_time = .002, 8.
    geometry, meta = _geometry(((0., 0., 0.), (light_time, 0., 0.),
                                (light_time/2, light_time*sqrt(3)/2, 0.)), ((0., 0., 0.),)*3)
    axis = FrequencyAxis((x/(2*np.pi*light_time),))
    response = project_local_isotropic_background(
        _strain(axis, [1.], "unit-strain"), [0.], geometry=geometry, geometry_provenance=meta,
        sky=sky, generation=2, backend=backend).spectra[0].spectrum.values[0]
    return float(np.max(np.abs(np.diagonal(response)[:2].real/(288/5*x**6)-1)))


def _version(name):
    try:
        return version(name)
    except PackageNotFoundError:
        return "not installed"


def build(seed: int, backend: str = "rust"):
    """Return (arrays by file name, model provenance, evidence dictionary)."""
    if type(seed) is not int or not 0 <= seed < 2**53:
        raise ValueError("nonnegative integer seed below 2^53 required")
    if backend not in ("rust", "reference"):
        raise ValueError("backend must be rust or reference")
    grid = np.fft.rfftfreq(AXIS.sample_count, 1/AXIS.sample_rate_hz)
    inside = (grid >= BAND_HZ[0]) & (grid <= BAND_HZ[1])
    f = grid[inside]
    axis = FrequencyAxis(tuple(f.tolist()))
    geometry, meta = _geometry(POSITIONS_LIGHT_S, VELOCITIES_M_S)
    sky = gauss_legendre_sky(*SKY_NODES)

    def project(strain, engine=backend, nodes=sky):
        result = project_local_isotropic_background(
            strain, EPOCHS_S, geometry=geometry, geometry_provenance=meta, sky=nodes,
            generation=GENERATION, backend=engine)
        return result, np.array([r.spectrum.values for r in result.spectra])

    signal = phase_transition_spectrum(axis, SIGNAL, backend=backend)
    signal_psd = signal.strain.spectrum.values[:, 0, 0].real
    foreground = _strain(axis, FOREGROUND_PSD_3MHZ*(f/.003)**FOREGROUND_SLOPE,
                         "assumed-isotropic-power-law")
    foreground_psd = foreground.spectrum.values[:, 0, 0].real
    projected, signal_csd = project(signal.strain)
    foreground_csd = project(foreground)[1]
    noise_csd = np.broadcast_to(_noise(axis).values, signal_csd.shape)
    components = np.stack((signal_csd, foreground_csd, noise_csd))  # component, epoch, f, i, j
    total = components.sum(axis=0)

    joint = project(_strain(axis, signal_psd+foreground_psd, "signal-plus-foreground"))[1]
    autos = np.array([[independent_component_psd(
        [components[c, e, :, i, i].real.tolist() for c in range(len(COMPONENTS))])
        for i in range(len(CHANNELS))] for e in range(len(EPOCHS_S))])
    checks = {
        "component_linearity_error": (_scaled(signal_csd+foreground_csd, joint), ROUNDOFF),
        "component_auto_sum_error": (float(np.max(np.abs(
            autos/np.einsum("efii->eif", total).real-1))), ROUNDOFF),
        "angular_convergence_error": (_scaled(
            signal_csd, project(signal.strain, nodes=gauss_legendre_sky(*FINE_SKY_NODES))[1]), COVARIANCE),
        "long_wavelength_error": (_long_wavelength_error(sky, backend), LONG_WAVELENGTH),
    }
    if backend == "rust":
        reference = phase_transition_spectrum(axis, SIGNAL, backend="reference")
        checks["native_spectrum_error"] = (float(np.max(np.abs(
            signal_psd/reference.strain.spectrum.values[:, 0, 0].real-1))), SPECTRUM)
        checks["native_covariance_error"] = (
            _scaled(signal_csd, project(signal.strain, "reference")[1]), COVARIANCE)

    # Independent component records for every epoch and realization.
    full = FrequencyAxis(tuple(grid.tolist()))

    def sampler(values):
        embedded = np.zeros((len(grid), 3, 3), complex)
        embedded[inside] = values
        return GaussianSpectrumSampler(
            SpectralMatrix(full, CHANNELS, "fractional_frequency", embedded), AXIS)

    samplers = [[sampler(components[c, e]) for e in range(len(EPOCHS_S))]
                for c in range(len(COMPONENTS))]
    mean = np.zeros_like(total)
    pairs = np.zeros((len(COMPONENTS), len(COMPONENTS), *total.shape), complex)
    sampled_closure = 0.
    component_autos = np.zeros((len(COMPONENTS), len(EPOCHS_S), len(f), 3))
    first = np.zeros((len(COMPONENTS), len(EPOCHS_S), AXIS.sample_count, 3))
    for e in range(len(EPOCHS_S)):
        for k in range(REALIZATIONS):
            records = []
            for c in range(len(COMPONENTS)):
                stream = np.random.SeedSequence(seed, spawn_key=(c, e, k))
                records.append(samplers[c][e].draw_time_series(
                    np.random.Generator(np.random.PCG64(stream))))
                component_autos[c, e] += np.einsum(
                    "fii->fi", _periodogram(records[c])[inside]).real/REALIZATIONS
            if k == 0:
                first[:, e] = records
            observed = sum(records)
            # The stored sum must give back the last component in the time domain.
            remainder = observed-records[0]-records[1]
            sampled_closure = max(sampled_closure, float(
                np.max(np.abs(remainder-records[2]))/np.max(np.abs(observed))))
            mean[e] += _periodogram(observed)[inside]/REALIZATIONS
            transforms = [np.fft.rfft(x, axis=0)[inside] for x in records]
            for a, x in enumerate(transforms):
                for b, y in enumerate(transforms):
                    pairs[a, b, e] += 2*x[:, :, None]*y[:, None, :].conj()/(
                        AXIS.sample_rate_hz*AXIS.sample_count*REALIZATIONS)
    ratio = component_autos/np.einsum("cefii->cefi", components).real
    for c, name in enumerate(COMPONENTS):
        checks[f"measured_{name}_autos_max_standard_errors"] = (float(np.max(np.abs(
            ratio[c].mean(axis=1)-1))*sqrt(REALIZATIONS*len(f))), STANDARD_ERRORS)
    # Estimated spectra close only if the cross terms between components are kept.
    checks["time_domain_closure_error"] = (sampled_closure, ROUNDOFF)
    checks["estimated_csd_closure_error"] = (_scaled(pairs.sum(axis=(0, 1)), mean), ROUNDOFF)
    checks["single_component_csd_max_standard_errors"] = (
        max(_whitened_errors(pairs[c, c, e], components[c, e], REALIZATIONS)
            for c in range(len(COMPONENTS)) for e in range(len(EPOCHS_S))), STANDARD_ERRORS)
    checks["component_cross_max_standard_errors"] = (
        max(_cross_errors(pairs[a, b, e], components[a, e], components[b, e], REALIZATIONS)
            for a in range(len(COMPONENTS)) for b in range(a) for e in range(len(EPOCHS_S))),
        STANDARD_ERRORS)
    without_cross = np.einsum("aaefij->efij", pairs)
    checks["measured_total_max_standard_errors"] = (
        max(_whitened_errors(mean[e], total[e], REALIZATIONS) for e in range(len(EPOCHS_S))),
        STANDARD_ERRORS)

    config = {"seed": seed, "rng": "PCG64/SeedSequence spawn_key=(component, epoch, realization)",
              "realizations": REALIZATIONS, "backend": backend, "components": list(COMPONENTS),
              "channels": list(CHANNELS), "tdi_generation": GENERATION,
              "sample_rate_hz": AXIS.sample_rate_hz, "sample_count": AXIS.sample_count,
              "band_hz": list(BAND_HZ), "epochs_s": list(EPOCHS_S),
              "sky_nodes": list(SKY_NODES), "fine_sky_nodes": list(FINE_SKY_NODES),
              "positions_light_s": [list(x) for x in POSITIONS_LIGHT_S],
              "velocities_m_s": [list(x) for x in VELOCITIES_M_S],
              "signal_model": json.loads(signal.manifest_json)["model"],
              "signal_parameters": json.loads(signal.manifest_json)["parameters"],
              "foreground_total_strain_psd_3mhz_per_hz": FOREGROUND_PSD_3MHZ,
              "foreground_slope": FOREGROUND_SLOPE, "noise_xyz_psd_10mhz_per_hz": NOISE_PSD_10MHZ,
              "noise_slope": NOISE_SLOPE,
              "noise_coherence": [NOISE_COHERENCE.real, NOISE_COHERENCE.imag]}
    evidence = {
        "schema": SCHEMA, "qualification": "numerical fixture", "configuration": config,
        "configuration_sha256": hashlib.sha256(
            json.dumps(config, sort_keys=True).encode()).hexdigest(),
        "environment": {**{name: _version(name) for name in (
            "lisa-cosmology", "gw-core", "gw-cosmology", "gw-cosmology-native", "lisa-tdi",
            "lisa-tdi-native", "gw-constants")},
            "numpy": np.__version__, "python": platform.python_version(),
            "machine": platform.machine()},
        "provenance": {"signal_strain": json.loads(signal.strain.provenance.to_json()),
                       "foreground_strain": json.loads(foreground.provenance.to_json()),
                       "signal_projection": json.loads(projected.spectra[0].provenance.to_json())},
        "checks": {name: {"value": value, "limit": limit, "passed": bool(value <= limit)}
                   for name, (value, limit) in checks.items()},
        "measurements": {"in_band_mean_square_fractional_frequency": {
            name: (np.einsum("efii->e", components[c]).real
                   * AXIS.sample_rate_hz/AXIS.sample_count).tolist()
            for c, name in enumerate(COMPONENTS)},
            "estimated_csd_error_without_cross_terms": _scaled(without_cross, mean)},
    }
    evidence["passed"] = all(c["passed"] for c in evidence["checks"].values())
    arrays = {
        "spectra.npz": {
            "frequency_hz": f, "epochs_s": np.array(EPOCHS_S), "signal_omega": np.array(signal.omega),
            "signal_strain_psd": signal_psd, "foreground_strain_psd": foreground_psd,
            **{f"{name}_csd": components[c] for c, name in enumerate(COMPONENTS)},
            "measured_mean_csd": mean, "measured_component_pairs_csd": pairs},
        "samples.npz": {name: first[c] for c, name in enumerate(COMPONENTS)},
    }
    return arrays, evidence


def write(directory: Path, seed: int, backend: str = "rust") -> dict:
    """Write into a new directory; an existing one is never modified."""
    arrays, evidence = build(seed, backend)
    directory = Path(directory)
    directory.mkdir(parents=True)
    evidence["files_sha256"] = {}
    for name, items in arrays.items():
        np.savez(directory/name, **items)
        evidence["files_sha256"][name] = hashlib.sha256((directory/name).read_bytes()).hexdigest()
    (directory/"evidence.json").write_text(
        json.dumps(evidence, indent=2, sort_keys=True, allow_nan=False)+"\n", encoding="ascii")
    return evidence


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Write a synthetic component-separated LISA fixture.")
    parser.add_argument("directory", type=Path)
    parser.add_argument("--seed", type=int, default=20270101)
    parser.add_argument("--backend", choices=("rust", "reference"), default="rust")
    args = parser.parse_args(argv)
    evidence = write(args.directory, args.seed, args.backend)
    print(json.dumps(evidence, indent=2, sort_keys=True))
    return 0 if evidence["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
