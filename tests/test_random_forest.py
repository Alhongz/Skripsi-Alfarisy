"""Uji arah metrik dan pemakaian kembali pipeline yang sudah dilatih."""
import unittest

import numpy as np
from sklearn.pipeline import Pipeline

from src.random_forest import classification_metrics, train_random_forest
from src.tfidf import fit_tfidf


class RandomForestTests(unittest.TestCase):
    def test_metrics_distinguish_dataset_labels_from_error_types(self):
        actual = ["TP", "TP", "TP", "FP", "FP", "FP"]
        predicted = ["TP", "TP", "FP", "TP", "FP", "FP"]
        scores = classification_metrics(actual, predicted)
        self.assertAlmostEqual(scores["recall_TP"], 2 / 3)
        self.assertAlmostEqual(scores["recall_FP"], 2 / 3)
        self.assertEqual(scores["aktual_TP_prediksi_FP"], 1)
        self.assertEqual(scores["aktual_FP_prediksi_TP"], 1)
        all_tp = classification_metrics(actual, ["TP"] * 6)
        self.assertEqual(all_tp["recall_TP"], 1)
        self.assertEqual(all_tp["recall_FP"], 0)
        self.assertEqual(all_tp["precision_FP"], 0)
        self.assertEqual(all_tp["balanced_accuracy"], 0.5)

    def test_fitted_pipeline_matches_sparse_predictions_without_test_fit(self):
        train_text = ["malware exploit"] * 10 + ["normal session"] * 10
        test_text = ["malware testonly", "normal testonly"]
        vectorizer, X_train, X_test = fit_tfidf(train_text, test_text)
        idf_before = vectorizer.idf_.copy()
        model = train_random_forest(X_train, ["TP"] * 10 + ["FP"] * 10)
        pipeline = Pipeline([("tfidf", vectorizer), ("random_forest", model)])
        np.testing.assert_array_equal(pipeline.predict(test_text), model.predict(X_test))
        np.testing.assert_allclose(pipeline.predict_proba(test_text), model.predict_proba(X_test))
        np.testing.assert_array_equal(vectorizer.idf_, idf_before)
        self.assertNotIn("testonly", vectorizer.vocabulary_)


if __name__ == "__main__":
    unittest.main()
