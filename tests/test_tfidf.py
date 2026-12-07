"""Uji pemisahan signature, lookup, token keamanan, dan batas pembelajaran IDF."""
import unittest

import numpy as np
import pandas as pd

from src.tfidf import fit_lookup, fit_tfidf, split_data


class TfidfTests(unittest.TestCase):
    def test_signature_groups_and_alerts_do_not_cross_split(self):
        df = pd.DataFrame({
            "alert_id": [f"alert:{i}" for i in range(30)],
            "signature_clean": [f"rule {i // 3}" for i in range(30)],
            "label": ["TP", "FP"] * 15,
        })
        splits = split_data(df)
        for name, (train, test) in splits.items():
            self.assertTrue(set(train.alert_id).isdisjoint(test.alert_id))
            self.assertEqual(set(train.alert_id) | set(test.alert_id), set(df.alert_id))
            if name == "signature":
                self.assertTrue(set(train.signature_clean).isdisjoint(test.signature_clean))
                self.assertEqual(test.signature_clean.nunique(), 2)

    def test_lookup_majority_tie_and_unseen_signature(self):
        train = pd.DataFrame({
            "signature_clean": ["mixed"] * 3 + ["tied"] * 2 + ["benign"],
            "label": ["TP", "TP", "FP", "TP", "FP", "FP"],
        })
        lookup, fallback = fit_lookup(train)
        self.assertEqual(lookup.to_dict(), {"benign": "FP", "mixed": "TP", "tied": "TP"})
        self.assertEqual(fallback, "TP")
        # Baris train tambahan membuat mayoritas global FP; teks baru memakai FP.
        train.loc[len(train)] = ["benign", "FP"]
        lookup, fallback = fit_lookup(train)
        prediction = pd.Series(["mixed", "unseen"]).map(lookup).fillna(fallback)
        self.assertEqual(prediction.tolist(), ["TP", "FP"])
        self.assertNotIn("unseen", lookup.index)

    def test_security_identifiers_negation_and_single_characters(self):
        text = "not cve-2017-0144 tls 1.2 ms17-010 foo_bar 5 http/1.1 - end."
        vectorizer, _, _ = fit_tfidf([text], [text])
        self.assertEqual(vectorizer.build_analyzer()(text),
                         ["not", "cve-2017-0144", "tls", "1.2", "ms17-010", "foo_bar",
                          "5", "http", "1.1", "end"])

    def test_test_only_token_cannot_enter_vocabulary_or_idf(self):
        train = ["shared alpha", "shared beta", "shared alpha"]
        test = ["testonly shared", "testonly"]
        vectorizer, X_train, X_test = fit_tfidf(train, test)
        self.assertNotIn("testonly", vectorizer.vocabulary_)
        self.assertEqual(X_train.shape, (3, 3))
        self.assertEqual(X_test.shape, (2, 3))
        self.assertEqual(X_test[1].nnz, 0)
        # n=3 dokumen train; 'alpha' muncul di dua dokumen, bukan frekuensi test.
        self.assertAlmostEqual(vectorizer.idf_[vectorizer.vocabulary_["alpha"]], np.log(4 / 3) + 1)
        self.assertAlmostEqual(vectorizer.idf_[vectorizer.vocabulary_["shared"]], 1.0)
        np.testing.assert_allclose(np.asarray(X_train.multiply(X_train).sum(axis=1)).ravel(), 1.0)


if __name__ == "__main__":
    unittest.main()
