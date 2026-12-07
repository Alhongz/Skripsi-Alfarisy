"""Uji makna metrik dan pemisahan data, bukan pencocokan konstanta status."""
import unittest
import json
from pathlib import Path
import tempfile
from unittest.mock import patch

import pandas as pd

from src.evaluasi_flow import connection_groups, evaluate_flow_cv, triage_metrics
from src.tfidf import fit_tfidf
from src.audit_labeling_v2 import verify_sample_sources, audit_replay


class EvaluationTests(unittest.TestCase):
    def data(self):
        rows = []
        for i in range(20):
            for j in range(2):
                rows.append(dict(alert_id=f"a{i}-{j}", day="monday", flow_id=str(i),
                                 flow_group=f"monday:{i}", src_ip="192.0.2.1", src_port=str(1000+i),
                                 dest_ip="192.0.2.2", dest_port="80", proto="TCP", gt_refs=f"gt.csv:{i+2}",
                                 signature_clean=f"common unique{i}", label="TP" if i % 2 else "FP"))
        return pd.DataFrame(rows)

    def test_bidirectional_group_and_day(self):
        df = self.data().iloc[:2].copy()
        df.loc[1, ["src_ip", "src_port", "dest_ip", "dest_port"]] = ["192.0.2.2", "80", "192.0.2.1", "1000"]
        group = connection_groups(df)
        self.assertEqual(group.iloc[0], group.iloc[1])
        df.loc[1, "day"] = "tuesday"
        df.loc[1, "flow_group"] = "tuesday:0"
        self.assertEqual(connection_groups(df).nunique(), 2)

    def test_all_negative_prediction_is_unsafe(self):
        df = self.data()
        metrics = triage_metrics(df, ["FP"] * len(df))
        self.assertEqual(metrics["negative_reduction"], 1)
        self.assertEqual(metrics["positive_loss"], 1)
        self.assertEqual(metrics["fpr"], 0)
        self.assertEqual(metrics["balanced_accuracy"], 0.5)
        self.assertEqual(metrics["positive_flows_all_removed"], 10)

    def test_fold_learning_excludes_test_tokens_and_labels(self):
        def checked_fit(train, test):
            vec, xtr, xte = fit_tfidf(train, test)
            train_tokens = set(" ".join(train).split())
            test_only = set(" ".join(test).split()) - train_tokens
            self.assertTrue(test_only)
            self.assertFalse(test_only & set(vec.vocabulary_))
            return vec, xtr, xte

        with patch("src.evaluasi_flow.fit_tfidf", side_effect=checked_fit):
            folds, metrics, oof = evaluate_flow_cv(self.data(), "test")
        self.assertEqual(folds[["flow_overlap", "tuple_overlap", "gt_overlap"]].to_numpy().sum(), 0)
        self.assertFalse(oof.lookup_seen.any())
        for fold in range(1, 6):
            train = oof[oof.fold.ne(fold)]
            fallback = train.label.value_counts().reindex(["TP", "FP"], fill_value=0).idxmax()
            self.assertTrue(oof.loc[oof.fold.eq(fold), "lookup"].eq(fallback).all())
        self.assertEqual(oof.alert_id.nunique(), len(self.data()))

    def test_raw_sample_validation_catches_tuple_error(self):
        flow = {"reference": "test.csv:2", "start": "2017-07-06 17:28:00+00:00", "end": "2017-07-06 17:31:00+00:00"}
        sample = {"alert_id": "test:1", "raw_alert": {"timestamp": "2017-07-06T17:29:00+0000",
                  "src_ip": "192.0.2.1", "src_port": 1234, "dest_ip": "192.0.2.2", "dest_port": 80, "proto": "TCP"},
                  "candidate_flows": [flow], "nearest_nonmatching_flows": [],
                  "ground_truth_rows": [{"reference": "test.csv:2", "raw": {
                      "Timestamp": "6/7/2017 2:28", "Flow Duration": "120000000", "Protocol": "6",
                      "Source IP": "192.0.2.2", "Source Port": "80", "Destination IP": "192.0.2.1", "Destination Port": "1234"}}]}
        verify_sample_sources({"test:1": sample})
        self.assertEqual(sample["raw_candidate_rows_checked"], 1)
        sample["raw_alert"]["dest_port"] = 443
        with self.assertRaises(ValueError):
            verify_sample_sources({"test:1": sample})

    def test_replay_reset_and_pairs_are_not_many_to_many(self):
        def stats(uptime, packets):
            return {"event_type": "stats", "timestamp": "2026-10-12T10:00:00+0700",
                    "stats": {"uptime": uptime, "decoder": {"pkts": packets}, "detect": {"alert": 2}, "tcp": {}}}
        rows = []
        for line, flow in [(1, "a"), (2, "a"), (4, "b"), (5, "b")]:
            rows.append(dict(day="friday", eve_line=str(line), alert_id=f"friday:{line}", flow_group=flow,
                             timestamp="2017-07-07T13:00:00+0000", signature_id="1", signature="same", src_ip="192.0.2.1",
                             src_port="80", dest_ip="192.0.2.2", dest_port="1234", proto="TCP", pcap_cnt="7", label="FP"))
        with tempfile.TemporaryDirectory() as folder:
            project = Path(folder)
            (project / "data/eve_json").mkdir(parents=True)
            events = [{}, {}, stats(50, 100), {}, {}, stats(10, 100)]
            (project / "data/eve_json/eve_friday.json").write_text("\n".join(json.dumps(e) for e in events), encoding="utf-8")
            with patch("src.audit_labeling_v2.labeling.DAY_FILES", {"friday": []}):
                stat, pairs = audit_replay(project, pd.DataFrame(rows), project)
        self.assertEqual(stat.inferred_run.tolist(), [1, 2])
        self.assertEqual(len(pairs), 2)  # Dua alert berulang, bukan 2 x 2 pasangan.


if __name__ == "__main__":
    unittest.main()
