"""Pengujian pytest sederhana untuk data, metrik dan parser dashboard."""
from io import StringIO
from pathlib import Path
import json

import numpy as np
import pandas as pd
import pytest

from app.utils import (MODEL_NAMES, calculate_metrics, confusion_table, infer_events,
                       parse_eve, read_oof, select_scope, signature_table)

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "data/processed/ablasi_tfidf/run_20261021"


@pytest.fixture(scope="module")
def oof():
    return read_oof(RUN / "oof_predictions.csv")


def test_read_actual_oof(oof):
    assert len(oof) == 68_221
    assert oof.alert_id.is_unique
    assert oof.signature_clean.nunique() == 105
    assert oof.label.value_counts().to_dict() == {"TP": 35_100, "FP": 33_121}
    assert len(select_scope(oof)) == 19_562
    assert len(signature_table(oof, "rf_text_numeric")) == 7


@pytest.mark.parametrize("scope", ["seven_mixed", "all_resolved"])
@pytest.mark.parametrize("model", list(MODEL_NAMES))
def test_metrics_match_saved_evaluation(oof, scope, model):
    reference = pd.read_csv(RUN / "metrics.csv")
    expected = reference.loc[reference.scope.eq(scope) & reference.fold.eq("pooled_oof") & reference.model.eq(model)].iloc[0]
    actual = calculate_metrics(select_scope(oof, target_only=scope == "seven_mixed"), model)
    for column in ["n", "n_TP", "n_FP", "accuracy", "balanced_accuracy", "macro_f1", "recall_TP", "fpr",
                   "positive_removed", "negative_retained", "negative_removed"]:
        assert actual[column] == pytest.approx(expected[column]), column


def test_target_ablation_counts_and_matrix(oof):
    target = select_scope(oof)
    numeric = calculate_metrics(target, "rf_numeric_only")
    combined = calculate_metrics(target, "rf_text_numeric")
    assert (numeric["positive_removed"], combined["positive_removed"]) == (34, 9)
    assert (numeric["negative_retained"], combined["negative_retained"]) == (22, 19)
    matrix = confusion_table(target, "rf_text_numeric")
    np.testing.assert_array_equal(matrix.to_numpy(), [[8263, 19], [9, 11271]])
    assert matrix.index.name == "Label Rujukan"
    assert matrix.columns.name == "Prediksi Model"


def test_metrics_distinguish_error_types():
    df = pd.DataFrame({"label": ["FP", "FP", "TP", "TP"], "prediction": ["FP", "TP", "FP", "TP"]})
    result = calculate_metrics(df, "prediction")
    assert result["accuracy"] == result["balanced_accuracy"] == result["recall_TP"] == .5
    assert result["positive_removed"] == result["negative_retained"] == 1
    only_negative = calculate_metrics(df.iloc[:2], "prediction")
    assert np.isnan(only_negative["recall_TP"]) and np.isnan(only_negative["balanced_accuracy"])
    with pytest.raises(ValueError, match="Tidak ada alert"):
        calculate_metrics(df.iloc[:0], "prediction")


@pytest.mark.parametrize("problem", ["duplicate", "unresolved", "prediction", "missing_column", "empty_signature", "fold"])
def test_reader_rejects_invalid_oof(tmp_path, oof, problem):
    sample = oof.head(2).copy()
    if problem == "duplicate":
        sample.loc[sample.index[1], "alert_id"] = sample.iloc[0].alert_id
    elif problem == "unresolved":
        sample.loc[sample.index[0], "label"] = "UNRESOLVED"
    elif problem == "prediction":
        sample.loc[sample.index[0], "rf_numeric_only"] = ""
    elif problem == "missing_column":
        sample = sample.drop(columns="rf_text_only")
    elif problem == "empty_signature":
        sample.loc[sample.index[0], "signature_clean"] = "  "
    else:
        sample.loc[sample.index[0], "fold"] = "0"
    path = tmp_path / "oof.csv"
    sample.to_csv(path, index=False)
    with pytest.raises(ValueError):
        read_oof(path)


def event(signature="Example alert"):
    return {"event_type": "alert", "timestamp": "2017-07-04T12:00:02Z",
            "alert": {"signature": signature},
            "flow": {"start": "2017-07-04T12:00:00Z", "pkts_toserver": 2, "pkts_toclient": 1,
                     "bytes_toserver": 200, "bytes_toclient": 50}}


def test_parser_rejects_final_flow_and_preserves_alert_snapshot():
    final_flow = {"event_type": "flow", "flow": {"pkts_toserver": 9999}}
    raw = "\n".join(json.dumps(row) for row in [final_flow, {"event_type": "stats"}, event()])
    events, lines, stats = parse_eve(StringIO(raw))
    assert lines == [3] and len(events) == 1
    assert events[0]["flow"]["pkts_toserver"] == 2
    assert stats["flow_rejected"] == stats["other_events"] == 1
    assert not stats["limited"]


@pytest.mark.parametrize("raw", ["", " \n ", "{bad json}", "[]", "{}",
                                  '{"event_type":"flow"}', json.dumps(event("  ")),
                                  '{"event_type":"alert","alert":null}',
                                  '{"event_type":"alert","alert":{"signature":"x"},"flow":[]}'])
def test_parser_rejects_empty_or_malformed_input(raw):
    with pytest.raises(ValueError):
        parse_eve(StringIO(raw))


def test_parser_reports_reading_limit():
    raw = json.dumps(event()) + "\n{not read}"
    events, lines, stats = parse_eve(StringIO(raw), max_alerts=1)
    assert len(events) == 1 and stats["limited"] and stats["lines_read"] == 1
    events, lines, stats = parse_eve(StringIO(raw), max_lines=1)
    assert len(events) == 1 and stats["limited"]


def test_inference_score_follows_selected_class_and_shared_features():
    class DummyModel:
        # Sengaja dibalik agar UI tidak mengasumsikan TP selalu kolom kedua.
        classes_ = np.array(["TP", "FP"])

        def predict(self, snapshots):
            assert snapshots.pkts_toserver.tolist() == [2, 2]
            assert "flow_id" not in snapshots and "label" not in snapshots
            return np.array(["TP", "FP"])

        def predict_proba(self, snapshots):
            return np.array([[.8, .2], [.3, .7]])

    result, numeric = infer_events(DummyModel(), [event(), event("Other alert")], [10, 20])
    assert result["Prediksi Triase"].tolist() == ["Positif", "Negatif"]
    assert result["Skor Model"].tolist() == [.8, .7]
    assert result["Antrean"].tolist() == ["Prioritas tinggi", "Prioritas rendah"]
    assert result["ID / Baris"].tolist() == ["Baris 10", "Baris 20"]
    assert numeric.shape == (2, 9)
    assert numeric.flow_age_seconds.tolist() == [2., 2.]
    assert numeric.bytes_per_packet_server.tolist() == [100., 100.]
    with pytest.raises(ValueError, match="event alert"):
        infer_events(DummyModel(), [{"event_type": "flow"}], [1])
