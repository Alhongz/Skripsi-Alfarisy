"""Uji makna fitur: snapshot alert, batas waktu, dan train-only preprocessing."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from src.experiments.pola_trafik import build_features, make_encoder, read_source, scores


class TrafficExperimentTest(unittest.TestCase):
    def sample(self):
        return pd.DataFrame({
            "signature_clean": ["example cve-2017-0144"], "category": ["network"],
            "severity": ["3"], "proto": ["TCP"], "src_port": ["55000"], "dest_port": ["80"],
            "app_proto": ["http"], "direction": ["to_client"],
            "timestamp": ["2017-07-03T12:00:01.500+00:00"], "flow_start": ["2017-07-03T12:00:00+00:00"],
            "pkts_toserver": [6], "pkts_toclient": [2], "bytes_toserver": [600], "bytes_toclient": [400],
            "attack_type": ["secret_target"], "flow_id": ["123"], "src_ip": ["192.0.2.1"],
        })

    def test_snapshot_not_final_flow(self):
        events = [
            {"event_type": "alert", "timestamp": "2017-07-03T12:00:00Z", "flow_id": 1,
             "alert": {"signature": "example"}, "flow": {"pkts_toserver": 2}},
            {"event_type": "flow", "flow_id": 1, "flow": {"pkts_toserver": 999}},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "eve.json"
            path.write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")
            frame, _, counts = read_source(path, "monday")
        self.assertEqual(len(frame), 1)
        self.assertEqual(frame.pkts_toserver.iloc[0], 2)
        self.assertEqual(counts["flow"], 1)

    def test_age_ratios_and_feature_whitelist(self):
        features = build_features(self.sample())
        self.assertEqual(features.flow_age_seconds.iloc[0], 1.5)
        self.assertEqual(features.client_packet_share.iloc[0], 0.25)
        self.assertEqual(features.client_byte_share.iloc[0], 0.4)
        self.assertEqual(features.bytes_per_packet_client.iloc[0], 200)
        self.assertTrue({"attack_type", "flow_id", "src_ip", "timestamp"}.isdisjoint(features.columns))

    def test_invalid_age_and_zero_denominator_are_missing(self):
        data = self.sample()
        data["flow_start"] = "2017-07-03T12:00:02+00:00"
        data[["pkts_toserver", "pkts_toclient", "bytes_toserver", "bytes_toclient"]] = 0
        features = build_features(data)
        self.assertTrue(features[["flow_age_seconds", "client_packet_share", "client_byte_share", "bytes_per_packet_client"]].isna().all().all())

    def test_imputer_and_encoder_learn_from_train_only(self):
        train = pd.DataFrame({"signature_clean": ["known", "known"], "app_proto": ["http", "http"], "flow_age_seconds": [1., 3.]})
        test = pd.DataFrame({"signature_clean": ["unseen"], "app_proto": ["new_protocol"], "flow_age_seconds": [np.nan]})
        encoder = make_encoder(list(train.columns))
        encoder.fit_transform(train)
        encoder.transform(test)
        self.assertEqual(encoder.named_transformers_["traffic"].statistics_.tolist(), [2.])
        self.assertEqual(encoder.named_transformers_["metadata"].categories_[0].tolist(), ["http"])
        self.assertNotIn("unseen", encoder.named_transformers_["text"].vocabulary_)

    def test_single_class_recall_is_not_invented(self):
        frame = pd.DataFrame({"alert_id": ["a", "b"], "flow_group": ["flow_a", "flow_b"], "label": ["TP", "TP"]})
        result = scores(frame, ["TP", "FP"])
        self.assertEqual(result["accuracy"], .5)
        self.assertEqual(result["positive_removed"], 1)
        self.assertTrue(np.isnan(result["recall_FP"]))
        self.assertTrue(np.isnan(result["balanced_accuracy"]))


if __name__ == "__main__":
    unittest.main()
