"""Pembacaan data dan ringkasan dashboard, tanpa training atau penulisan dataset."""
import json

import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score

from src.config import TARGET_SIGNATURES
from src.features import NUMERIC, alert_snapshot, build_features

MODEL_NAMES = {
    "rf_text_numeric": "RF Gabungan",
    "rf_numeric_only": "RF Numerik Saja",
    "rf_text_only": "RF Teks Saja",
    "lookup_signature": "Lookup Signature",
    "lookup_binned_numeric": "Lookup Numerik",
}


def read_oof(path):
    """ID dibaca sebagai teks agar identitas alert tidak berubah menjadi angka."""
    df = pd.read_csv(path, dtype=str, keep_default_na=False)
    required = {"alert_id", "day", "signature_clean", "label", "fold", *MODEL_NAMES}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Kolom OOF belum lengkap: {', '.join(sorted(missing))}.")
    if df.empty or df.alert_id.eq("").any() or df.alert_id.duplicated().any():
        raise ValueError("OOF harus berisi alert dengan ID unik dan tidak kosong.")
    if df.signature_clean.str.strip().eq("").any():
        raise ValueError("Ada signature kosong dalam OOF.")
    for column in ["label", *MODEL_NAMES]:
        if not df[column].isin(["TP", "FP"]).all():
            raise ValueError(f"Kolom {column} harus berisi TP/FP; unresolved tidak masuk evaluasi.")
    if not df.fold.isin(["1", "2", "3", "4", "5"]).all():
        raise ValueError("Fold OOF harus berada pada rentang 1 sampai 5.")
    return df


def select_scope(df, target_only=True):
    return df.loc[df.signature_clean.isin(TARGET_SIGNATURES)] if target_only else df


def calculate_metrics(df, model):
    """Pisahkan label dataset TP/FP dari benar/salah pada confusion matrix."""
    if df.empty:
        raise ValueError("Tidak ada alert pada cakupan yang dipilih.")
    y, pred = df.label, df[model]
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=["FP", "TP"]).ravel()
    positives, negatives = int(tp + fn), int(tn + fp)
    recall = tp / positives if positives else np.nan
    specificity = tn / negatives if negatives else np.nan
    return {
        "n": len(df), "n_TP": positives, "n_FP": negatives,
        "correct": int(tp + tn), "true_positive": int(tp),
        "accuracy": (tp + tn) / len(df),
        "balanced_accuracy": (recall + specificity) / 2,
        "macro_f1": f1_score(y, pred, labels=["FP", "TP"], average="macro", zero_division=0),
        "recall_TP": recall, "fpr": fp / negatives if negatives else np.nan,
        "positive_removed": int(fn), "negative_retained": int(fp),
        "negative_removed": int(tn),
    }


def comparison_table(df):
    return pd.DataFrame([
        {"model": model, "Metode": name, **calculate_metrics(df, model)}
        for model, name in MODEL_NAMES.items()
    ]).set_index("model")


def confusion_table(df, model):
    matrix = confusion_matrix(df.label, df[model], labels=["FP", "TP"])
    return pd.DataFrame(
        matrix,
        index=pd.Index(["Negatif (FP)", "Positif (TP)"], name="Label Rujukan"),
        columns=pd.Index(["Prediksi Negatif", "Prediksi Positif"], name="Prediksi Model"),
    )


def signature_table(df, model):
    rows = []
    for signature in TARGET_SIGNATURES:
        part = df.loc[df.signature_clean.eq(signature)]
        if not part.empty:
            rows.append({"Signature": signature, **calculate_metrics(part, model)})
    return pd.DataFrame(rows)


def parse_eve(lines, max_alerts=1000, max_lines=200_000):
    """Baca JSONL bertahap; event flow akhir tidak pernah masuk daftar inferensi."""
    events, line_numbers = [], []
    stats = {"lines_read": 0, "flow_rejected": 0, "other_events": 0, "limited": False}
    for number, line in enumerate(lines, 1):
        stats["lines_read"] = number
        if line.strip():
            try:
                event = json.loads(line)
            except json.JSONDecodeError as error:
                raise ValueError(f"JSON tidak valid pada baris {number}. Gunakan satu objek JSON per baris (JSONL).") from error
            if not isinstance(event, dict) or not isinstance(event.get("event_type"), str):
                raise ValueError(f"Baris {number} bukan objek EVE dengan event_type yang valid.")
            if event["event_type"] == "flow":
                stats["flow_rejected"] += 1
            elif event["event_type"] != "alert":
                stats["other_events"] += 1
            else:
                alert, flow = event.get("alert"), event.get("flow")
                if not isinstance(alert, dict) or (flow is not None and not isinstance(flow, dict)):
                    raise ValueError(f"Struktur alert/flow pada baris {number} tidak valid.")
                signature = alert.get("signature")
                if not isinstance(signature, str) or not signature.strip():
                    raise ValueError(f"Signature alert pada baris {number} kosong atau bukan teks.")
                events.append(event)
                line_numbers.append(number)
        # Batas demo bukan sampling acak; bagian log berikutnya belum diperiksa.
        if len(events) >= max_alerts or number >= max_lines:
            stats["limited"] = True
            break
    if not events:
        raise ValueError(
            "Tidak ditemukan event alert pada bagian yang dibaca. Masukan mungkin kosong atau hanya event lain. "
            f"Event flow akhir yang ditolak: {stats['flow_rejected']}."
        )
    return events, line_numbers, stats


def infer_events(model, events, line_numbers):
    """Prediksi memakai API utama; UI hanya menambah skor dan metadata tampilan."""
    from src.inference import predict_alerts

    snapshots = pd.DataFrame([alert_snapshot(event) for event in events])
    numeric = build_features(snapshots)[NUMERIC]
    prediction = predict_alerts(model, events)["prediction"]
    # Skor adalah keluaran predict_proba untuk kelas terpilih, bukan probabilitas terkalibrasi.
    probabilities = model.predict_proba(snapshots)
    class_index = {label: index for index, label in enumerate(model.classes_)}
    selected_scores = [probabilities[i, class_index[label]] for i, label in enumerate(prediction)]
    result = pd.DataFrame({
        "ID / Baris": [f"Baris {number}" for number in line_numbers],
        "Timestamp": [event.get("timestamp") or "Tidak tersedia" for event in events],
        "Signature": [event["alert"]["signature"] for event in events],
        "Prediksi Triase": prediction.map({"TP": "Positif", "FP": "Negatif"}),
        "Skor Model": selected_scores,
        "Antrean": prediction.map({"TP": "Prioritas tinggi", "FP": "Prioritas rendah"}),
    })
    return result, numeric
