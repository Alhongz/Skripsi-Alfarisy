"""Konservasi keputusan, keunikan OOF, dan kategori koneksi berpasangan."""
import pandas as pd
import pytest

from src.config import TARGET_SIGNATURES
from src.experiments.paired_connection_group import ALERT_CLASSES, SOURCE, run, summarize_pairs


@pytest.fixture
def synthetic():
    target, other = TARGET_SIGNATURES[0], "other rule"
    # A hanya membaik, B hanya memburuk, C campuran, D tanpa perubahan.
    return pd.DataFrame({
        "alert_id": [f"a{i}" for i in range(8)],
        "signature_clean": [target, other, target, other, target, target, target, other],
        "label": ["TP"] * 8,
        "fold": ["1", "1", "2", "2", "3", "3", "4", "4"],
        "connection_group": ["A", "A", "B", "B", "C", "C", "D", "D"],
        "rf_numeric_only": ["FP", "TP", "TP", "FP", "FP", "TP", "TP", "FP"],
        "rf_text_numeric": ["TP", "TP", "FP", "FP", "TP", "FP", "TP", "FP"],
    })


@pytest.mark.parametrize("scope", ["all_resolved", "seven_mixed"])
def test_categories_sum_to_all_alerts_in_scope(synthetic, scope):
    alerts, groups, summary = summarize_pairs(synthetic)
    expected = synthetic if scope == "all_resolved" else synthetic.loc[synthetic.signature_clean.isin(TARGET_SIGNATURES)]
    row = summary.set_index("scope").loc[scope]
    assert sum(int(row[name]) for name in ALERT_CLASSES) == len(expected)
    assert groups.loc[groups.scope.eq(scope), "n_alerts"].sum() == len(expected)


@pytest.mark.parametrize("scope", ["all_resolved", "seven_mixed"])
def test_every_alert_occurs_once_with_same_label_and_fold(synthetic, scope):
    alerts, _, _ = summarize_pairs(synthetic)
    actual = alerts.loc[alerts.scope.eq(scope)].set_index("alert_id")
    expected = synthetic if scope == "all_resolved" else synthetic.loc[synthetic.signature_clean.isin(TARGET_SIGNATURES)]
    assert actual.index.is_unique and set(actual.index) == set(expected.alert_id)
    for column in ["label", "fold", "connection_group", "rf_numeric_only", "rf_text_numeric"]:
        assert actual.loc[expected.alert_id, column].tolist() == expected[column].tolist()


def test_all_four_connection_categories(synthetic):
    alerts, groups, _ = summarize_pairs(synthetic)
    actual = groups.loc[groups.scope.eq("all_resolved")].set_index("connection_group")
    assert actual.group_decision.to_dict() == {"A": "improvement_only", "B": "worsening_only", "C": "mixed", "D": "unchanged"}
    assert actual.loc["C", ["improved", "worsened"]].tolist() == [1, 1]
    assert set(alerts.decision) == set(ALERT_CLASSES)


@pytest.mark.parametrize("problem", ["duplicate", "empty_group", "label", "prediction", "cross_fold"])
def test_rejects_unalignable_input(synthetic, problem):
    frame = synthetic.copy()
    if problem == "duplicate":frame.loc[1, "alert_id"] = frame.loc[0, "alert_id"]
    elif problem == "empty_group":frame.loc[0, "connection_group"] = ""
    elif problem == "label":frame.loc[0, "label"] = "UNRESOLVED"
    elif problem == "prediction":frame.loc[0, "rf_numeric_only"] = ""
    else:frame.loc[1, "fold"] = "5"
    with pytest.raises(ValueError):summarize_pairs(frame)


def test_writes_only_new_output_and_preserves_source(tmp_path, synthetic):
    source = tmp_path / "source.csv"
    synthetic.to_csv(source, index=False)
    before = source.read_bytes()
    output = tmp_path / "new_output"
    run(source, output)
    assert source.read_bytes() == before
    alerts = pd.read_csv(output / "paired_alert_decisions.csv")
    assert not alerts.duplicated(["scope", "alert_id"]).any()
    saved = (output / "paired_summary.csv").read_bytes()
    with pytest.raises(FileExistsError):run(source, output)
    assert (output / "paired_summary.csv").read_bytes() == saved


@pytest.mark.parametrize("scope", ["all_resolved", "seven_mixed"])
def test_real_oof_conserves_alerts_and_connection_partition(scope):
    frame = pd.read_csv(SOURCE, dtype=str, keep_default_na=False)
    alerts, groups, summary = summarize_pairs(frame)
    expected = frame if scope == "all_resolved" else frame.loc[frame.signature_clean.isin(TARGET_SIGNATURES)]
    selected = alerts.loc[alerts.scope.eq(scope)]
    row = summary.set_index("scope").loc[scope]
    assert selected.alert_id.is_unique
    assert set(selected.alert_id) == set(expected.alert_id)
    assert sum(int(row[name]) for name in ALERT_CLASSES) == len(expected)
    assert groups.loc[groups.scope.eq(scope), "n_alerts"].sum() == len(expected)
