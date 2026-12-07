"""Metrik klasifikasi dan simulasi triase, termasuk bobot flow."""
import numpy as np
import pandas as pd
from sklearn.metrics import confusion_matrix, f1_score

def scores(frame, prediction):
    """Laporkan accuracy bersama kesalahan kedua kelas, termasuk kelas yang kecil."""
    y = frame.label
    pred = pd.Series(list(prediction), index=frame.index)
    tn, fp, fn, tp = confusion_matrix(y, pred, labels=["FP", "TP"]).ravel()
    positive, negative = tp + fn, tn + fp
    recall = tp / positive if positive else np.nan
    specificity = tn / negative if negative else np.nan
    weights = 1 / frame.groupby("flow_group").alert_id.transform("size")
    wt_tn, wt_fp, wt_fn, wt_tp = confusion_matrix(y, pred, labels=["FP", "TP"], sample_weight=weights).ravel()
    flow_positive = pred[y.eq("TP")].eq("FP").groupby(frame.loc[y.eq("TP"), "flow_group"])
    return {
        "n": len(frame), "n_TP": int(positive), "n_FP": int(negative),
        "accuracy": float((pred == y).mean()),
        "balanced_accuracy": (recall + specificity) / 2,
        "macro_f1": f1_score(y, pred, labels=["FP", "TP"], average="macro", zero_division=0),
        "recall_TP": recall, "recall_FP": specificity,
        "negative_removed": int(tn), "positive_removed": int(fn), "negative_retained": int(fp),
        "flow_weighted_accuracy": float(np.average(pred == y, weights=weights)),
        "flow_weighted_balanced_accuracy": ((wt_tp / (wt_tp + wt_fn)) + (wt_tn / (wt_tn + wt_fp))) / 2 if positive and negative else np.nan,
        "positive_flows": int(frame.loc[y.eq("TP"), "flow_group"].nunique()),
        "positive_flows_all_removed": int(flow_positive.all().sum()),
    }
