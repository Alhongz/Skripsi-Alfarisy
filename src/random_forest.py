"""Random Forest awal dan metrik pembanding untuk klasifikasi alert TP/FP."""

from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, balanced_accuracy_score, confusion_matrix,
    f1_score, precision_score, recall_score,
)


def make_random_forest(n_jobs=-1):
    """Konfigurasi 100 pohon tetap, tanpa tuning dari hasil test."""
    model = RandomForestClassifier(
        n_estimators=100,
        criterion="gini",
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
        max_features="sqrt",
        bootstrap=True,
        class_weight=None,       # Tahap awal mengikuti distribusi alert train.
        random_state=42,         # Konfigurasi sama untuk kedua skenario.
        n_jobs=n_jobs,               # Pohon dapat dilatih paralel pada CPU.
    )
    return model


def train_random_forest(X_train, y_train):
    """Antarmuka eksperimen historis; model hanya menerima data train."""
    return make_random_forest().fit(X_train, y_train)


def classification_metrics(y_true, y_pred):
    """Nilai kedua kelas; urutan confusion matrix ditetapkan secara eksplisit."""
    matrix = confusion_matrix(y_true, y_pred, labels=["TP", "FP"])
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "balanced_accuracy": balanced_accuracy_score(y_true, y_pred),
        "macro_f1": f1_score(y_true, y_pred, labels=["TP", "FP"], average="macro", zero_division=0),
        "precision_TP": precision_score(y_true, y_pred, pos_label="TP", zero_division=0),
        "recall_TP": recall_score(y_true, y_pred, pos_label="TP", zero_division=0),
        "precision_FP": precision_score(y_true, y_pred, pos_label="FP", zero_division=0),
        "recall_FP": recall_score(y_true, y_pred, pos_label="FP", zero_division=0),
        # Nama panjang membedakan label dataset TP/FP dari istilah confusion matrix.
        "aktual_TP_prediksi_FP": int(matrix[0, 1]),
        "aktual_FP_prediksi_TP": int(matrix[1, 0]),
    }
