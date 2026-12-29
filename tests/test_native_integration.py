import os
import unittest

import numpy as np

from gw_core.contracts import FrequencyAxis
from lisa_cosmology.local_background import project_local_isotropic_background
from lisa_cosmology.phase_transition import PhaseTransitionParameters,phase_transition_spectrum
import test_local_background as fixtures


@unittest.skipUnless(os.environ.get("LISA_COSMOLOGY_REQUIRE_NATIVE")=="1","native CI job")
class NativeIntegrationTests(unittest.TestCase):
    def test_native_model_and_projection(self):
        fixture=fixtures.LocalBackgroundTests()
        fixture.setUp()
        axis=FrequencyAxis((.0001,.001,.003,.01,.03,.063))
        p=PhaseTransitionParameters(.003,1e-10,.3,1.,2.2e-18)
        ref=phase_transition_spectrum(axis,p,backend="reference")
        native=phase_transition_spectrum(axis,p,workers=3)
        self.assertEqual(native.manifest_json,ref.manifest_json)
        self.assertEqual(native.backend,"rust")
        np.testing.assert_allclose(native.omega,ref.omega,rtol=2e-12)
        kw=dict(geometry=fixture.geometry,geometry_provenance=fixture.meta,
                sky=fixture.sky,generation=2)
        a=project_local_isotropic_background(ref.strain,[0.,100.],backend="reference",**kw)
        b=project_local_isotropic_background(native.strain,[0.,100.],workers=3,**kw)
        self.assertEqual(b.backend,"rust")
        for r,v in zip(a.spectra,b.spectra):
            scale=np.max(np.abs(r.spectrum.values),axis=(-2,-1))
            np.testing.assert_allclose((v.spectrum.values-r.spectrum.values)/scale[:,None,None],
                                        0,atol=2e-10)
            self.assertEqual(r.provenance,v.provenance)
