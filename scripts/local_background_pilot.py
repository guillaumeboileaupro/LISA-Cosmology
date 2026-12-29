# SPDX-License-Identifier: GPL-3.0-only
"""Project an explicit double-break phase-transition fixture on ESA CReMA 2.0."""
import argparse
import json
from pathlib import Path
import resource
import time

import numpy as np

from gw_core.contracts import FrequencyAxis
from lisa_tdi.ephemeris import GeometricDelays, read_esa_oem
from lisa_tdi.sky_response import gauss_legendre_sky
from lisa_cosmology.local_background import GeometryProvenance, project_local_isotropic_background
from lisa_cosmology.phase_transition import PhaseTransitionParameters, phase_transition_spectrum

HASHES = (
    "59a662a2a57fffdac10f339417b3d437d1f1c46a2af7cab75dffd699a28096cb",
    "3e3ddabe5b27e233095136846bd50ea9fcd5939855dc52ad6464654fa5bb21f0",
    "4be88fdd1ae5c00b22d1955a03a8b126ccb94979884a0c2bd09f72c00dbb4633",
)
EPOCH = "2038-01-01T00:00:00"


def run(directory,backend="rust",workers=1):
    start=time.perf_counter()
    geometry=GeometricDelays(tuple(read_esa_oem(
        directory/f"trajectory_out_mida-20deg_cw_sg-2nmss_may_launch_lisa{j+1}.oem",
        epoch_tcb=EPOCH,expected_sha256=digest) for j,digest in enumerate(HASHES)))
    metadata=GeometryProvenance("ESA-CReMA-2.0-bf87d559f67c5ac65a32418471a9a9d41012a166",
                                 "EME2000","SUN","TCB",EPOCH,HASHES)
    f=np.geomspace(.0001,.1,16)
    axis=FrequencyAxis(tuple(f))
    # Illustrative phenomenological parameters, not a published posterior.
    model=phase_transition_spectrum(axis,PhaseTransitionParameters(.003,1e-10,.3,1.,2.2e-18),backend=backend,workers=workers)
    epochs=86400.*np.array([0,91,182,273])
    responses=[project_local_isotropic_background(
        model.strain,epochs,geometry=geometry,geometry_provenance=metadata,
        sky=gauss_legendre_sky(n,2*n),generation=2,backend=backend,workers=workers) for n in (12,24)]
    a,b=(np.stack([r.spectrum.values for r in x.spectra]) for x in responses)
    # These are tiny physical spectra; scale by their per-frequency
    # peak entries before computing Frobenius norms to avoid underflow.
    scale=np.max(np.abs(b),axis=(-2,-1))
    relative=np.max(np.linalg.norm((a-b)/scale[...,None,None],axis=(-2,-1))/
                    np.linalg.norm(b/scale[...,None,None],axis=(-2,-1)))
    assert np.isfinite(relative) and relative<1e-6
    auto=np.diagonal(b,axis1=-2,axis2=-1).real
    assert (auto>0).all()
    # Complex cross-channel response remains present; do not zero it by symmetry.
    cross=b[:,:,[0,0,1],[1,2,2]]
    return dict(backend=backend,workers=workers,model_manifest=json.loads(model.manifest_json),
                strain_provenance=json.loads(model.strain.provenance.to_json()),
                geometry=metadata.__dict__,epoch_days=(epochs/86400).tolist(),
                omega=list(model.omega),strain_psd=model.strain.spectrum.values[:,0,0].real.tolist(),
                aet_auto_psd=auto.tolist(),aet_cross_real=cross.real.tolist(),
                aet_cross_imag=cross.imag.tolist(),
                projected_provenance=json.loads(responses[-1].spectra[0].provenance.to_json()),
                max_relative_quadrature_difference=float(relative),
                max_relative_imag_cross=float(np.max(np.abs(cross.imag)/scale[...,None])),
                runtime_s=time.perf_counter()-start,
                peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("orbit_directory",type=Path)
    parser.add_argument("--backend",choices=("rust","reference"),default="rust")
    parser.add_argument("--workers",type=int,default=1)
    args=parser.parse_args()
    print(json.dumps(run(args.orbit_directory,args.backend,args.workers),indent=2))
