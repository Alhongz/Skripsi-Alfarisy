"""Ringkasan keputusan RF berpasangan tanpa melatih atau mengubah prediksi.

Jalankan dari root repositori dengan python -m src.experiments.paired_connection_group.
Folder keluaran harus baru; sumber OOF tidak pernah ditulis ulang.
"""
import argparse
from pathlib import Path

import pandas as pd

from src.config import ROOT, TARGET_SIGNATURES

SOURCE = ROOT / "data/processed/ablasi_tfidf/run_20261021/oof_predictions.csv"
OUTPUT = ROOT / "data/processed/ablasi_tfidf/paired_connection_group_20261028"
ALERT_CLASSES = ["improved", "worsened", "both_correct", "both_wrong"]
GROUP_CLASSES = ["improvement_only", "worsening_only", "mixed", "unchanged"]
REQUIRED = ["alert_id", "signature_clean", "label", "fold", "connection_group",
            "rf_numeric_only", "rf_text_numeric"]


def validate_predictions(frame):
    """Kedua prediksi harus melekat pada satu baris ID, label, dan fold yang sama."""
    missing = set(REQUIRED) - set(frame)
    if missing:
        raise ValueError(f"Kolom OOF tidak lengkap: {sorted(missing)}")
    if frame.empty or frame[REQUIRED].isna().any().any():
        raise ValueError("OOF kosong atau memiliki nilai wajib yang hilang.")
    for name in REQUIRED:
        if frame[name].astype(str).str.strip().eq("").any():
            raise ValueError(f"Nilai wajib kosong pada {name}.")
    if frame.alert_id.duplicated().any():
        raise ValueError("Setiap ID alert harus muncul tepat sekali pada sumber OOF.")
    for name in ["label", "rf_numeric_only", "rf_text_numeric"]:
        if not frame[name].isin(["TP", "FP"]).all():
            raise ValueError(f"Label atau prediksi bukan kelas biner pada {name}.")
    if not frame.fold.astype(str).isin(["1", "2", "3", "4", "5"]).all():
        raise ValueError("Fold harus merupakan salah satu dari lima fold sumber.")
    if frame.groupby("connection_group").fold.nunique().gt(1).any():
        raise ValueError("Satu kelompok koneksi menyeberangi fold OOF.")


def summarize_pairs(frame, target_signatures=TARGET_SIGNATURES):
    """Hitung kategori eksklusif per alert dan per kelompok pada setiap cakupan."""
    validate_predictions(frame)
    alert_tables, group_tables, summaries = [], [], []
    scopes = {"all_resolved": frame,
              "seven_mixed": frame.loc[frame.signature_clean.isin(target_signatures)]}
    for scope, selected in scopes.items():
        alerts = selected[REQUIRED].copy().reset_index(drop=True)
        numeric_ok = alerts.rf_numeric_only.eq(alerts.label)
        combined_ok = alerts.rf_text_numeric.eq(alerts.label)
        alerts["decision"] = "both_wrong"
        alerts.loc[numeric_ok & combined_ok, "decision"] = "both_correct"
        alerts.loc[~numeric_ok & combined_ok, "decision"] = "improved"
        alerts.loc[numeric_ok & ~combined_ok, "decision"] = "worsened"
        alerts.insert(0, "scope", scope)

        groups = (alerts.groupby(["connection_group", "fold", "decision"])
                  .size().unstack(fill_value=0)
                  .reindex(columns=ALERT_CLASSES, fill_value=0).reset_index())
        groups.columns.name = None
        groups["n_alerts"] = groups[ALERT_CLASSES].sum(axis=1)
        gain, loss = groups.improved.gt(0), groups.worsened.gt(0)
        groups["group_decision"] = "unchanged"
        groups.loc[gain & ~loss, "group_decision"] = "improvement_only"
        groups.loc[~gain & loss, "group_decision"] = "worsening_only"
        groups.loc[gain & loss, "group_decision"] = "mixed"
        groups.insert(0, "scope", scope)

        counts = alerts.decision.value_counts().reindex(ALERT_CLASSES, fill_value=0)
        group_counts = groups.group_decision.value_counts().reindex(GROUP_CLASSES, fill_value=0)
        if int(counts.sum()) != len(selected) or alerts.alert_id.duplicated().any():
            raise ValueError("Kategori atau identitas alert tidak mempertahankan seluruh cakupan.")
        if int(groups.n_alerts.sum()) != len(selected):
            raise ValueError("Agregasi koneksi mengubah jumlah alert.")
        summary = {"scope": scope, "n_alerts": len(alerts), "n_connection_groups": len(groups),
                   **{name: int(counts[name]) for name in ALERT_CLASSES},
                   **{"groups_" + name: int(group_counts[name]) for name in GROUP_CLASSES},
                   "groups_with_improvement": int(gain.sum()),
                   "groups_with_worsening": int(loss.sum()),
                   "max_improvements_per_group": int(groups.improved.max()) if len(groups) else 0,
                   "net_improvement": int(counts.improved - counts.worsened)}
        for label in ["TP", "FP"]:
            is_label = alerts.label.eq(label)
            summary["n_" + label] = int(is_label.sum())
            for decision in ["improved", "worsened"]:
                summary[decision + "_" + label] = int((is_label & alerts.decision.eq(decision)).sum())
        for model in ["rf_numeric_only", "rf_text_numeric"]:
            wrong = alerts[model].ne(alerts.label)
            summary[model + "_errors"] = int(wrong.sum())
            summary[model + "_positive_removed"] = int((wrong & alerts.label.eq("TP")).sum())
            summary[model + "_negative_retained"] = int((wrong & alerts.label.eq("FP")).sum())
        alert_tables.append(alerts)
        group_tables.append(groups)
        summaries.append(summary)
    return pd.concat(alert_tables, ignore_index=True), pd.concat(group_tables, ignore_index=True), pd.DataFrame(summaries)


def run(input_path=SOURCE, output_path=OUTPUT):
    frame = pd.read_csv(input_path, dtype=str, keep_default_na=False)
    alerts, groups, summary = summarize_pairs(frame)
    output_path = Path(output_path)
    output_path.mkdir(parents=True, exist_ok=False)
    alerts.to_csv(output_path / "paired_alert_decisions.csv", index=False)
    groups.to_csv(output_path / "paired_connection_groups.csv", index=False)
    summary.to_csv(output_path / "paired_summary.csv", index=False)
    lines = ["# Ringkasan jumlah absolut keputusan berpasangan", "",
             "Sumber dibaca tanpa melatih model, mengubah label, atau membentuk fold baru.", ""]
    for row in summary.to_dict("records"):
        lines += ["## " + row["scope"], "", "| Ukuran | Jumlah |", "|---|---:|"]
        lines += [f"| {name} | {value} |" for name, value in row.items() if name != "scope"]
        lines.append("")
    (output_path / "summary_absolute.md").write_text("\n".join(lines), encoding="utf-8")
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=SOURCE)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    arguments = parser.parse_args()
    print(run(arguments.input, arguments.output).to_string(index=False))
