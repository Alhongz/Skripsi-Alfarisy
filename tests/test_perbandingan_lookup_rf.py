"""Pengujian konteks lookup, train-only bins, dan batas fitur."""
import unittest
import numpy as np
import pandas as pd

from src.experiments import perbandingan_lookup_rf as comparison


class LookupComparisonTest(unittest.TestCase):
    def features(self, numbers, signatures=None):
        frame = pd.DataFrame({name: numbers for name in comparison.traffic.NUMERIC})
        frame["signature_clean"] = signatures or ["same"] * len(numbers)
        return frame

    def test_unseen_exact_key_uses_train_fallback(self):
        train = self.features([1., 1., 2.], ["a", "a", "b"])
        model = comparison.fit_numeric_lookup(train, ["FP", "FP", "TP"])
        test = self.features([9., 9.], ["b", "new"])
        pred, seen = comparison.predict_model(model, test)
        self.assertEqual(pred.tolist(), ["TP", "FP"])
        self.assertEqual(seen.tolist(), [False, False])

    def test_exact_tie_prefers_tp(self):
        train = self.features([1., 1.])
        model = comparison.fit_numeric_lookup(train, ["FP", "TP"])
        pred, seen = comparison.predict_model(model, train.iloc[:1])
        self.assertEqual(pred.tolist(), ["TP"])
        self.assertTrue(seen[0])

    def test_binning_recognizes_nearby_unseen_numbers(self):
        train = self.features([1., 2., 3., 4.])
        model = comparison.fit_numeric_lookup(train, ["FP", "FP", "TP", "TP"], binned=True)
        pred, seen = comparison.predict_model(model, self.features([1.1, 2.9]))
        self.assertEqual(pred.tolist(), ["FP", "TP"])
        self.assertTrue(seen.all())

    def test_bins_and_medians_do_not_learn_from_test(self):
        train = self.features([1., 2., 3., 4., np.nan])
        model = comparison.fit_numeric_lookup(train, ["FP", "FP", "TP", "TP", "TP"], binned=True)
        edges = [x.copy() for x in model["binner"].bin_edges_]
        comparison.predict_model(model, self.features([100000., np.nan]))
        self.assertTrue(np.all(model["imputer"].statistics_ == 2.5))
        for before, after in zip(edges, model["binner"].bin_edges_):
            np.testing.assert_array_equal(before, after)

    def test_snapshot_selection_excludes_target_and_identity(self):
        raw = pd.DataFrame({
            "signature": [" EXAMPLE Alert "], "category": ["network"], "severity": ["3"],
            "proto": ["TCP"], "src_port": ["80"], "dest_port": ["55000"],
            "timestamp": ["2017-07-03T12:00:01Z"], "flow_start": ["2017-07-03T12:00:00Z"],
            "app_proto": ["http"], "direction": ["to_client"], "label": ["TP"], "attack_type": ["attack"],
            "flow_id": ["123"], "pkts_toserver": [1], "pkts_toclient": [1],
            "bytes_toserver": [100], "bytes_toclient": [100],
        })
        features = comparison.snapshot_input(raw, {"kind": "numeric"})
        self.assertEqual(list(features.columns), comparison.INPUT_COLUMNS)
        self.assertEqual(features.signature_clean.iloc[0], "example alert")


if __name__ == "__main__":
    unittest.main()
