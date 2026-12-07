"""Pengujian singkat untuk menjaga makna teks dan target saat revisi kode."""
import unittest

import pandas as pd

from src.preprocessing import normalize_signature, preprocess_frame


class PreprocessingTests(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame({
            "alert_id": ["monday:1", "monday:2"],
            "signature": ["ET Not recognized: CVE-2017-0144", "ET Not recognized: CVE-2017-0144"],
            "label": ["TP", "FP"], "training_eligible": [True, " true "],
        })

    def test_preserve_words_punctuation_and_numbers(self):
        text = pd.Series(["\tET Not recognized: CVE-2017-0144\u00a0 TLS 1.2 \n"])
        self.assertEqual(normalize_signature(text).iloc[0], "et not recognized: cve-2017-0144 tls 1.2")

    def test_keep_rows_labels_and_raw_text(self):
        result = preprocess_frame(self.df)
        pd.testing.assert_frame_equal(result[self.df.columns], self.df)
        self.assertEqual(result.columns.tolist(), self.df.columns.tolist() + ["signature_clean"])

    def test_reject_missing_text_duplicate_id_or_unresolved(self):
        for column, value in [("signature", None), ("signature", " "),
                              ("alert_id", "monday:2"), ("label", "UNRESOLVED"),
                              ("training_eligible", False)]:
            with self.subTest(column=column, value=value):
                df = self.df.copy()
                df.loc[0, column] = value
                with self.assertRaises(ValueError):
                    preprocess_frame(df)


if __name__ == "__main__":
    unittest.main()
