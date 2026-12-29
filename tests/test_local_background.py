# SPDX-License-Identifier: GPL-3.0-only
import unittest

import numpy as np

from gw_core.contracts import FrequencyAxis
from gw_core.periodogram import Observable
from gw_core.spectral_matrix import SpectralMatrix
from gw_core.spectral_provenance import SpectralProvenance, SpectralRecord, SpectrumKind
from lisa_tdi.ephemeris import C_M_S, GeometricDelays, HermiteOrbit
from lisa_tdi.sky_response import gauss_legendre_sky
from lisa_cosmology.local_background import (GeometryProvenance, TOTAL_STRAIN_CALIBRATION,
                                              project_local_isotropic_background)


class LocalBackgroundTests(unittest.TestCase):
    def setUp(self):
        self.tau=8.
        positions=C_M_S*self.tau*np.array([[0,0,0],[1,0,0],[.5,np.sqrt(3)/2,0]])
        t=np.array([-1000.,-500.,500.,1000.])
        self.geometry=GeometricDelays(tuple(HermiteOrbit(t,np.broadcast_to(p,(4,3)),
                                                         np.zeros((4,3))) for p in positions))
        self.meta=GeometryProvenance("equilateral","test_axes","test_origin","TCB",
                                     "2000-01-01T00:00:00",("b"*64,))
        self.x=.002
        self.f=self.x/(2*np.pi*self.tau)
        self.axis=FrequencyAxis((0.,self.f,.013,.063))
        self.sky=gauss_legendre_sky(12,24)
        self.psd=np.array([0.,2e-40,4e-40,8e-40])

    def record(self,calibration=TOTAL_STRAIN_CALIBRATION,observable=Observable.STRAIN):
        spectrum=SpectralMatrix(self.axis,("total_strain",),observable.value,self.psd[:,None,None])
        meta=SpectralProvenance(SpectrumKind.MODEL,observable,(0.,.063),calibration,
                                "analytic_fixture",("a"*64,))
        return SpectralRecord(spectrum,meta)

    def test_long_wavelength_and_provenance(self):
        result=project_local_isotropic_background(self.record(),[0.,100.],
            geometry=self.geometry,geometry_provenance=self.meta,sky=self.sky,generation=2,backend="reference")
        self.assertEqual(result.epochs_s,(0.,100.))
        self.assertEqual(result.strain.provenance.observable,Observable.STRAIN)
        for rec in result.spectra:
            self.assertEqual(rec.spectrum.channels,("A","E","T"))
            self.assertEqual(rec.provenance.observable,Observable.FRACTIONAL_FREQUENCY)
            self.assertEqual(rec.provenance.source_sha256,("a"*64,"b"*64))
            self.assertEqual(rec.provenance.kind,SpectrumKind.MODEL)
            np.testing.assert_array_equal(rec.spectrum.values[0],0)
            expected=288/5*self.x**6*self.psd[1]
            np.testing.assert_allclose(rec.spectrum.values[1].diagonal()[:2],expected,rtol=1e-4)
            self.assertGreater(rec.spectrum.values[-1,2,2].real,0)
        np.testing.assert_allclose(result.spectra[0].spectrum.values,
                                   result.spectra[1].spectrum.values,rtol=1e-12,atol=1e-50)

    def test_reject_wrong_strain_calibration_and_observable(self):
        kw=dict(geometry=self.geometry,geometry_provenance=self.meta,sky=self.sky,generation=2,backend="reference")
        for record in (self.record("per_polarization"),self.record(observable=Observable.FRACTIONAL_FREQUENCY)):
            with self.assertRaises(ValueError):
                project_local_isotropic_background(record,[0.],**kw)
        with self.assertRaises(ValueError):
            project_local_isotropic_background(self.record(),[10.,0.],**kw)

    def test_xyz_aet_consistency(self):
        from lisa_tdi.channel_basis import xyz_to_aet
        kw=dict(geometry=self.geometry,geometry_provenance=self.meta,sky=self.sky,generation=1,backend="reference")
        xyz=project_local_isotropic_background(self.record(),[0.],basis="XYZ",**kw)
        aet=project_local_isotropic_background(self.record(),[0.],basis="AET",**kw)
        np.testing.assert_array_equal(aet.spectra[0].spectrum.values,
                                      xyz_to_aet(xyz.spectra[0].spectrum).values)
