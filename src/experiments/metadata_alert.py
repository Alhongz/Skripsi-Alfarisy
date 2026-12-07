"""Eksperimen fitur alert: teks, metadata, dan port pada fold audit yang sama.

Jalankan dari root repositori: python -m src.experiments.metadata_alert
Ini eksperimen sementara; tidak mengubah label, model, atau notebook lama.
"""

from datetime import datetime

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import OneHotEncoder

from src.evaluasi_flow import connection_groups, gt_references, triage_metrics
from src.random_forest import train_random_forest
from src.tfidf import TOKEN_PATTERN, fit_lookup


from src.config import ROOT
DATASET = ROOT / "data/processed/preprocessing_v2/dataset_alert_preprocessed_v2.csv"
OLD_OOF = ROOT / "data/processed/audit_evaluasi_v2_20261012/oof_predictions.csv"
DOMINANT = "dos prompt command error not recognized"

# Semua kombinasi ditetapkan sebelum melihat skor; parameter RF tetap sama.
FEATURE_SETS = {
    "rf_signature": ["signature_clean"],
    "rf_signature_meta": ["signature_clean", "category", "severity", "proto"],
    "rf_signature_port": ["signature_clean", "proto", "src_port_group", "dest_port_group"],
    "rf_signature_meta_port": ["signature_clean", "category", "severity", "proto", "src_port_group", "dest_port_group"],
    "rf_meta_port": ["category", "severity", "proto", "src_port_group", "dest_port_group"],
}
BASELINES = ["always_FP", "always_TP", "majority_train", "lookup", "lookup_context"]
CONTEXT = ["signature_clean", "proto", "src_port_group", "dest_port_group"]


def port_groups(series):
    """Port layanan rendah dipertahankan; port tinggi dibagi dua rentang tetap."""
    port = pd.to_numeric(series, errors="coerce")
    valid = port.between(0, 65535) & port.mod(1).eq(0)
    result = pd.Series("missing_or_invalid", index=series.index)
    low = valid & port.le(1023)
    result.loc[low] = "port_" + port.loc[low].astype(int).astype(str)
    result.loc[valid & port.between(1024, 49151)] = "port_1024_49151"
    result.loc[valid & port.ge(49152)] = "port_49152_65535"
    return result


def prepare_features(df):
    """Ambil daftar fitur yang diizinkan; label/hasil pencocokan GT tidak masuk."""
    features = df[["signature_clean", "category", "severity", "proto"]].copy()
    # Severity bersifat kategori; jarak angka 1, 2, 3 tidak diperlakukan numerik.
    features[["category", "severity", "proto"]] = features[["category", "severity", "proto"]].fillna("").replace("", "missing")
    features["src_port_group"] = port_groups(df.src_port)
    features["dest_port_group"] = port_groups(df.dest_port)
    return features


def make_encoder(columns):
    """TF-IDF untuk teks, one-hot untuk metadata; fit hanya pada fold train."""
    transformers = []
    if "signature_clean" in columns:
        vectorizer = TfidfVectorizer(
            lowercase=False, token_pattern=TOKEN_PATTERN, ngram_range=(1, 1),
            stop_words=None, min_df=1, max_df=1.0, max_features=None,
            use_idf=True, smooth_idf=True, sublinear_tf=False, norm="l2",
        )
        transformers.append(("text", vectorizer, "signature_clean"))
    categorical = [name for name in columns if name != "signature_clean"]
    if categorical:
        transformers.append(("metadata", OneHotEncoder(handle_unknown="ignore", sparse_output=True), categorical))
    return ColumnTransformer(transformers, remainder="drop", sparse_threshold=1.0)


def context_lookup(train, test, train_features, test_features):
    """Mayoritas per konteks; jika baru, kembali ke signature lalu mayoritas train."""
    lookup, fallback = fit_lookup(train)
    counts = train_features[CONTEXT].assign(label=train.label).groupby(CONTEXT + ["label"]).size().unstack(fill_value=0)
    table = counts.reindex(columns=["TP", "FP"], fill_value=0).idxmax(axis=1)
    prediction = table.reindex(pd.MultiIndex.from_frame(test_features[CONTEXT]))
    prediction.index = test.index
    known = prediction.notna()
    prediction = prediction.fillna(test.signature_clean.map(lookup)).fillna(fallback)
    return prediction, known


def load_inputs():
    # dtype=str menjaga ID flow/alert dan referensi baris tetap utuh.
    df = pd.read_csv(DATASET, dtype=str, keep_default_na=False)
    old = pd.read_csv(OLD_OOF, dtype=str, keep_default_na=False)
    if df.alert_id.duplicated().any() or not df.label.isin(["TP", "FP"]).all():
        raise ValueError("Eksperimen memerlukan ID unik dan label biner yang resolved.")
    if df.signature_clean.eq("").any() or df.signature_clean.isna().any():
        raise ValueError("Teks signature kosong perlu diperiksa sebelum eksperimen.")
    return df, old


def evaluate_scenario(df, old, scenario):
    """Bandingkan seluruh model pada keanggotaan fold audit yang sudah tersimpan."""
    df = df.reset_index(drop=True).copy()
    reference = old.loc[old.scenario.eq(scenario)].set_index("alert_id")
    if reference.index.duplicated().any() or set(reference.index) != set(df.alert_id):
        raise ValueError("Alert eksperimen berbeda dari eksperimen audit sebelumnya.")
    reference = reference.loc[df.alert_id].reset_index()
    if not reference.label.equals(df.label) or not reference.signature_clean.equals(df.signature_clean):
        raise ValueError("Label/teks berubah; hasil lama tidak dapat dibandingkan langsung.")
    groups = connection_groups(df)
    if not groups.equals(reference.connection_group):
        raise ValueError("Kelompok koneksi berbeda dari fold audit tersimpan.")
    fold_id = reference.fold.astype(int)
    if set(fold_id) != {1, 2, 3, 4, 5}:
        raise ValueError("Eksperimen ini memerlukan lima fold audit lengkap.")
    features = prepare_features(df)
    metric_rows, fold_rows, prediction_frames = [], [], []
    for fold in range(1, 6):
        train, test = df.loc[fold_id.ne(fold)], df.loc[fold_id.eq(fold)]
        train_features, test_features = features.loc[train.index], features.loc[test.index]
        overlap = {
            "flow_overlap": len(set(train.flow_group) & set(test.flow_group)),
            "connection_overlap": len(set(groups.loc[train.index]) & set(groups.loc[test.index])),
            "gt_overlap": len(gt_references(train) & gt_references(test)),
        }
        if any(overlap.values()) or train.label.nunique() != 2 or test.label.nunique() != 2:
            raise ValueError("Pemisahan grup/kelas tidak memadai untuk evaluasi ini.")
        lookup, fallback = fit_lookup(train)
        pred = test[["alert_id", "day", "flow_group", "signature_clean", "attack_type", "label"]].copy()
        pred["scenario"], pred["fold"] = scenario, fold
        pred["always_FP"], pred["always_TP"], pred["majority_train"] = "FP", "TP", fallback
        pred["lookup"] = test.signature_clean.map(lookup).fillna(fallback)
        pred["lookup_context"], context_seen = context_lookup(train, test, train_features, test_features)
        fold_info = {
            "scenario": scenario, "fold": fold, "train_n": len(train), "test_n": len(test),
            "test_TP": int(test.label.eq("TP").sum()), "test_FP": int(test.label.eq("FP").sum()),
            **overlap, "lookup_coverage": float(test.signature_clean.isin(lookup.index).mean()),
            "context_coverage": float(context_seen.mean()),
        }
        for name, columns in FEATURE_SETS.items():
            encoder = make_encoder(columns)
            # Tidak ada vocabulary, IDF, atau kategori yang dipelajari dari test.
            X_train = encoder.fit_transform(train_features[columns])
            X_test = encoder.transform(test_features[columns])
            model = train_random_forest(X_train, train.label)
            pred[name] = model.predict(X_test)
            fold_info[f"{name}_features"] = X_train.shape[1]
        # Membuktikan pembanding teks benar-benar sama, bukan sekadar skor mirip.
        old_test = reference.loc[test.index]
        same_rf = pred.rf_signature.eq(old_test.random_forest).all()
        same_lookup = pred.lookup.eq(old_test.lookup).all()
        if not same_rf or not same_lookup:
            raise ValueError("Prediksi pembanding berbeda dari audit; periksa sebelum menarik kesimpulan.")
        fold_info["text_baseline_reproduced"] = bool(same_rf and same_lookup)
        for name in BASELINES + list(FEATURE_SETS):
            metric_rows.append({"scenario": scenario, "fold": fold, "model": name, **triage_metrics(test, pred[name])})
        fold_rows.append(fold_info)
        prediction_frames.append(pred)
        print(f"{scenario}: fold {fold}/5 selesai; {len(test):,} alert test, overlap=0, baseline cocok.", flush=True)
    oof = pd.concat(prediction_frames).sort_index().reset_index(drop=True)
    if len(oof) != len(df) or oof.alert_id.duplicated().any():
        raise ValueError("Setiap alert harus muncul sebagai test tepat sekali.")
    for name in BASELINES + list(FEATURE_SETS):
        metric_rows.append({"scenario": scenario, "fold": "pooled_oof", "model": name, **triage_metrics(oof, oof[name])})
    return pd.DataFrame(metric_rows), pd.DataFrame(fold_rows), oof


def compare_signatures(oof):
    """Perubahan keputusan teks versus semua fitur, termasuk signature campuran."""
    rows = []
    for (scenario, signature), frame in oof.groupby(["scenario", "signature_clean"]):
        positive, negative = frame.label.eq("TP"), frame.label.eq("FP")
        rows.append({
            "scenario": scenario, "signature_clean": signature, "n": len(frame),
            "TP": int(positive.sum()), "FP": int(negative.sum()), "mixed": frame.label.nunique() == 2,
            "text_negative_removed": int((negative & frame.rf_signature.eq("FP")).sum()),
            "metadata_negative_removed": int((negative & frame.rf_signature_meta_port.eq("FP")).sum()),
            "text_positive_removed": int((positive & frame.rf_signature.eq("FP")).sum()),
            "metadata_positive_removed": int((positive & frame.rf_signature_meta_port.eq("FP")).sum()),
        })
    return pd.DataFrame(rows)


def run_experiment():
    df, old = load_inputs()
    # Keduanya dilaporkan; subset tidak dipilih berdasarkan mana skornya lebih tinggi.
    scenarios = {
        "lengkap": df,
        "tanpa_dominan": df.loc[~df.signature_clean.str.contains(DOMINANT, regex=False)],
    }
    results = [evaluate_scenario(frame, old, name) for name, frame in scenarios.items()]
    metrics = pd.concat([result[0] for result in results], ignore_index=True)
    folds = pd.concat([result[1] for result in results], ignore_index=True)
    oof = pd.concat([result[2] for result in results], ignore_index=True)
    # Direktori baru setiap run menjaga jejak hasil eksperimen sebelumnya.
    output = ROOT / "data/processed/eksperimen_metadata_v2" / datetime.now().strftime("run_%Y%m%d_%H%M%S_%f")
    output.mkdir(parents=True, exist_ok=False)
    metrics.to_csv(output / "metrics.csv", index=False)
    folds.to_csv(output / "folds.csv", index=False)
    oof.to_csv(output / "oof_predictions.csv", index=False)
    compare_signatures(oof).to_csv(output / "signature_comparison.csv", index=False)
    pooled = metrics.loc[metrics.fold.eq("pooled_oof")]
    print(pooled[["scenario", "model", "balanced_accuracy", "macro_f1", "recall_TP", "negative_removed", "positive_removed"]].to_string(index=False))
    print(f"\nHasil disimpan: {output}")
    print("Sementara: label asosiasi flow; dua replay Jumat belum tervalidasi. Tidak ada label/berkas lama ditimpa.")
    return output, metrics, folds, oof


if __name__ == "__main__":
    run_experiment()
