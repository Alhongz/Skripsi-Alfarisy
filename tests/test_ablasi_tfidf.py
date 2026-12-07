"""Uji perilaku ablasi: input numerik, train-only, dan konfigurasi yang sebanding."""
import unittest

import numpy as np
import pandas as pd

from src.experiments.ablasi_tfidf import ARMS, make_ablation_model, paired_rows
from src.features import NUMERIC, build_features


class AblationTests(unittest.TestCase):
    def test_numeric_model_needs_no_signature_and_ignores_metadata(self):
        X = pd.DataFrame({name: [0., 1., 2., 3., 4., 5.] for name in NUMERIC})
        model = make_ablation_model("rf_numeric_only").fit(X, ["FP"] * 3 + ["TP"] * 3)
        prediction = model.predict(X)
        # Metadata yang berbeda tidak boleh ikut dikodekan atau memengaruhi prediksi.
        changed = X.assign(signature_clean="teks berubah", label="TP", src_ip="1.2.3.4", day="friday")
        np.testing.assert_array_equal(prediction, model.predict(changed))
        self.assertEqual(model.named_steps["rf"].n_features_in_, 9)
        self.assertNotIn("text", model.named_steps["features"].named_transformers_)

    def test_median_and_missing_indicator_learn_from_train_only(self):
        train = pd.DataFrame({name: [1., 3., np.nan] for name in NUMERIC})
        model = make_ablation_model("rf_numeric_only").fit(train, ["FP", "TP", "TP"])
        encoder = model.named_steps["features"]
        imputer = encoder.named_transformers_["traffic"]
        test = pd.DataFrame({name: [1e9, np.nan] for name in NUMERIC})
        transformed = encoder.transform(test)
        np.testing.assert_array_equal(imputer.statistics_, np.full(9, 2.))
        np.testing.assert_array_equal(transformed[1, :9], np.full(9, 2.))
        np.testing.assert_array_equal(transformed[1, 9:], np.ones(9))

    def test_text_vocabulary_never_learns_test_only_token(self):
        model = make_ablation_model("rf_text_only")
        model.fit(pd.DataFrame({"signature_clean": ["known alpha", "known beta"]}), ["FP", "TP"])
        model.predict(pd.DataFrame({"signature_clean": ["unseen testtoken"]}))
        vocabulary = model.named_steps["features"].named_transformers_["text"].vocabulary_
        self.assertNotIn("testtoken", vocabulary)

    def test_same_forest_parameters_for_all_arms(self):
        params = [make_ablation_model(arm).named_steps["rf"].get_params() for arm in ARMS]
        self.assertEqual(params[0], params[1])
        self.assertEqual(params[0], params[2])
        self.assertEqual(params[0]["n_estimators"], 100)

    def test_numeric_snapshot_is_independent_of_signature(self):
        raw = pd.DataFrame({"signature_clean": ["alpha", "beta"],
                            "timestamp": ["2017-07-04T12:00:02Z"] * 2,
                            "flow_start": ["2017-07-04T12:00:00Z"] * 2,
                            "pkts_toserver": [2, 0], "pkts_toclient": [1, 0],
                            "bytes_toserver": [200, 0], "bytes_toclient": [50, 0]})
        first = build_features(raw)[NUMERIC]
        raw["signature_clean"] = "different"
        pd.testing.assert_frame_equal(first, build_features(raw)[NUMERIC])
        self.assertEqual(first.loc[0, "flow_age_seconds"], 2)
        self.assertTrue(pd.isna(first.loc[1, "bytes_per_packet_server"]))

    def test_paired_counts_count_gain_and_loss(self):
        frame = pd.DataFrame({"signature_clean": ["example"] * 4,
                              "label": ["TP", "FP", "TP", "FP"],
                              "rf_numeric_only": ["FP", "FP", "TP", "TP"],
                              "rf_text_numeric": ["TP", "TP", "TP", "TP"]})
        row = paired_rows(frame, 1)[0]
        self.assertEqual(row["fixed_by_combined"], 1)
        self.assertEqual(row["broken_by_combined"], 1)
        self.assertEqual(row["both_wrong"], 1)
        self.assertEqual(row["delta_accuracy_pp"], 0)


if __name__ == "__main__":
    unittest.main()
