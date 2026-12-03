"""Regression checks for training-only modeling and the frozen test gate."""

import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import numpy as np
import pandas as pd

from scripts import run_task8_task9 as experiment
from src.preprocessing import make_preprocessor
from src.rul_modeling import LifetimeRidge, assert_disjoint_groups


class TestModeling(unittest.TestCase):
    def test_test_data_is_never_loaded_for_a_changed_protocol(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            results = output / "reports/results/task9"
            results.mkdir(parents=True)
            (results / "selection.json").write_text(json.dumps({"protocol": {"old": True}}))
            with patch.object(experiment, "FlightData") as reader:
                with self.assertRaisesRegex(ValueError, "differ from the frozen selection"):
                    experiment.evaluate(output)
                reader.assert_not_called()

    def test_lifetime_model_uses_cycle_for_target_and_subtraction_only(self):
        features = pd.DataFrame({
            "sensor": [-1, 0, 1, 2],
            "dataset": ["DS01", "DS01", "DS02", "DS02"],
            "cycle": [1, 2, 3, 4],
            "unit": [1, 2, 1, 2],
        })
        labels = np.array([4, 3, 6, 5])
        model = LifetimeRidge(["sensor"], alpha=10).fit(features, labels)
        varied = features.assign(cycle=features.cycle + 3, unit=999)
        np.testing.assert_allclose(model.predict(varied), model.predict(features) - 3)
        encoded = model.pipeline_.steps[0][1].get_feature_names_out()
        self.assertListEqual(list(encoded), list(
            make_preprocessor(["sensor"]).fit(features).get_feature_names_out()
        ))

    def test_related_histories_cannot_cross_splits(self):
        train = pd.DataFrame({"dataset": ["DS01"], "conservative_group": ["unit:2"]})
        validation = pd.DataFrame({"dataset": ["DS02"], "conservative_group": ["unit:2"]})
        with self.assertRaisesRegex(ValueError, "crosses splits"):
            assert_disjoint_groups(train, validation)

    def test_grouped_cv_fits_only_the_remaining_groups(self):
        X = pd.DataFrame({"cycle": [1, 2, 1, 2, 1, 2],
                          "conservative_group": ["a", "a", "b", "b", "c", "c"]})
        y = pd.Series([7, 6, 6, 5, 5, 4])
        fits = []

        class Spy:
            def fit(self, X, y):
                fits.append(set(X.conservative_group))
                return self

            def predict(self, X):
                self_held = set(X.conservative_group)
                if self_held & fits[-1]:
                    raise AssertionError("A held-out engine group entered its training fold")
                return np.full(len(X), 5.0)

        data = type("Data", (), {"feature_sets": {}})()
        with patch.object(experiment, "build_model", side_effect=lambda *args: Spy()):
            pooled, folds = experiment.grouped_scores({"id": "test"}, data, X, y,
                                                      {"seed": 0, "critical_rul_cycles": 20})
        self.assertEqual(pooled["flights"], 6)
        self.assertEqual({row["held_group"] for row in folds}, {"a", "b", "c"})
        self.assertEqual(len(fits), 3)


if __name__ == "__main__":
    unittest.main()
