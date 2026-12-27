# SPDX-License-Identifier: GPL-3.0-only
"""Composition and sampling of independent stationary auto-spectrum components."""
from math import fsum, isfinite
from random import Random
from typing import Iterable, Sequence


def project_strain_psd(strain_psd: float, transfer_power: float) -> float:
    """Apply a supplied calibrated power response in observable^2/strain^2.

    The response must match the input one-sided strain convention. No
    polarization factor or detector-specific normalization is implicit.
    """
    if not all(isfinite(x) and x >= 0 for x in (strain_psd,transfer_power)):
        raise ValueError("PSD and response power must be nonnegative and finite")
    result = strain_psd*transfer_power
    if not isfinite(result):
        raise ValueError("projected PSD outside floating-point range")
    return result


def independent_component_psd(components: Iterable[Sequence[float]]) -> tuple[float,...]:
    """Sum matched frequency-bin auto-PSDs from independent components.

    Cross spectra are not handled here. Frequency grids, units and response
    conventions must already match; no implicit interpolation is performed.
    """
    vectors = tuple(components)
    if not vectors or not vectors[0] or any(len(v)!=len(vectors[0]) for v in vectors):
        raise ValueError("nonempty aligned component spectra required")
    result = []
    for row in zip(*vectors):
        if not all(isfinite(x) and x >= 0 for x in row):
            raise ValueError("component PSDs must be nonnegative and finite")
        result.append(fsum(row))
    return tuple(result)


def averaged_periodogram(mean_psd: Sequence[float], averages: Sequence[int],
                        rng: Random) -> tuple[float,...]:
    """Sample independent gamma averages of exponential Fourier powers.

    Each positive integer count represents independent proper complex
    Gaussian coefficients of the same expected PSD. It is not a duration,
    number of pixels, DC/Nyquist sample, or an overlapping-window count.
    The caller owns the RNG stream and the frequency-bin construction.
    """
    if not mean_psd or len(mean_psd) != len(averages):
        raise ValueError("nonempty matched PSD and count arrays required")
    result = []
    for psd,count in zip(mean_psd,averages):
        if not isfinite(psd) or psd < 0 or type(count) is not int or count < 1:
            raise ValueError("nonnegative PSD and positive integer count required")
        value = psd*rng.gammavariate(count,1/count)
        if not isfinite(value):
            raise ValueError("periodogram outside floating-point range")
        result.append(value)
    return tuple(result)
