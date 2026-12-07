"""Prediksi untuk pemanggil aplikasi; modul ini tidak melatih model."""
import joblib
import pandas as pd
from src.config import MODEL_PATH
from src.features import alert_snapshot


def load_pipeline(path=MODEL_PATH):
    return joblib.load(path)


def predict_alerts(model, events):
    """events adalah daftar objek JSON alert EVE yang telah dibaca aplikasi."""
    if not events:
        return pd.DataFrame(columns=["prediction"])
    snapshots = pd.DataFrame([alert_snapshot(event) for event in events])
    return pd.DataFrame({"prediction": model.predict(snapshots)})
