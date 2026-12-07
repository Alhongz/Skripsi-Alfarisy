"""Kasus yang memengaruhi fitur, batas train/test, dan kontrak model aplikasi."""
import json
from pathlib import Path
import tempfile
import unittest

import joblib
import numpy as np
import pandas as pd

from src.data import read_source, validate_source, compare_reference
from src.evaluation import create_fold_assignments, check_partition
from src.features import FEATURE_COLUMNS, NUMERIC, alert_snapshot, build_features, make_encoder
from src.inference import predict_alerts
from src.modeling import make_pipeline


def sample(n=20):
    return pd.DataFrame({
        "alert_id": [f"a{i}" for i in range(n)], "day": "monday",
        "flow_id": [str(i) for i in range(n)], "flow_group": [f"monday:{i}" for i in range(n)],
        "src_ip": "192.0.2.1", "dest_ip": "192.0.2.2", "src_port": list(range(1000, 1000+n)),
        "dest_port": 80, "proto": "TCP", "gt_refs": [f"gt.csv:{i}" for i in range(n)],
        "signature_clean": ["known cve-2017-0144"] * n,
        "timestamp": "2017-07-03T12:00:01.500Z", "flow_start": "2017-07-03T12:00:00Z",
        "pkts_toserver": [2+i for i in range(n)], "pkts_toclient": 2,
        "bytes_toserver": 600, "bytes_toclient": 400,
        "label": ["TP" if i % 2 else "FP" for i in range(n)],
    })


class ContextFeatureTests(unittest.TestCase):
    def test_nine_features_exact_formulas(self):
        data = sample(1)
        data["pkts_toserver"] = 6
        features = build_features(data)
        self.assertEqual(list(features), FEATURE_COLUMNS)
        self.assertEqual(len(NUMERIC), 9)
        self.assertEqual(features.flow_age_seconds.iloc[0], 1.5)
        self.assertEqual(features.client_packet_share.iloc[0], .25)
        self.assertEqual(features.client_byte_share.iloc[0], .4)
        self.assertEqual(features.bytes_per_packet_server.iloc[0], 100)
        self.assertEqual(features.bytes_per_packet_client.iloc[0], 200)

    def test_future_fields_and_identities_do_not_enter_features(self):
        data = sample()
        expected = build_features(data)
        data["src_ip"], data["label"], data["flow_id"] = "10.0.0.1", "secret", "9999"
        data["final_flow_bytes"], data["attack_type"], data["flow_age_seconds"] = 999999, "secret", -999
        # Pergeseran waktu absolut dengan selisih sama tidak boleh mengubah hasil fitur.
        data["timestamp"] = "2026-10-19T15:00:01.500Z"
        data["flow_start"] = "2026-10-19T15:00:00Z"
        pd.testing.assert_frame_equal(expected, build_features(data))

    def test_invalid_counters_and_zero_ratios_are_missing(self):
        data = sample(3)
        data["pkts_toserver"] = [0, -1, .5]
        data["pkts_toclient"] = 0
        data["bytes_toclient"] = 0
        data["bytes_toserver"] = [0, np.inf, -1]
        data["flow_start"] = "2017-07-03T12:00:02Z"
        f = build_features(data)
        self.assertTrue(f.flow_age_seconds.isna().all())
        self.assertTrue(f.bytes_per_packet_client.isna().all())
        self.assertTrue(f.client_packet_share.isna().all())
        self.assertTrue(f.client_byte_share.isna().all())

    def test_missing_input_and_empty_text_fail_clearly(self):
        with self.assertRaises(ValueError):
            build_features(sample().drop(columns="timestamp"))
        with self.assertRaises(ValueError):
            build_features(sample().assign(signature_clean=" "))

    def test_fit_only_learns_train_vocabulary_median_and_missing_flags(self):
        train = build_features(sample(3))
        train["flow_age_seconds"] = [1., 3., np.nan]
        train["bytes_per_packet_client"] = np.nan
        encoder = make_encoder().fit(train)
        before = encoder.named_transformers_["traffic"].statistics_.copy()
        test = build_features(sample(2).assign(signature_clean="unseenword", pkts_toserver=999999))
        test["flow_age_seconds"] = np.nan
        transformed = encoder.transform(test)
        values = transformed.toarray() if hasattr(transformed, "toarray") else transformed
        self.assertTrue(np.isfinite(values).all())
        np.testing.assert_array_equal(before, encoder.named_transformers_["traffic"].statistics_)
        self.assertEqual(before[NUMERIC.index("flow_age_seconds")], 2.)
        self.assertNotIn("unseenword", encoder.named_transformers_["text"].vocabulary_)
        self.assertIn("cve-2017-0144", encoder.named_transformers_["text"].vocabulary_)
        self.assertIn(NUMERIC.index("flow_age_seconds"), encoder.named_transformers_["traffic"].indicator_.features_)

    def test_reader_ignores_future_flow_event(self):
        events = [dict(event_type="alert", flow_id=1, alert={"signature": "example"}, flow={"pkts_toserver": 2}),
                  dict(event_type="flow", flow_id=1, flow={"pkts_toserver": 999})]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "eve.json"
            path.write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")
            frame, _, _ = read_source(path, "monday")
        self.assertEqual(frame.pkts_toserver.tolist(), [2])
        with self.assertRaises(ValueError):
            alert_snapshot(events[1])

    def test_source_guard_rejects_replay_and_duplicate_friday(self):
        raw = sample(2).assign(timestamp="2017", pcap_cnt="1", signature_id="2", tx_id="")
        stats = [{"inferred_run": 2, "detect_alerts": 2}]
        with self.assertRaises(ValueError):
            validate_source(raw, stats, "friday")
        duplicate = pd.concat([raw.iloc[:1], raw.iloc[:1]])
        with self.assertRaises(ValueError):
            validate_source(duplicate, [{"inferred_run": 1, "detect_alerts": 2}], "friday")

    def test_different_http_transactions_are_not_duplicate_replays(self):
        raw = pd.concat([sample(1), sample(1)], ignore_index=True)
        raw = raw.assign(timestamp="2017", pcap_cnt="1", signature_id="2", tx_id=["1", "2"])
        duplicates = validate_source(raw, [{"inferred_run": 1, "detect_alerts": 2}], "friday")
        self.assertEqual(duplicates, 0)

    def test_reference_allows_filename_change_but_not_label_or_counter_change(self):
        frame = sample(2)
        for column in ["signature", "signature_id", "pcap_cnt", "eve_line", "label_reason", "attack_type",
                       "candidate_gt_labels", "match_quality", "training_eligible", "strict_eligible"]:
            frame[column] = "example"
        frame["source_file"] = "eve_friday.json"
        reference = frame.astype(str).assign(source_file="eve_friday_fixed.json")
        compare_reference(frame, reference)
        with self.assertRaises(ValueError):
            compare_reference(frame.assign(label="changed"), reference)
        with self.assertRaises(ValueError):
            compare_reference(frame.assign(pkts_toserver=999), reference)


class ContextEvaluationTests(unittest.TestCase):
    def test_sgkf_keeps_connections_together(self):
        data = sample(40)
        data = pd.concat([data, data.assign(alert_id=lambda d: d.alert_id + "b")], ignore_index=True)
        fold = create_fold_assignments(data)
        self.assertEqual(set(fold), {1, 2, 3, 4, 5})
        self.assertEqual(data.assign(fold=fold).groupby("flow_group").fold.nunique().max(), 1)
        for i in range(1, 6):
            self.assertFalse(any(check_partition(data[fold.ne(i)], data[fold.eq(i)]).values()))

    def test_overlap_checks_catch_shared_gt_and_reverse_tuple(self):
        train, test = sample(8).iloc[:4].copy(), sample(8).iloc[4:].copy()
        self.assertFalse(any(check_partition(train, test).values()))
        test.loc[4, "gt_refs"] = train.gt_refs.iloc[0]
        with self.assertRaises(ValueError):
            check_partition(train, test)
        test.loc[4, "gt_refs"] = "different:1"
        test.loc[4, ["src_ip", "src_port", "dest_ip", "dest_port"]] = ["192.0.2.2", 80, "192.0.2.1", 1000]
        with self.assertRaises(ValueError):
            check_partition(train, test)

    def test_serialized_pipeline_predicts_raw_snapshot_without_ids(self):
        train = sample()
        model = make_pipeline().fit(train, train.label)
        event = {"event_type": "alert", "timestamp": train.timestamp.iloc[0],
                 "alert": {"signature": " KNOWN CVE-2017-0144 "},
                 "flow": {"start": train.flow_start.iloc[0], "pkts_toserver": 2,
                          "pkts_toclient": 2, "bytes_toserver": 600, "bytes_toclient": 400}}
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "model.joblib"
            joblib.dump(model, path)
            restored = joblib.load(path)
            np.testing.assert_array_equal(model.predict(train), restored.predict(train))
            result = predict_alerts(restored, [event])
        self.assertEqual(result.prediction.iloc[0], model.predict(train.iloc[:1])[0])
        self.assertEqual(model.named_steps["rf"].n_estimators, 100)
        self.assertTrue(predict_alerts(model, []).empty)


if __name__ == "__main__":
    unittest.main()
