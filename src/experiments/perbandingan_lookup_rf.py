"""Pembanding lookup numerik dan RF pada fold pengembangan yang sudah dibekukan.

Tidak membentuk split baru dan tidak menyimpan model sebagai pipeline final.
Jalankan: python -m src.experiments.perbandingan_lookup_rf
"""

from datetime import datetime
from time import perf_counter_ns
import platform

import numpy as np
import pandas as pd
from src.random_forest import make_random_forest
from threadpoolctl import threadpool_limits

from src.experiments import pola_trafik as traffic
from src.baselines import fit_numeric_lookup, predict_lookup
from src.evaluasi_flow import connection_groups, gt_references
from src.preprocessing import normalize_signature
from src.tfidf import fit_lookup

from src.config import ROOT
SOURCE = ROOT / "data/processed/eksperimen_trafik_v3/run_20261016_focus7"
MODELS = ["lookup_signature", "lookup_exact_numeric", "lookup_binned_numeric", "rf_numeric"]
INPUT_COLUMNS = ["signature_clean"] + traffic.NUMERIC
N_BINS = 4  # Diputuskan sebelum skor dihitung; tidak dicari lewat grid/tuning.


def fit_model(name, features, labels):
    if name == "lookup_signature":
        table, fallback = fit_lookup(features.assign(label=np.asarray(labels)))
        return {"kind": "signature", "table": table.to_dict(), "fallback": fallback}
    if name.startswith("lookup_"):
        return fit_numeric_lookup(features, labels, binned=name == "lookup_binned_numeric")
    encoder = traffic.make_encoder(INPUT_COLUMNS)
    matrix = encoder.fit_transform(features[INPUT_COLUMNS])
    # Satu CPU untuk perbandingan waktu terkontrol. Parameter statistik sama dengan RF v3.
    forest = make_random_forest(n_jobs=1)
    forest.fit(matrix, labels)
    return {"kind": "rf", "encoder": encoder, "forest": forest}


def predict_model(model, features):
    if model["kind"] == "rf":
        return model["forest"].predict(model["encoder"].transform(features[INPUT_COLUMNS])), None
    return predict_lookup(model, features)


def snapshot_input(raw, model):
    """Mulai dari baris snapshot di memori, belum menghitung fitur atau membersihkan teks."""
    cleaned = normalize_signature(raw.signature)
    if model["kind"] == "signature":
        return pd.DataFrame({"signature_clean": cleaned})
    return traffic.build_features(raw.assign(signature_clean=cleaned))[INPUT_COLUMNS]


def benchmark(models, test, features, fold):
    """Warm-up lalu interleaving model; median/p95 dari pengukuran aktual, bukan asumsi."""
    rng = np.random.default_rng(4200 + fold)
    positions = np.flatnonzero(test.signature_clean.isin(traffic.TARGET_SIGNATURES))
    measurements = []
    for batch_size, repeats in [(1, 50), (256, 20)]:
        for stage in ["prepared_features_to_label", "snapshot_to_label"]:
            warm = positions[:batch_size]
            for model in models.values():
                for _ in range(3):
                    inputs = features.iloc[warm] if stage == "prepared_features_to_label" else snapshot_input(test.iloc[warm], model)
                    predict_model(model, inputs)
            for repeat in range(repeats):
                chosen = rng.choice(positions, size=batch_size, replace=False)
                raw, prepared = test.iloc[chosen], features.iloc[chosen]
                # Input sama untuk setiap model; urutan acak mengurangi bias urutan/cache.
                for name in rng.permutation(list(models)):
                    model = models[name]
                    start = perf_counter_ns()
                    inputs = prepared if stage == "prepared_features_to_label" else snapshot_input(raw, model)
                    predict_model(model, inputs)
                    milliseconds = (perf_counter_ns() - start) / 1_000_000
                    measurements.append({"fold": fold, "model": name, "stage": stage,
                        "batch_size": batch_size, "repeat": repeat, "elapsed_ms": milliseconds})
    return measurements


def score_rows(frame, fold):
    subsets = {"all_resolved": frame, "seven_mixed": frame.loc[frame.signature_clean.isin(traffic.TARGET_SIGNATURES)]}
    subsets.update({sig: frame.loc[frame.signature_clean.eq(sig)] for sig in traffic.TARGET_SIGNATURES})
    rows = []
    for scope, part in subsets.items():
        if part.empty:
            continue
        for name in MODELS:
            row = {"scope": scope, "fold": fold, "model": name, **traffic.scores(part, part[name])}
            row["lookup_coverage"] = float(part[name + "_seen"].mean()) if name.startswith("lookup_") else np.nan
            rows.append(row)
    return rows


def paired_cluster_summary(oof, repeats=2000):
    """Interval eksploratif selisih accuracy, resampling koneksi utuh berpasangan."""
    frame = oof.loc[oof.signature_clean.isin(traffic.TARGET_SIGNATURES)].copy()
    summaries = []
    for baseline in MODELS[:-1]:
        rf_ok, base_ok = frame.rf_numeric.eq(frame.label), frame[baseline].eq(frame.label)
        units = pd.DataFrame({"group": frame.connection_group, "n": 1,
                              "delta": rf_ok.astype(int) - base_ok.astype(int)})
        cluster = units.groupby("group")[["n", "delta"]].sum().to_numpy()
        rng = np.random.default_rng(42)
        differences = []
        for _ in range(repeats):
            chosen = rng.integers(0, len(cluster), size=len(cluster))
            total_n, total_delta = cluster[chosen].sum(axis=0)
            differences.append(total_delta / total_n)
        low, high = np.quantile(differences, [.025, .975])
        summaries.append({"baseline": baseline, "scope": "seven_mixed", "connections": len(cluster),
            "delta_accuracy": float(rf_ok.mean() - base_ok.mean()), "conditional_ci_low": low,
            "conditional_ci_high": high, "rf_correct_baseline_wrong": int((rf_ok & ~base_ok).sum()),
            "rf_wrong_baseline_correct": int((~rf_ok & base_ok).sum()), "bootstrap_repeats": repeats})
    return pd.DataFrame(summaries)


def run_comparison():
    full = pd.read_csv(SOURCE / "dataset_snapshot_labeled.csv", dtype=str, keep_default_na=False)
    df = full.loc[full.label.isin(["TP", "FP"]) & full.training_eligible.str.lower().eq("true")].reset_index(drop=True)
    reference = pd.read_csv(SOURCE / "oof_predictions.csv", dtype=str, keep_default_na=False)
    if reference.alert_id.duplicated().any() or df.alert_id.duplicated().any() or set(reference.alert_id) != set(df.alert_id):
        raise ValueError("Identitas dataset berbeda dari hasil v3 yang dibekukan.")
    reference = reference.set_index("alert_id").loc[df.alert_id].reset_index()
    if not reference.label.equals(df.label) or not reference.signature_clean.equals(df.signature_clean):
        raise ValueError("Teks/label tidak konsisten dengan versi v3.")
    groups = connection_groups(df)
    if not groups.equals(reference.connection_group):
        raise ValueError("Kelompok koneksi berbeda dari versi v3.")
    features = traffic.build_features(df)[INPUT_COLUMNS]
    fold_ids = reference.fold.astype(int)
    if set(fold_ids) != {1, 2, 3, 4, 5}:
        raise ValueError("Lima fold tersimpan tidak lengkap.")
    metric_records, timing_rows, fit_rows, fold_rows, predictions = [], [], [], [], []
    with threadpool_limits(limits=1):
        for fold in range(1, 6):
            train, test = df.loc[fold_ids.ne(fold)], df.loc[fold_ids.eq(fold)]
            Xtr, Xte = features.loc[train.index], features.loc[test.index]
            overlaps = {
                "flow_overlap": len(set(train.flow_group) & set(test.flow_group)),
                "connection_overlap": len(set(groups.loc[train.index]) & set(groups.loc[test.index])),
                "gt_overlap": len(gt_references(train) & gt_references(test)),
            }
            if any(overlaps.values()):
                raise ValueError("Ada overlap grup/GT; hentikan perbandingan.")
            pred = test[["alert_id", "day", "flow_group", "signature_clean", "label"]].copy()
            pred["fold"], pred["connection_group"] = fold, groups.loc[test.index]
            models = {}
            for name in MODELS:
                start = perf_counter_ns()
                models[name] = fit_model(name, Xtr, train.label)
                seconds = (perf_counter_ns() - start) / 1_000_000_000
                prediction, seen = predict_model(models[name], Xte)
                pred[name] = prediction
                if seen is not None:
                    pred[name + "_seen"] = seen
                fit_rows.append({"fold": fold, "model": name, "fit_seconds": seconds, "train_n": len(train),
                    "lookup_keys": len(models[name].get("table", {})),
                    "actual_bins": str(models[name]["binner"].n_bins_.tolist()) if models[name].get("binner") is not None else "",
                    "bin_warnings": models[name].get("bin_warnings", "")})
            rf_matches = pred.rf_numeric.eq(reference.loc[test.index, "rf_numeric"]).all()
            if not rf_matches:
                raise ValueError("RF tidak mereproduksi prediksi v3; periksa sebelum membandingkan.")
            if not pred.lookup_signature.eq(reference.loc[test.index, "lookup"]).all():
                raise ValueError("Lookup signature berbeda dari v3.")
            metric_records.extend(score_rows(pred, fold))
            predictions.append(pred)
            target = test.loc[test.signature_clean.isin(traffic.TARGET_SIGNATURES)]
            if target.label.nunique() != 2:
                raise ValueError("Fold target harus memuat kedua kelas.")
            fold_rows.append({"fold": fold, "train_n": len(train), "test_n": len(test),
                              "target_TP": int(target.label.eq("TP").sum()), "target_FP": int(target.label.eq("FP").sum()),
                              **overlaps, "rf_predictions_reproduced": bool(rf_matches)})
            timing_rows.extend(benchmark(models, test, Xte, fold))
            print(f"Fold {fold}: pembanding dan benchmark selesai; prediksi RF sama dengan v3, overlap nol.", flush=True)
    oof = pd.concat(predictions).sort_index().reset_index(drop=True)
    if len(oof) != len(df) or oof.alert_id.duplicated().any():
        raise ValueError("Setiap alert harus menjadi test tepat sekali.")
    metric_records.extend(score_rows(oof, "pooled_oof"))
    metrics = pd.DataFrame(metric_records)
    output = ROOT / "data/processed/perbandingan_lookup_rf" / datetime.now().strftime("run_%Y%m%d_%H%M%S_%f")
    output.mkdir(parents=True, exist_ok=False)
    metrics.to_csv(output / "metrics.csv", index=False)
    oof.to_csv(output / "oof_predictions.csv", index=False)
    pd.DataFrame(timing_rows).to_csv(output / "timing_samples.csv", index=False)
    pd.DataFrame(fit_rows).to_csv(output / "fit_times.csv", index=False)
    pd.DataFrame(fold_rows).to_csv(output / "folds.csv", index=False)
    paired_cluster_summary(oof).to_csv(output / "paired_comparison.csv", index=False)
    print(metrics.loc[metrics.fold.eq("pooled_oof") & metrics.scope.eq("seven_mixed"),
          ["model", "accuracy", "balanced_accuracy", "positive_removed", "negative_retained", "lookup_coverage"]].to_string(index=False))
    print(f"Hasil pengembangan (bukan model final): {output}", flush=True)
    print(f"Runtime: Python {platform.python_version()}, {platform.system()}, {platform.processor()}; 1 thread komputasi.")
    return output


if __name__ == "__main__":
    run_comparison()
