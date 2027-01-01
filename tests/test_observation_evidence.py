# SPDX-License-Identifier: GPL-3.0-only
import contextlib
import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

import numpy as np

from lisa_cosmology import observation_evidence

NATIVE = os.environ.get("LISA_COSMOLOGY_REQUIRE_NATIVE") == "1"
BACKEND = "rust" if NATIVE else "reference"


class EvidenceTests(unittest.TestCase):
    def test_command_and_files(self):
        with tempfile.TemporaryDirectory() as root:
            out = Path(root)/"evidence"
            with contextlib.redirect_stdout(io.StringIO()) as stdout:
                self.assertEqual(observation_evidence.main(
                    [str(out), "--seed", "3", "--backend", BACKEND]), 0)
            evidence = json.loads((out/"evidence.json").read_text())
            self.assertEqual(json.loads(stdout.getvalue()), evidence)
            self.assertEqual(evidence["qualification"], "numerical fixture")
            self.assertEqual("native_covariance_error" in evidence["checks"], NATIVE)
            self.assertEqual({p.name for p in out.iterdir()},
                             set(evidence["files_sha256"]) | {"evidence.json"})
            for name, digest in evidence["files_sha256"].items():
                self.assertEqual(hashlib.sha256((out/name).read_bytes()).hexdigest(), digest)
            # Parseval on the published records: each component stays in its band power.
            with np.load(out/"samples.npz", allow_pickle=False) as x:
                self.assertEqual(set(x), set(observation_evidence.COMPONENTS))
                for name, power in evidence["measurements"][
                        "in_band_mean_square_fractional_frequency"].items():
                    self.assertEqual(x[name].shape, (3, 256, 3))
                    measured = np.sum(np.mean(x[name]**2, axis=1), axis=-1)
                    self.assertTrue(np.all(np.abs(measured/power-1) < .9))
            first = {p.name: p.read_bytes() for p in out.iterdir()}
            observation_evidence.write(Path(root)/"again", 3, BACKEND)
            self.assertEqual(first, {p.name: p.read_bytes()
                                     for p in (Path(root)/"again").iterdir()})
            with self.assertRaises(FileExistsError):
                observation_evidence.write(out, 3, BACKEND)

    def test_seeds_and_backends(self):
        for seed in range(3):
            self.assertTrue(observation_evidence.build(seed, BACKEND)[1]["passed"], seed)
        for seed in (-1, 1.5, True, 2**53):
            with self.assertRaises(ValueError):
                observation_evidence.build(seed, BACKEND)
        with self.assertRaises(ValueError):
            observation_evidence.build(1, "other")

    def test_covariance_of_another_epoch_is_rejected(self):
        arrays, evidence = observation_evidence.build(1, BACKEND)
        x = arrays["spectra.npz"]
        total = sum(x[f"{name}_csd"] for name in observation_evidence.COMPONENTS)
        errors = [observation_evidence._whitened_errors(
            x["measured_mean_csd"][2], total[e], observation_evidence.REALIZATIONS)
            for e in range(3)]
        self.assertLess(errors[2], 5)
        self.assertGreater(errors[0], 5)

    def test_wrong_component_level_is_reported(self):
        real = observation_evidence.GaussianSpectrumSampler

        class Louder:
            def __init__(self, spectrum, axis):
                self.sampler = real(spectrum, axis)

            def draw_time_series(self, rng):
                return 1.1*self.sampler.draw_time_series(rng)

        with mock.patch.object(observation_evidence, "GaussianSpectrumSampler", Louder):
            evidence = observation_evidence.build(1, BACKEND)[1]
        self.assertFalse(evidence["passed"])
        self.assertFalse(evidence["checks"]["measured_signal_autos_max_standard_errors"]["passed"])
        self.assertTrue(evidence["checks"]["long_wavelength_error"]["passed"])


if __name__ == "__main__":
    unittest.main()
