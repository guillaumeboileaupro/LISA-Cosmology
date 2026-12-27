# SPDX-License-Identifier: GPL-3.0-only
import statistics
import unittest
from random import Random

from lisa_cosmology.observations import averaged_periodogram, independent_component_psd, project_strain_psd


class ObservationTests(unittest.TestCase):
    def test_projection_and_component_closure(self):
        self.assertEqual(project_strain_psd(2,3),6)
        self.assertEqual(independent_component_psd([[1,2],[3,4],[0,2]]),(4,8))

    def test_seed_and_gamma_moments(self):
        def draw(seed):
            rng = Random(seed)
            return [averaged_periodogram([2],[8],rng)[0] for _ in range(12000)]
        a = draw(14)
        self.assertEqual(a,draw(14))
        self.assertAlmostEqual(statistics.mean(a),2,delta=0.035)
        self.assertAlmostEqual(statistics.variance(a),4/8,delta=0.035)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            independent_component_psd([[1,2],[1]])
        with self.assertRaises(ValueError):
            project_strain_psd(1,-1)
        with self.assertRaises(ValueError):
            averaged_periodogram([1],[0],Random(1))
        with self.assertRaises(ValueError):
            averaged_periodogram([1,2],[5],Random(1))
