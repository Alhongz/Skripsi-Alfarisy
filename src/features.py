"""Fitur Opsi 3: teks dan sembilan statistik snapshot pada saat alert."""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer

from src.preprocessing import normalize_signature
from src.tfidf import TOKEN_PATTERN

COUNTERS = ["pkts_toserver", "pkts_toclient", "bytes_toserver", "bytes_toclient"]
NUMERIC = COUNTERS + ["flow_age_seconds", "client_packet_share", "client_byte_share",
                      "bytes_per_packet_server", "bytes_per_packet_client"]
FEATURE_COLUMNS = ["signature_clean"] + NUMERIC
INPUT_COLUMNS = ["signature_clean", "timestamp", "flow_start"] + COUNTERS


def build_features(df):
    """Hanya pilih fitur yang diizinkan; waktu absolut berhenti pada penghitungan umur."""
    missing = set(INPUT_COLUMNS) - set(df.columns)
    if missing:
        raise ValueError(f"Kolom snapshot belum tersedia: {sorted(missing)}")
    text = normalize_signature(df.signature_clean)
    if text.isna().any() or text.eq("").any():
        raise ValueError("Signature tidak boleh kosong.")
    features = pd.DataFrame({"signature_clean": text}, index=df.index)
    for name in COUNTERS:
        value = pd.to_numeric(df[name], errors="coerce")
        features[name] = value.where(np.isfinite(value) & value.ge(0) & value.mod(1).eq(0))
    alert_time = pd.to_datetime(df.timestamp, utc=True, format="mixed", errors="coerce")
    start_time = pd.to_datetime(df.flow_start, utc=True, format="mixed", errors="coerce")
    age = (alert_time - start_time).dt.total_seconds()
    features["flow_age_seconds"] = age.where(age.ge(0))
    total_packets = features.pkts_toserver + features.pkts_toclient
    total_bytes = features.bytes_toserver + features.bytes_toclient
    # Nol paket tidak berarti rata-rata nol: hasil tak terdefinisi menjadi missing.
    features["client_packet_share"] = features.pkts_toclient / total_packets.replace(0, np.nan)
    features["client_byte_share"] = features.bytes_toclient / total_bytes.replace(0, np.nan)
    features["bytes_per_packet_server"] = features.bytes_toserver / features.pkts_toserver.replace(0, np.nan)
    features["bytes_per_packet_client"] = features.bytes_toclient / features.pkts_toclient.replace(0, np.nan)
    return features[FEATURE_COLUMNS]


def make_encoder():
    """Fit dipanggil hanya pada train; kolom selain teks dan sembilan angka dibuang."""
    return ColumnTransformer([
        ("text", TfidfVectorizer(lowercase=False, token_pattern=TOKEN_PATTERN), "signature_clean"),
        ("traffic", SimpleImputer(strategy="median", add_indicator=True,
                                  keep_empty_features=True), NUMERIC),
    ], remainder="drop", sparse_threshold=1.0)


def alert_snapshot(event):
    """Kontrak input aplikasi: ambil flow di dalam alert, bukan event flow akhir."""
    if event.get("event_type") != "alert":
        raise ValueError("Prediksi memerlukan event alert, bukan statistik akhir flow.")
    flow = event.get("flow") or {}
    row = {"signature_clean": (event.get("alert") or {}).get("signature", ""),
           "timestamp": event.get("timestamp", ""), "flow_start": flow.get("start", "")}
    row.update({name: flow.get(name) for name in COUNTERS})
    return row
