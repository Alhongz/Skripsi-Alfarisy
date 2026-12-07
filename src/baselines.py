"""Lookup konteks numerik dengan statistik dan fallback dari train saja."""
import warnings
import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import KBinsDiscretizer
from src.features import NUMERIC
from src.tfidf import fit_lookup

N_BINS = 4  # Nilai tetap dari perbandingan sebelumnya; tidak dituning.

def numeric_keys(signatures, numbers):
    """Identitas konteks adalah signature utuh dan seluruh fitur numerik terolah."""
    return [(signature, *values) for signature, values in zip(signatures, numbers)]


def fit_numeric_lookup(features, labels, binned=False):
    """Tabel mayoritas konteks dengan fallback signature lalu mayoritas train."""
    table_signature, fallback = fit_lookup(features.assign(label=np.asarray(labels)))
    imputer = SimpleImputer(strategy="median", add_indicator=True, keep_empty_features=True)
    numbers = imputer.fit_transform(features[NUMERIC])
    binner = None
    messages = []
    if binned:
        binner = KBinsDiscretizer(n_bins=N_BINS, encode="ordinal", strategy="quantile",
                                 quantile_method="linear", subsample=None)
        # Indikator missing dipertahankan; hanya sembilan nilai numerik yang dibagi rentang.
        with warnings.catch_warnings(record=True) as captured:
            warnings.simplefilter("always", UserWarning)
            numbers[:, :len(NUMERIC)] = binner.fit_transform(numbers[:, :len(NUMERIC)])
        messages = [str(w.message) for w in captured]
    keys = numeric_keys(features.signature_clean, numbers)
    counts = pd.DataFrame({"key": keys, "label": np.asarray(labels)}).groupby(["key", "label"]).size().unstack(fill_value=0)
    # Konsisten dengan baseline lama: seri memilih TP, bukan keputusan dari data test.
    table = counts.reindex(columns=["TP", "FP"], fill_value=0).idxmax(axis=1).to_dict()
    return {"kind": "numeric", "imputer": imputer, "binner": binner, "table": table,
            "signature_table": table_signature.to_dict(), "fallback": fallback,
            "bin_warnings": " | ".join(messages)}


def predict_lookup(model, features):
    """Kembalikan label dan penanda apakah kunci lookup ditemukan langsung."""
    if model["kind"] == "signature":
        seen = features.signature_clean.isin(model["table"])
        pred = [model["table"].get(sig, model["fallback"]) for sig in features.signature_clean]
        return np.asarray(pred), seen.to_numpy()
    numbers = model["imputer"].transform(features[NUMERIC])
    if model["binner"] is not None:
        numbers[:, :len(NUMERIC)] = model["binner"].transform(numbers[:, :len(NUMERIC)])
    keys = numeric_keys(features.signature_clean, numbers)
    seen = np.asarray([key in model["table"] for key in keys])
    pred = [model["table"].get(key, model["signature_table"].get(key[0], model["fallback"])) for key in keys]
    return np.asarray(pred), seen
