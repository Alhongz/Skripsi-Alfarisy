"""Evaluasi pengembangan pada fold koneksi tetap; tidak menilai model full-fit."""
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from src.baselines import fit_numeric_lookup, predict_lookup
from src.config import DATA_DIR, N_SPLITS, RANDOM_STATE, REFERENCE_DIR, TARGET_SIGNATURES
from src.evaluasi_flow import connection_groups, gt_references
from src.features import INPUT_COLUMNS, build_features
from src.metrics import scores
from src.modeling import make_pipeline
from src.tfidf import fit_lookup

MODELS = ["always_FP", "always_TP", "lookup_signature", "lookup_binned_numeric", "rf_context"]


def create_fold_assignments(df):
    """Reproduksi rancangan SGKF yang sudah disepakati, bukan pencarian split terbaik."""
    groups = connection_groups(df)
    target = df.signature_clean.isin(TARGET_SIGNATURES)
    strata = df.label + target.map({True: "_target", False: "_other"})
    cv = StratifiedGroupKFold(n_splits=N_SPLITS, shuffle=True, random_state=RANDOM_STATE)
    folds = pd.Series(0, index=df.index, dtype=int)
    for fold, (_, test) in enumerate(cv.split(df, strata, groups), 1):
        folds.iloc[test] = fold
    return folds


def fixed_fold_assignments(df):
    """Gunakan keanggotaan v3; algoritme sekarang harus menghasilkan fold yang sama."""
    reference = pd.read_csv(REFERENCE_DIR / "oof_predictions.csv", dtype=str, keep_default_na=False)
    if reference.alert_id.duplicated().any() or df.alert_id.duplicated().any() or set(reference.alert_id) != set(df.alert_id):
        raise ValueError("ID dataset berbeda dari fold yang dibekukan.")
    reference = reference.set_index("alert_id").loc[df.alert_id].reset_index()
    if not reference.label.equals(df.label) or not reference.signature_clean.equals(df.signature_clean.astype(str)):
        raise ValueError("Label/teks berubah dari evaluasi pengembangan sebelumnya.")
    folds = reference.fold.astype(int)
    if not connection_groups(df).equals(reference.connection_group):
        raise ValueError("Identitas koneksi berubah.")
    if not np.array_equal(create_fold_assignments(df), folds):
        raise ValueError("SGKF tidak mereproduksi fold tersimpan; jangan membuat split pengganti diam-diam.")
    return folds, reference


def check_partition(train, test):
    """IP hanya membentuk kelompok audit, tidak pernah diberikan kepada estimator."""
    overlaps = {
        "flow_overlap": len(set(train.flow_group) & set(test.flow_group)),
        "connection_overlap": len(set(connection_groups(train)) & set(connection_groups(test))),
        "gt_overlap": len(gt_references(train) & gt_references(test)),
    }
    if any(overlaps.values()):
        raise ValueError(f"Ada kebocoran unit data: {overlaps}")
    if train.label.nunique() != 2 or test.label.nunique() != 2:
        raise ValueError("Train/test harus memuat kedua kelas untuk metrik yang digunakan.")
    return overlaps


def metric_rows(frame, fold):
    subsets = {"all_resolved": frame,
               "seven_mixed": frame.loc[frame.signature_clean.isin(TARGET_SIGNATURES)]}
    subsets.update({s: frame.loc[frame.signature_clean.eq(s)] for s in TARGET_SIGNATURES})
    rows = []
    for scope, subset in subsets.items():
        if subset.empty:
            continue
        for name in MODELS:
            values = scores(subset, subset[name])
            values["fpr"] = values["negative_retained"] / values["n_FP"] if values["n_FP"] else np.nan
            rows.append({"scope": scope, "fold": fold, "model": name, **values})
    return rows


def evaluate(df, output=DATA_DIR):
    df = df.reset_index(drop=True)
    folds, reference = fixed_fold_assignments(df)
    features = build_features(df)  # Deterministik; tidak belajar median atau IDF.
    predictions, summaries, metrics = [], [], []
    for fold in range(1, N_SPLITS + 1):
        train, test = df.loc[folds.ne(fold)], df.loc[folds.eq(fold)]
        overlap = check_partition(train, test)
        target_test = test.loc[test.signature_clean.isin(TARGET_SIGNATURES)]
        if target_test.label.nunique() != 2:
            raise ValueError("Target tujuh signature harus memiliki kedua kelas di setiap fold.")
        pred = test[["alert_id", "day", "flow_group", "signature_clean", "label", "attack_type"]].copy()
        pred["fold"], pred["connection_group"] = fold, connection_groups(test)
        pred["always_FP"], pred["always_TP"] = "FP", "TP"
        lookup, fallback = fit_lookup(train)
        pred["lookup_signature"] = test.signature_clean.map(lookup).fillna(fallback)
        numeric_lookup = fit_numeric_lookup(features.loc[train.index], train.label, binned=True)
        pred["lookup_binned_numeric"], _ = predict_lookup(numeric_lookup, features.loc[test.index])
        # Pipeline baru setiap fold: IDF, median, dan RF tidak menerima data test saat fit.
        pipeline = make_pipeline().fit(train[INPUT_COLUMNS], train.label)
        pred["rf_context"] = pipeline.predict(test[INPUT_COLUMNS])
        if not pred.rf_context.eq(reference.loc[test.index, "rf_numeric"]).all():
            raise ValueError("Refactoring mengubah prediksi RF; periksa sebelum menyimpan hasil.")
        predictions.append(pred)
        metrics.extend(metric_rows(pred, fold))
        summaries.append({"fold": fold, "train_n": len(train), "test_n": len(test),
                          "test_TP": int(test.label.eq("TP").sum()), "test_FP": int(test.label.eq("FP").sum()),
                          "target_TP": int(target_test.label.eq("TP").sum()),
                          "target_FP": int(target_test.label.eq("FP").sum()), **overlap})
        print(f"Fold {fold}: overlap nol; prediksi RF sama dengan v3.", flush=True)
    oof = pd.concat(predictions).sort_index().reset_index(drop=True)
    if len(oof) != len(df) or oof.alert_id.duplicated().any():
        raise ValueError("Setiap alert harus menjadi test tepat satu kali.")
    metrics.extend(metric_rows(oof, "pooled_oof"))
    metrics = pd.DataFrame(metrics)
    output.mkdir(parents=True, exist_ok=True)
    oof[["alert_id", "fold", "connection_group"]].to_csv(output / "fold_assignments.csv", index=False)
    pd.DataFrame(summaries).to_csv(output / "fold_summary.csv", index=False)
    oof.to_csv(output / "oof_predictions.csv", index=False)
    metrics.to_csv(output / "metrics.csv", index=False)
    return metrics, oof
