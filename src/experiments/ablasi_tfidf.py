"""Ablasi teks TF-IDF pada fold pengembangan tetap; tidak mengganti model utama.

Jalankan dari root: python -m src.experiments.ablasi_tfidf
"""
import argparse
from datetime import datetime
from pathlib import Path
from time import perf_counter

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from src.config import DATA_DIR, N_SPLITS, ROOT, TARGET_SIGNATURES
from src.data import load_training
from src.evaluation import check_partition, fixed_fold_assignments
from src.evaluasi_flow import connection_groups
from src.features import FEATURE_COLUMNS, NUMERIC, build_features, make_encoder
from src.metrics import scores
from src.random_forest import make_random_forest
from src.tfidf import TOKEN_PATTERN

ARMS = ["rf_numeric_only", "rf_text_only", "rf_text_numeric"]
BASELINES = ["always_FP", "always_TP", "lookup_signature", "lookup_binned_numeric"]
MODELS = ARMS + BASELINES


def make_ablation_model(arm):
    """Algoritme/parameter RF tetap; hanya cabang input yang dibedakan."""
    if arm == "rf_numeric_only":
        encoder = ColumnTransformer([
            ("traffic", SimpleImputer(strategy="median", add_indicator=True,
                                      keep_empty_features=True), NUMERIC)
        ], remainder="drop", sparse_threshold=1.0)
    elif arm == "rf_text_only":
        encoder = ColumnTransformer([
            ("text", TfidfVectorizer(lowercase=False, token_pattern=TOKEN_PATTERN),
             "signature_clean")
        ], remainder="drop", sparse_threshold=1.0)
    elif arm == "rf_text_numeric":
        encoder = make_encoder()
    else:
        raise ValueError(f"Varian tidak dikenal: {arm}")
    return Pipeline([("features", encoder), ("rf", make_random_forest(n_jobs=1))])


def input_columns(arm):
    if arm == "rf_numeric_only":
        return NUMERIC
    if arm == "rf_text_only":
        return ["signature_clean"]
    return FEATURE_COLUMNS


def scopes(frame):
    """Target tujuh signature sudah ditentukan sebelum hasil ablasi dilihat."""
    yield "all_resolved", frame
    yield "seven_mixed", frame.loc[frame.signature_clean.isin(TARGET_SIGNATURES)]
    for signature in TARGET_SIGNATURES:
        yield signature, frame.loc[frame.signature_clean.eq(signature)]


def metric_rows(frame, fold):
    rows = []
    for scope, subset in scopes(frame):
        if subset.empty:
            continue
        for name in MODELS:
            values = scores(subset, subset[name])
            values["fpr"] = values["negative_retained"] / values["n_FP"] if values["n_FP"] else np.nan
            rows.append({"scope": scope, "fold": fold, "model": name, **values})
    return rows


def paired_rows(frame, fold):
    """Bandingkan keputusan pada alert yang sama, bukan hanya dua persentase."""
    rows = []
    for scope, subset in scopes(frame):
        if subset.empty:
            continue
        numeric_ok = subset.rf_numeric_only.eq(subset.label)
        combined_ok = subset.rf_text_numeric.eq(subset.label)
        gain = ~numeric_ok & combined_ok
        loss = numeric_ok & ~combined_ok
        rows.append({
            "scope": scope, "fold": fold, "n": len(subset),
            "both_correct": int((numeric_ok & combined_ok).sum()),
            "both_wrong": int((~numeric_ok & ~combined_ok).sum()),
            "fixed_by_combined": int(gain.sum()),
            "broken_by_combined": int(loss.sum()),
            "delta_accuracy_pp": 100 * (gain.sum() - loss.sum()) / len(subset),
        })
    return rows


def run_experiment(output=None):
    """Fit ulang tiga RF; median dan IDF dipelajari hanya dari train tiap fold."""
    df = load_training().reset_index(drop=True)
    folds, historical = fixed_fold_assignments(df)
    # Pembanding lookup adalah prediksi OOF tersimpan, bukan lookup full-fit.
    baseline = pd.read_csv(DATA_DIR / "oof_predictions.csv", dtype=str, keep_default_na=False)
    if baseline.alert_id.duplicated().any() or set(baseline.alert_id) != set(df.alert_id):
        raise ValueError("Pembanding utama tidak memakai ID dataset yang sama.")
    baseline = baseline.set_index("alert_id").loc[df.alert_id].reset_index()
    if not baseline.label.equals(df.label) or not baseline.fold.astype(int).equals(folds):
        raise ValueError("Label/fold pembanding berubah; hentikan perbandingan.")

    # Penurunan fitur deterministik boleh dilakukan sebelum CV: tidak belajar statistik.
    features = build_features(df)
    output = Path(output) if output else ROOT / "data/processed/ablasi_tfidf" / datetime.now().strftime("run_%Y%m%d_%H%M%S")
    output.mkdir(parents=True, exist_ok=False)  # Setiap run punya bukti sendiri.
    predictions, metrics, pairs, diagnostics = [], [], [], []
    for fold in range(1, N_SPLITS + 1):
        train, test = df.loc[folds.ne(fold)], df.loc[folds.eq(fold)]
        overlap = check_partition(train, test)
        pred = test[["alert_id", "day", "flow_group", "signature_clean", "label", "attack_type"]].copy()
        pred["fold"], pred["connection_group"] = fold, connection_groups(test)
        for name in BASELINES:
            pred[name] = baseline.loc[test.index, name]
        for arm in ARMS:
            # RF numerik benar-benar menerima sembilan kolom, tanpa string signature.
            columns = input_columns(arm)
            X_train, X_test = features.loc[train.index, columns], features.loc[test.index, columns]
            model = make_ablation_model(arm)
            start = perf_counter()
            model.fit(X_train, train.label)
            fit_seconds = perf_counter() - start
            start = perf_counter()
            pred[arm] = model.predict(X_test)
            predict_seconds = perf_counter() - start
            forest = model.named_steps["rf"]
            diagnostics.append({
                "fold": fold, "model": arm, "train_n": len(train), "test_n": len(test),
                "encoded_columns": forest.n_features_in_,
                "candidate_features_per_split": forest.estimators_[0].max_features_,
                "fit_seconds": fit_seconds, "predict_batch_seconds": predict_seconds,
                **overlap,
            })
            print(f"Fold {fold} {arm}: {forest.n_features_in_} kolom, fit {fit_seconds:.2f}s", flush=True)
        # Kontrol gabungan harus mereproduksi prediksi sebelum ablasi.
        if not pred.rf_text_numeric.eq(historical.loc[test.index, "rf_numeric"]).all():
            raise ValueError("Kontrol gabungan berbeda dari referensi; periksa sebelum menyimpulkan.")
        if not pred.rf_text_numeric.eq(baseline.loc[test.index, "rf_context"]).all():
            raise ValueError("Kontrol gabungan berbeda dari pipeline utama.")
        predictions.append(pred)
        metrics.extend(metric_rows(pred, fold))
        pairs.extend(paired_rows(pred, fold))
    oof = pd.concat(predictions).sort_index().reset_index(drop=True)
    if len(oof) != len(df) or oof.alert_id.duplicated().any():
        raise ValueError("Setiap alert harus menjadi test tepat satu kali.")
    metrics.extend(metric_rows(oof, "pooled_oof"))
    pairs.extend(paired_rows(oof, "pooled_oof"))
    metrics = pd.DataFrame(metrics)
    oof.to_csv(output / "oof_predictions.csv", index=False)
    metrics.to_csv(output / "metrics.csv", index=False)
    pd.DataFrame(pairs).to_csv(output / "paired_comparison.csv", index=False)
    pd.DataFrame(diagnostics).to_csv(output / "fold_diagnostics.csv", index=False)
    print(f"Hasil baru: {output}", flush=True)
    return output, metrics, oof


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Folder baru; folder yang sudah ada tidak ditimpa.")
    args = parser.parse_args()
    run_experiment(args.output)
