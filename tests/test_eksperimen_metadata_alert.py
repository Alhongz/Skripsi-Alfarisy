"""Uji kecil untuk batas port, fitur terlarang, dan pembelajaran dari train saja."""

import unittest

import pandas as pd

from src.experiments.metadata_alert import context_lookup, make_encoder, port_groups, prepare_features


class MetadataExperimentTest(unittest.TestCase):
    def test_port_boundaries(self):
        ports = pd.Series(["0", "80", "1023", "1024", "49151", "49152", "65535", "65536", "-1", "", None, "80.5"])
        self.assertEqual(port_groups(ports).tolist(), [
            "port_0", "port_80", "port_1023", "port_1024_49151", "port_1024_49151",
            "port_49152_65535", "port_49152_65535", *["missing_or_invalid"] * 5,
        ])

    def test_only_explicit_features_are_selected(self):
        df = pd.DataFrame({
            "signature_clean": ["alert"], "category": ["network"], "severity": ["1"],
            "proto": ["TCP"], "src_port": ["55000"], "dest_port": ["80"],
            "label": ["TP"], "attack_type": ["attack"], "src_ip": ["192.0.2.1"],
            "gt_refs": ["secret:1"], "timestamp": ["2017"], "flow_id": ["123"],
        })
        selected = prepare_features(df)
        self.assertEqual(list(selected), ["signature_clean", "category", "severity", "proto", "src_port_group", "dest_port_group"])

    def test_encoder_does_not_learn_test_tokens_or_categories(self):
        train = pd.DataFrame({"signature_clean": ["known cve-2017-0144"], "category": ["train_category"]})
        test = pd.DataFrame({"signature_clean": ["unseenword"], "category": ["test_category"]})
        encoder = make_encoder(["signature_clean", "category"])
        encoder.fit_transform(train)
        encoded = encoder.transform(test)
        self.assertNotIn("unseenword", encoder.named_transformers_["text"].vocabulary_)
        self.assertIn("cve-2017-0144", encoder.named_transformers_["text"].vocabulary_)
        self.assertEqual(encoder.named_transformers_["metadata"].categories_[0].tolist(), ["train_category"])
        self.assertEqual(encoded.sum(), 0)

    def test_context_lookup_fallback_uses_train(self):
        train = pd.DataFrame({"signature_clean": ["a", "a", "a"], "label": ["FP", "FP", "TP"]})
        test = pd.DataFrame({"signature_clean": ["a", "a", "new"]}, index=[3, 4, 5])
        tr_features = train[["signature_clean"]].assign(proto="TCP", src_port_group="high", dest_port_group=["80", "80", "443"])
        te_features = test.assign(proto="TCP", src_port_group="high", dest_port_group=["443", "unknown", "80"])
        prediction, seen = context_lookup(train, test, tr_features, te_features)
        self.assertEqual(prediction.tolist(), ["TP", "FP", "FP"])
        self.assertEqual(seen.tolist(), [True, False, False])


if __name__ == "__main__":
    unittest.main()
