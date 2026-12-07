"""Uji konteks trafik pada tujuh signature campuran, tanpa menimpa artefak lama.

python -m src.experiments.pola_trafik --prepare-only
python -m src.experiments.pola_trafik --data-dir data/processed/eksperimen_trafik_v3/run_...
Tanpa argumen: persiapan sumber lalu evaluasi, dengan output direktori baru.
"""

import argparse
from datetime import datetime
from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.preprocessing import OneHotEncoder

from src import labeling
from src.preprocessing import normalize_signature
from src.evaluasi_flow import connection_groups, gt_references
from src.random_forest import train_random_forest
from src.tfidf import TOKEN_PATTERN, fit_lookup
from src.experiments.metadata_alert import prepare_features, context_lookup


from src.config import ROOT, TARGET_SIGNATURES
from src.data import read_source, eve_path
from src.metrics import scores
from src.features import COUNTERS, NUMERIC, build_features as context_features
META = ["category", "severity", "proto", "src_port_group", "dest_port_group"]
APP = ["app_proto", "direction"]
# Lima kombinasi diputuskan sebelum melihat hasil test. Tidak ada pencarian parameter.
FEATURE_SETS = {
    "rf_text": ["signature_clean"],
    "rf_metadata": ["signature_clean"] + META,
    "rf_app": ["signature_clean"] + META + APP,
    "rf_numeric": ["signature_clean"] + NUMERIC,
    "rf_traffic": ["signature_clean"] + META + APP + NUMERIC,
}
BASELINES = ["always_FP", "always_TP", "lookup", "lookup_context"]
# Tujuh target berasal dari pertanyaan/temuan sebelumnya, bukan dipilih dari hasil eksperimen.


def build_features(df):
    """Eksperimen historis menambahkan kategori; sembilan angka memakai rumus utama."""
    features = prepare_features(df)
    features[APP] = df[APP].fillna("").replace("", "missing")
    context = context_features(df)
    features[NUMERIC] = context[NUMERIC]
    return features


def prepare_dataset():
    """Pertahankan label Senin–Kamis, label ulang sumber Jumat baru dengan aturan v2."""
    output = ROOT / "data/processed/eksperimen_trafik_v3" / datetime.now().strftime("run_%Y%m%d_%H%M%S_%f")
    output.mkdir(parents=True, exist_ok=False)
    old = pd.read_csv(ROOT / "data/processed/labeling_v2/dataset_alert_labeled_v2.csv", dtype=str, keep_default_na=False)
    frames, stats, source_rows = [], [], []
    for day in labeling.DAY_FILES:
        filename = eve_path(day).name
        raw, source_stats, types = read_source(ROOT / "data/eve_json" / filename, day)
        stats.extend(source_stats)
        if day != "friday":
            stored = old.loc[old.day.eq(day)].set_index("alert_id")
            current = raw.set_index("alert_id")
            shared = [c for c in current.columns if c in stored.columns]
            if set(current.index) != set(stored.index) or not current[shared].equals(stored.loc[current.index, shared]):
                raise ValueError(f"Sumber {day} tidak sama dengan artefak label; jangan pakai label lama tanpa audit.")
            labeled = raw.merge(stored.drop(columns=shared), left_on="alert_id", right_index=True, validate="one_to_one")
        else:
            keys = [labeling.connection_key(*row) for row in raw[["src_ip", "src_port", "dest_ip", "dest_port", "proto"]].itertuples(index=False, name=None)]
            index, invalid_keys = labeling.read_ground_truth(ROOT / "data/ground_truth/TrafficLabelling", day, {k for k in keys if k is not None})
            times = pd.to_datetime(raw.timestamp, utc=True, format="mixed", errors="coerce")
            times = times.where(times.dt.tz_convert("America/Halifax").dt.strftime("%Y-%m-%d").eq(labeling.DATES[day]))
            decisions = [labeling.classify_alert(t, key, index, invalid_keys) for t, key in zip(times, keys)]
            labeled = pd.concat([raw, pd.DataFrame(decisions)], axis=1)
            labeled["timestamp_utc"] = times.astype(str).replace("NaT", "")
            labeled["flow_group"] = "friday:" + labeled.flow_id
            labeled.loc[labeled.flow_id.eq(""), "flow_group"] = labeled.alert_id
            empty_text = labeled.signature.str.strip().eq("")
            labeled.loc[empty_text, ["training_eligible", "strict_eligible"]] = False
            # Perubahan sumber dilacak; label lama tidak dipindahkan ke baris Jumat baru.
            identity = ["timestamp", "pcap_cnt", "signature_id", "src_ip", "src_port", "dest_ip", "dest_port", "proto"]
            prior = old.loc[old.day.eq(day)].groupby(identity).agg(
                old_alert_ids=("alert_id", lambda x: " | ".join(x)),
                old_label_set=("label", lambda x: " | ".join(sorted(set(x)))),
            ).reset_index()
            lineage = labeled[["alert_id", "label"] + identity].merge(prior, how="left", on=identity, validate="many_to_one")
            lineage.to_csv(output / "friday_lineage.csv", index=False)
        labeled["signature_clean"] = normalize_signature(labeled.signature)
        frames.append(labeled)
        identity = ["timestamp", "pcap_cnt", "signature_id", "src_ip", "src_port", "dest_ip", "dest_port", "proto"]
        repeated = raw.groupby(identity).flow_id.nunique().gt(1).sum()
        source_rows.append({"day": day, "source_file": filename, "alerts": len(raw),
                            "inferred_runs": source_stats[-1]["inferred_run"] if source_stats else 0,
                            "last_stats_alerts": source_stats[-1]["detect_alerts"] if source_stats else None,
                            "identity_with_multiple_flow_ids": int(repeated),
                            "invalid_json": 0, "flow_events_not_used_as_features": types["flow"]})
        print(f"Label {day}: {labeled.label.value_counts().to_dict()}", flush=True)
    full = pd.concat(frames, ignore_index=True).fillna("")
    if full.alert_id.duplicated().any():
        raise ValueError("ID alert tidak unik.")
    full.to_csv(output / "dataset_snapshot_labeled.csv", index=False)
    pd.DataFrame(stats).to_csv(output / "source_stats.csv", index=False)
    pd.DataFrame(source_rows).to_csv(output / "source_summary.csv", index=False)
    resolved = full.loc[full.label.isin(["TP", "FP"]) & full.training_eligible.astype(str).str.lower().eq("true")].copy()
    features = build_features(resolved)
    pd.DataFrame({"missing": features.isna().sum(), "unique": features.nunique()}).to_csv(output / "feature_quality.csv", index_label="feature")
    print(f"Persiapan selesai: {len(full):,} alert, {len(resolved):,} resolved. {output}", flush=True)
    return output


def make_encoder(columns):
    """Imputasi numerik, kategori, dan IDF dipelajari kembali per fold train."""
    transformers = [("text", TfidfVectorizer(lowercase=False, token_pattern=TOKEN_PATTERN), "signature_clean")]
    numeric = [name for name in columns if name in NUMERIC]
    categorical = [name for name in columns if name not in NUMERIC + ["signature_clean"]]
    if categorical:
        transformers.append(("metadata", OneHotEncoder(handle_unknown="ignore", sparse_output=True), categorical))
    if numeric:
        transformers.append(("traffic", SimpleImputer(strategy="median", add_indicator=True, keep_empty_features=True), numeric))
    return ColumnTransformer(transformers, remainder="drop", sparse_threshold=1.0)


def metric_rows(frame, fold):
    rows = []
    subsets = {"all_resolved": frame, "seven_mixed": frame.loc[frame.signature_clean.isin(TARGET_SIGNATURES)]}
    subsets.update({sig: frame.loc[frame.signature_clean.eq(sig)] for sig in TARGET_SIGNATURES})
    for scope, subset in subsets.items():
        if subset.empty:
            continue
        for name in BASELINES + list(FEATURE_SETS):
            rows.append({"scope": scope, "fold": fold, "model": name, **scores(subset, subset[name])})
    return rows


def evaluate(output):
    """Latih pada semua resolved; fokus laporan pada tujuh signature yang ditetapkan."""
    if (output / "metrics.csv").exists():
        raise FileExistsError("Hasil evaluasi sudah ada. Jalankan persiapan baru untuk eksperimen baru.")
    full = pd.read_csv(output / "dataset_snapshot_labeled.csv", dtype=str, keep_default_na=False)
    df = full.loc[full.label.isin(["TP", "FP"]) & full.training_eligible.str.lower().eq("true")].reset_index(drop=True)
    features = build_features(df)
    groups = connection_groups(df)
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    target = df.signature_clean.isin(TARGET_SIGNATURES)
    # Stratifikasi juga memperhatikan kelompok target agar setiap fold dapat menilai kedua kelasnya.
    # Strata hanya untuk split, tidak pernah menjadi fitur model.
    strata = df.label + target.map({True: "_target", False: "_other"})
    fold_rows, metric_records, predictions = [], [], []
    for fold, (tr, te) in enumerate(splitter.split(df, strata, groups), 1):
        train, test = df.iloc[tr], df.iloc[te]
        Xtr, Xte = features.iloc[tr], features.iloc[te]
        overlaps = {
            "flow_overlap": len(set(train.flow_group) & set(test.flow_group)),
            "connection_overlap": len(set(groups.iloc[tr]) & set(groups.iloc[te])),
            "gt_overlap": len(gt_references(train) & gt_references(test)),
        }
        if any(overlaps.values()) or train.label.nunique() != 2 or test.label.nunique() != 2:
            raise ValueError("Pemisahan koneksi/kandidat label atau kelas fold bermasalah.")
        target_train = train.loc[train.signature_clean.isin(TARGET_SIGNATURES)]
        target_test = test.loc[test.signature_clean.isin(TARGET_SIGNATURES)]
        if target_train.label.nunique() != 2 or target_test.label.nunique() != 2:
            raise ValueError("Kelompok tujuh signature harus memuat TP dan FP pada tiap fold.")
        pred = test[["alert_id", "day", "source_file", "eve_line", "flow_group", "signature_clean", "label", "attack_type"]].copy()
        pred["fold"] = fold
        pred["connection_group"] = groups.iloc[te]
        lookup, fallback = fit_lookup(train)
        pred["always_FP"], pred["always_TP"] = "FP", "TP"
        pred["lookup"] = test.signature_clean.map(lookup).fillna(fallback)
        pred["lookup_context"], known = context_lookup(train, test, Xtr, Xte)
        info = {"fold": fold, "train_n": len(train), "test_n": len(test),
                "test_TP": int(test.label.eq("TP").sum()), "test_FP": int(test.label.eq("FP").sum()),
                "target_test_TP": int(target_test.label.eq("TP").sum()),
                "target_test_FP": int(target_test.label.eq("FP").sum()),
                **overlaps, "context_lookup_coverage": float(known.mean())}
        for name, columns in FEATURE_SETS.items():
            encoder = make_encoder(columns)
            matrix_train = encoder.fit_transform(Xtr[columns])
            matrix_test = encoder.transform(Xte[columns])
            model = train_random_forest(matrix_train, train.label)
            pred[name] = model.predict(matrix_test)
            info[name + "_features"] = matrix_train.shape[1]
        fold_rows.append(info)
        predictions.append(pred)
        metric_records.extend(metric_rows(pred, fold))
        print(f"Fold {fold}/5 selesai; train={len(train):,}, test={len(test):,}; overlap flow/koneksi/GT=0.", flush=True)
    oof = pd.concat(predictions).sort_index().reset_index(drop=True)
    if len(oof) != len(df) or oof.alert_id.duplicated().any():
        raise ValueError("Alert harus menjadi test tepat satu kali.")
    metric_records.extend(metric_rows(oof, "pooled_oof"))
    metrics = pd.DataFrame(metric_records)
    metrics.to_csv(output / "metrics.csv", index=False)
    pd.DataFrame(fold_rows).to_csv(output / "folds.csv", index=False)
    oof.to_csv(output / "oof_predictions.csv", index=False)
    summary = metrics.loc[metrics.fold.eq("pooled_oof") & metrics.scope.eq("seven_mixed")]
    print(summary[["model", "accuracy", "balanced_accuracy", "macro_f1", "recall_TP", "negative_removed", "positive_removed"]].to_string(index=False))
    print(f"Hasil: {output}", flush=True)
    return metrics, oof


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--data-dir", type=Path)
    args = parser.parse_args()
    directory = args.data_dir or prepare_dataset()
    if not args.prepare_only:
        evaluate(directory)
