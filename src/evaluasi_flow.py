"""Evaluasi tetap dengan kelompok koneksi, tanpa pemilihan parameter dari test."""

import pandas as pd
from sklearn.metrics import balanced_accuracy_score, f1_score
from sklearn.model_selection import StratifiedGroupKFold

from src.labeling import connection_key
from src.tfidf import fit_lookup, fit_tfidf
from src.random_forest import classification_metrics, train_random_forest


def connection_groups(df):
    """Gabungkan seluruh sesi dengan tuple yang sama pada hari yang sama."""
    keys = [connection_key(*row) for row in df[["src_ip", "src_port", "dest_ip", "dest_port", "proto"]].itertuples(index=False, name=None)]
    if any(key is None for key in keys) or df.flow_id.eq("").any():
        raise ValueError("Ada identitas koneksi/flow yang belum lengkap; split harus diperiksa.")
    groups = pd.Series([f"{day}:{key}" for day, key in zip(df.day, keys)], index=df.index)
    # Satu flow Suricata tidak boleh terpecah menjadi dua kelompok koneksi.
    if pd.DataFrame({"flow": df.flow_group, "group": groups}).groupby("flow")["group"].nunique().gt(1).any():
        raise ValueError("Satu flow memiliki lebih dari satu tuple; periksa sebelum split.")
    return groups


def gt_references(df):
    return {ref for text in df.gt_refs for ref in text.split(" | ") if ref}


def triage_metrics(frame, prediction):
    """Label TP/FP adalah target operasional; tersisih berarti simulasi prediksi FP."""
    prediction = pd.Series(list(prediction), index=frame.index)
    metrics = classification_metrics(frame.label, prediction)
    negative = frame.label.eq("FP")
    positive = frame.label.eq("TP")
    dropped = prediction.eq("FP")
    metrics.update(
        n=len(frame), n_positive=int(positive.sum()), n_negative=int(negative.sum()),
        negative_removed=int((negative & dropped).sum()),
        positive_removed=int((positive & dropped).sum()),
        total_removed=int(dropped.sum()),
        negative_reduction=float((negative & dropped).sum() / negative.sum()),
        positive_loss=float((positive & dropped).sum() / positive.sum()),
        total_reduction=float(dropped.mean()),
        fpr=float((negative & ~dropped).sum() / negative.sum()),
    )
    # Masing-masing flow mendapat bobot total satu untuk memperlihatkan dominasi pengulangan.
    weights = 1 / frame.groupby("flow_group").alert_id.transform("size")
    metrics["balanced_accuracy_flow_weighted"] = balanced_accuracy_score(frame.label, prediction, sample_weight=weights)
    metrics["macro_f1_flow_weighted"] = f1_score(frame.label, prediction, labels=["TP", "FP"], average="macro", sample_weight=weights, zero_division=0)
    by_positive_flow = dropped[positive].groupby(frame.loc[positive, "flow_group"])
    metrics["positive_flows"] = int(frame.loc[positive, "flow_group"].nunique())
    metrics["positive_flows_all_removed"] = int(by_positive_flow.all().sum())
    metrics["positive_flows_any_removed"] = int(by_positive_flow.any().sum())
    return metrics


def evaluate_flow_cv(df, scenario="lengkap"):
    """Lima fold tetap; seluruh fungsi yang belajar hanya menerima baris train."""
    df = df.reset_index(drop=True).copy()
    groups = connection_groups(df)
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)
    fold_rows, metric_rows, predictions = [], [], []
    for fold, (tr, te) in enumerate(splitter.split(df, df.label, groups), 1):
        train, test = df.iloc[tr], df.iloc[te]
        flow_overlap = len(set(train.flow_group) & set(test.flow_group))
        tuple_overlap = len(set(groups.iloc[tr]) & set(groups.iloc[te]))
        gt_overlap = len(gt_references(train) & gt_references(test))
        if flow_overlap or tuple_overlap or gt_overlap:
            raise ValueError("Flow, tuple, atau kandidat GT menyeberangi train/test.")
        if train.label.nunique() != 2 or test.label.nunique() != 2:
            raise ValueError("Fold tidak memuat kedua kelas; laporkan desain sebelum training.")
        vectorizer, X_train, X_test = fit_tfidf(train.signature_clean, test.signature_clean)
        lookup, fallback = fit_lookup(train)
        model = train_random_forest(X_train, train.label)
        known = test.signature_clean.isin(lookup.index)
        pred = test[["alert_id", "day", "flow_group", "signature_clean", "label"]].copy()
        pred["scenario"], pred["fold"] = scenario, fold
        pred["connection_group"] = groups.iloc[te]
        pred["lookup_seen"] = known
        pred["always_FP"] = "FP"
        pred["always_TP"] = "TP"
        pred["majority_train"] = fallback
        pred["lookup"] = test.signature_clean.map(lookup).fillna(fallback)
        pred["random_forest"] = model.predict(X_test)
        for name in ["always_FP", "always_TP", "majority_train", "lookup", "random_forest"]:
            metric_rows.append({"scenario": scenario, "fold": fold, "model": name, **triage_metrics(test, pred[name])})
        predictions.append(pred)
        fold_rows.append({
            "scenario": scenario, "fold": fold, "train_n": len(train), "test_n": len(test),
            "train_TP": int(train.label.eq("TP").sum()), "test_TP": int(test.label.eq("TP").sum()),
            "test_FP": int(test.label.eq("FP").sum()), "train_connections": groups.iloc[tr].nunique(),
            "test_connections": groups.iloc[te].nunique(), "test_flows": test.flow_group.nunique(),
            "flow_overlap": flow_overlap, "tuple_overlap": tuple_overlap, "gt_overlap": gt_overlap,
            "signature_overlap": len(set(train.signature_clean) & set(test.signature_clean)),
            "lookup_coverage": float(known.mean()), "majority_train": fallback,
            "vocabulary_size": len(vectorizer.vocabulary_), "zero_test_vectors": int((X_test.getnnz(axis=1) == 0).sum()),
        })
        print(f"{scenario} fold {fold}: train={len(train):,}, test={len(test):,}, TP test={test.label.eq('TP').sum():,}; overlap flow/GT=0.", flush=True)
    oof = pd.concat(predictions).sort_index().reset_index(drop=True)
    if len(oof) != len(df) or oof.alert_id.duplicated().any() or set(oof.alert_id) != set(df.alert_id):
        raise ValueError("Setiap alert harus menjadi test tepat satu kali.")
    for name in ["always_FP", "always_TP", "majority_train", "lookup", "random_forest"]:
        metric_rows.append({"scenario": scenario, "fold": "pooled_oof", "model": name, **triage_metrics(oof, oof[name])})
    return pd.DataFrame(fold_rows), pd.DataFrame(metric_rows), oof
