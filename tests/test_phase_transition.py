# SPDX-License-Identifier: GPL-3.0-only
import hashlib
import unittest

import numpy as np

from gw_core.contracts import FrequencyAxis
from lisa_cosmology.phase_transition import PhaseTransitionParameters, phase_transition_spectrum as _phase_transition_spectrum

def phase_transition_spectrum(axis, parameters):
    return _phase_transition_spectrum(axis,parameters,backend="reference")


class PhaseTransitionTests(unittest.TestCase):
    def test_omega_strain_and_manifest(self):
        axis=FrequencyAxis((.0001,.001,.003,.01,.1))
        p=PhaseTransitionParameters(.003,1e-10,.3,1.,2.2e-18)
        result=phase_transition_spectrum(axis,p)
        self.assertAlmostEqual(result.omega[2]/p.omega_peak,1.)
        f=np.asarray(axis.frequencies_hz)
        expected=3*p.hubble_s_inv**2/(2*np.pi**2*f**3)*np.asarray(result.omega)
        np.testing.assert_allclose(result.strain.spectrum.values[:,0,0],expected,rtol=3e-14)
        self.assertEqual(result.strain.provenance.source_sha256,
                         (hashlib.sha256(result.manifest_json.encode()).hexdigest(),))
        self.assertEqual(phase_transition_spectrum(axis,p).manifest_json,result.manifest_json)
        different=phase_transition_spectrum(axis,PhaseTransitionParameters(.003,2e-10,.3,1.,2.2e-18))
        self.assertNotEqual(different.strain.provenance.source_sha256,
                            result.strain.provenance.source_sha256)

    def test_no_dc_or_invalid_parameters(self):
        with self.assertRaises(ValueError):
            phase_transition_spectrum(FrequencyAxis((0.,.01)),
                                      PhaseTransitionParameters(.003,1e-10,.3,1.,2.2e-18))
        with self.assertRaises(ValueError):
            phase_transition_spectrum(FrequencyAxis((.01,)),
                                      PhaseTransitionParameters(.003,1e-10,2.,1.,2.2e-18))
