# SPDX-License-Identifier: GPL-3.0-only
"""Adapter for the detector-independent GW-Cosmology double-break model."""
from dataclasses import asdict, dataclass
import hashlib
import json

import numpy as np

from gw_core.contracts import FrequencyAxis
from gw_core.periodogram import Observable
from gw_core.spectral_matrix import SpectralMatrix
from gw_core.spectral_provenance import SpectralProvenance, SpectralRecord, SpectrumKind
from gw_cosmology.spectra import omega_to_strain_psd, phase_transition_omega
from .local_background import TOTAL_STRAIN_CALIBRATION


@dataclass(frozen=True)
class PhaseTransitionParameters:
    peak_hz: float
    omega_peak: float
    break_ratio: float
    intermediate_slope: float
    hubble_s_inv: float


@dataclass(frozen=True)
class PhaseTransitionSpectrum:
    parameters: PhaseTransitionParameters
    omega: tuple[float, ...]
    strain: SpectralRecord
    manifest_json: str
    backend: str
    workers: int


def phase_transition_spectrum(axis: FrequencyAxis,
                              parameters: PhaseTransitionParameters, *, backend="rust",
                              workers=1) -> PhaseTransitionSpectrum:
    """Evaluate the named GW-Cosmology model, preserve Omega and total strain.

    Frequencies must be strictly positive; no implicit DC extrapolation.
    A canonical manifest hashes the input parameterization and exact grid.
    The implementation version is pinned by the integration requirements.
    """
    if (not isinstance(axis,FrequencyAxis) or not isinstance(parameters,PhaseTransitionParameters)
            or backend not in ("rust","reference") or type(workers) is not int
            or not 1<=workers<=256 or (backend=="reference" and workers!=1)):
        raise ValueError("explicit frequency axis and phase-transition parameters required")
    f=tuple(float(x) for x in axis.frequencies_hz)
    if f[0] <= 0:
        raise ValueError("phase-transition spectrum requires positive frequencies")
    p=parameters
    if backend=="rust":
        from gw_cosmology_native import phase_transition_spectrum as native_spectrum
        pairs=native_spectrum(list(f),p.peak_hz,p.omega_peak,p.break_ratio,
                              p.intermediate_slope,p.hubble_s_inv,workers)
        omega=tuple(x[0] for x in pairs)
        sh=np.array([x[1] for x in pairs])
    else:
        omega=tuple(phase_transition_omega(x,p.peak_hz,p.omega_peak,p.break_ratio,
                                          p.intermediate_slope) for x in f)
        sh=np.array([omega_to_strain_psd(x,y,p.hubble_s_inv) for x,y in zip(f,omega)])
    model_id="GW-Cosmology/phase-transition-double-break-v1"
    manifest=json.dumps(dict(model=model_id,parameters=asdict(p),frequency_hz=f),
                        sort_keys=True,separators=(",",":"),allow_nan=False)
    digest=hashlib.sha256(manifest.encode("utf-8")).hexdigest()
    spectrum=SpectralMatrix(axis,("total_strain",),Observable.STRAIN.value,sh[:,None,None])
    metadata=SpectralProvenance(SpectrumKind.MODEL,Observable.STRAIN,(f[0],f[-1]),
                                TOTAL_STRAIN_CALIBRATION,model_id,(digest,))
    return PhaseTransitionSpectrum(p,omega,SpectralRecord(spectrum,metadata),manifest,backend,workers)
