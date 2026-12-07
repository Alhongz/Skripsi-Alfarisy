"""Uji kasus yang dapat mengubah label, bukan sistem audit berkas."""
import json
from pathlib import Path
import tempfile
import unittest

import pandas as pd

from src.labeling import connection_key, parse_cic_timestamp, read_alerts, read_ground_truth, classify_alert, DAY_FILES, GT_COLUMNS


class LabelingTests(unittest.TestCase):
    def setUp(self):
        self.key = connection_key("192.168.10.8", 50000, "205.174.165.73", 444, "TCP")
        self.start = pd.Timestamp("2017-07-06 17:28:00+00:00")

    def flow(self, label="Infiltration", duration=120):
        return {"start": self.start, "end": self.start + pd.Timedelta(seconds=duration + 60),
                "core_start": self.start + pd.Timedelta(seconds=60),
                "core_end": self.start + pd.Timedelta(seconds=duration),
                "label": label, "reference": "contoh.csv:2"}

    def test_bidirectional_endpoints_and_protocol(self):
        self.assertEqual(self.key, connection_key("205.174.165.73", 444, "192.168.10.8", 50000, 6))
        self.assertNotEqual(self.key, connection_key("205.174.165.73", 50000, "192.168.10.8", 444, 6))
        self.assertNotEqual(self.key, connection_key("205.174.165.73", 444, "192.168.10.8", 50000, 17))
        self.assertIsNone(connection_key("192.168.10.8", None, "205.174.165.73", None, "ICMP"))

    def test_timestamp_pm_date_and_precision(self):
        time, precision = parse_cic_timestamp(pd.Series(["5/7/2017 3:12", "5/7/2017 10:05:03", "7/5/2017 3:12"]), "wednesday")
        self.assertEqual(str(time.iloc[0]), "2017-07-05 18:12:00+00:00")
        self.assertEqual(precision.tolist()[:2], [60, 1])
        self.assertTrue(pd.isna(time.iloc[2]))
        monday, _ = parse_cic_timestamp(pd.Series(["03/07/2017 01:05:03"]), "monday")
        self.assertEqual(str(monday.iloc[0]), "2017-07-03 16:05:03+00:00")

    def test_interval_boundaries_and_short_flows(self):
        index = {self.key: [self.flow()]}
        for seconds, label, quality in [(-1, "UNRESOLVED", "none"), (0, "TP", "timestamp_tolerance"),
                                         (60, "TP", "interval_core"), (120, "TP", "interval_core"),
                                         (179.9, "TP", "timestamp_tolerance"), (180, "UNRESOLVED", "none")]:
            result = classify_alert(self.start + pd.Timedelta(seconds=seconds), self.key, index, set())
            self.assertEqual((result["label"], result["match_quality"]), (label, quality))
        result = classify_alert(self.start, self.key, {self.key: [self.flow("BENIGN", 5)]}, set())
        self.assertEqual(result["label"], "FP")
        self.assertFalse(result["strict_eligible"])

    def test_conflicts_and_missing_evidence(self):
        time = self.start + pd.Timedelta(seconds=90)
        conflict = {self.key: [self.flow("BENIGN"), self.flow("Bot")]}
        self.assertEqual(classify_alert(time, self.key, conflict, set())["label"], "UNRESOLVED")
        attacks = {self.key: [self.flow("DDoS"), self.flow("Bot")]}
        result = classify_alert(time, self.key, attacks, set())
        self.assertEqual((result["label"], result["attack_type"]), ("TP", "AMBIGUOUS_ATTACK_TYPE"))
        self.assertEqual(classify_alert(time, self.key, {}, set())["label"], "UNRESOLVED")
        self.assertEqual(classify_alert(time, self.key, attacks, {self.key})["label"], "UNRESOLVED")

    def test_read_json_and_keep_alert_with_invalid_timestamp(self):
        event = {"event_type": "alert", "timestamp": "2017-07-04T18:53:43+0700", "alert": {"signature": "contoh"}, "flow_id": 9007199254740993}
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "eve.json"
            path.write_text(json.dumps(event) + "\nnot-json\n" + json.dumps(dict(event, timestamp="bad")), encoding="utf8")
            records = read_alerts(path, "tuesday")
        self.assertEqual(len(records), 2)
        self.assertTrue(pd.isna(records[1]["_time"]))
        self.assertEqual(records[0]["flow_id"], "9007199254740993")

    def test_negative_duration_quarantines_tuple(self):
        rows = [["192.168.10.8", 50000, "205.174.165.73", 444, 6, "4/7/2017 2:28", 120000000, "Infiltration"],
                ["192.168.10.8", 50000, "205.174.165.73", 444, 6, "4/7/2017 2:30", -1, "BENIGN"]]
        with tempfile.TemporaryDirectory() as folder:
            pd.DataFrame(rows, columns=GT_COLUMNS).to_csv(Path(folder) / DAY_FILES["tuesday"][0], index=False)
            index, invalid = read_ground_truth(folder, "tuesday", {self.key}, chunk_size=1)
        self.assertIn(self.key, invalid)
        self.assertEqual(len(index[self.key]), 1)


if __name__ == "__main__":
    unittest.main()
