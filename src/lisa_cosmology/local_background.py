# SPDX-License-Identifier: GPL-3.0-only
"""Isotropic cosmological strain projection into time-local LISA covariance."""
from dataclasses import dataclass
import re

import numpy as np

from gw_core.periodogram import Observable
from gw_core.spectral_matrix import SpectralMatrix
from gw_core.spectral_provenance import SpectralProvenance, SpectralRecord, SpectrumKind
from lisa_tdi.channel_basis import xyz_to_aet
from lisa_tdi.sky_response import SkyQuadrature, isotropic_xyz_response


TOTAL_STRAIN_CALIBRATION = "isotropic_unpolarized_total_strain_one_sided_v1"


@dataclass(frozen=True)
class GeometryProvenance:
    """Caller-supplied identity of the state vectors and their coordinates."""
    geometry_id: str
    frame: str
    origin: str
    time_scale: str
    epoch: str
    source_sha256: tuple[str, ...]

    def __post_init__(self):
        if (not all(isinstance(s,str) and s.strip() for s in (
                self.geometry_id,self.frame,self.origin,self.time_scale,self.epoch))
                or not isinstance(self.source_sha256,tuple) or not self.source_sha256
                or any(not isinstance(s,str) or re.fullmatch("[0-9a-f]{64}",s) is None
                       for s in self.source_sha256)
                or len(set(self.source_sha256)) != len(self.source_sha256)):
            raise ValueError("invalid geometry provenance")


@dataclass(frozen=True)
class LocalBackground:
    """Latent strain retained separately; one model record per declared epoch."""
    strain: SpectralRecord
    geometry: GeometryProvenance
    epochs_s: tuple[float, ...]
    generation: int
    sky: SkyQuadrature
    spectra: tuple[SpectralRecord, ...]
    backend: str
    workers: int


def project_local_isotropic_background(strain, epochs_s, *, geometry,
                                       geometry_provenance, sky, generation,
                                       basis="AET", backend="rust", workers=1) -> LocalBackground:
    """Apply R(t,f)*S_h(f) without inversion, interpolation or extra factors.

    Input is a theoretical GW-Core strain record with a single total_strain
    channel and the explicit total sky/polarization calibration. Output
    records retain the original frequency axis and analysis band. They
    are local theoretical covariance, not empirical or global moving PSDs.
    Explicit backend="reference" selects the Python oracle; native import
    failure raises rather than silently switching engines.
    """
    if (not isinstance(strain,SpectralRecord)
            or strain.provenance.kind is not SpectrumKind.MODEL
            or strain.provenance.observable is not Observable.STRAIN
            or strain.provenance.calibration_id != TOTAL_STRAIN_CALIBRATION
            or strain.spectrum.channels != ("total_strain",)
            or not isinstance(geometry_provenance,GeometryProvenance)
            or not isinstance(sky,SkyQuadrature)
            or type(generation) is not int or generation not in (1,2)
            or basis not in ("XYZ","AET") or np.iscomplexobj(epochs_s)
            or backend not in ("rust","reference") or type(workers) is not int
            or not 1<=workers<=256 or (backend=="reference" and workers!=1)):
        raise ValueError("explicit theoretical total-strain, geometry and basis required")
    times=np.asarray(epochs_s,dtype=float)
    if times.ndim != 1 or not len(times) or not np.isfinite(times).all() or np.any(np.diff(times)<=0):
        raise ValueError("epochs must be finite and strictly increasing")
    psd=strain.spectrum.values[:,0,0]
    if np.any(psd.imag != 0) or np.any(psd.real < 0):
        raise ValueError("total strain PSD must be real and nonnegative")
    axis=strain.spectrum.frequencies
    if backend=="rust":
        from lisa_tdi.native_sky import isotropic_xyz_response_native
        response=isotropic_xyz_response_native(times,axis.frequencies_hz,geometry=geometry,
                                                sky=sky,generation=generation,workers=workers)
    else:
        response=isotropic_xyz_response(times,axis.frequencies_hz,geometry=geometry,sky=sky,
                                        generation=generation)
    provenance=SpectralProvenance(
        SpectrumKind.MODEL,Observable.FRACTIONAL_FREQUENCY,
        strain.provenance.analysis_band_hz,
        f"lisa_geometric_local_tdi{generation}_isotropic_v1_{basis.lower()}",
        f"{strain.provenance.source_id}@{geometry_provenance.geometry_id}",
        tuple(dict.fromkeys(strain.provenance.source_sha256+geometry_provenance.source_sha256)))
    records=[]
    for r in response:
        spectrum=SpectralMatrix(axis,("X","Y","Z"),Observable.FRACTIONAL_FREQUENCY.value,
                                r*psd.real[:,None,None])
        if basis=="AET":
            spectrum=xyz_to_aet(spectrum)
        records.append(SpectralRecord(spectrum,provenance))
    return LocalBackground(strain,geometry_provenance,tuple(times.tolist()),generation,sky,
                           tuple(records),backend,workers)
