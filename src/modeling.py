"""Pipeline lengkap dan pelatihan seluruh resolved setelah metode ditetapkan."""
from datetime import datetime
import shutil

import joblib
import numpy as np
import sklearn
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer

from src.config import DATA_DIR, MODEL_PATH, ROOT, VERSION
from src.features import INPUT_COLUMNS, build_features, make_encoder
from src.random_forest import make_random_forest


def make_pipeline():
    # Penurunan fitur ikut tersimpan supaya training dan aplikasi memakai rumus sama.
    return Pipeline([
        ("snapshot", FunctionTransformer(build_features, validate=False)),
        ("features", make_encoder()),
        ("rf", make_random_forest(n_jobs=1)),
    ])


def train_final(df, path=MODEL_PATH):
    """Fit seluruh data yang disepakati. Ini bukan pengukuran accuracy pada test baru."""
    from src.data import validate_resolved
    validate_resolved(df)
    model = make_pipeline()
    model.fit(df[INPUT_COLUMNS], df.label)
    model.training_info_ = {
        "version": VERSION, "rows": len(df), "signatures": df.signature_clean.nunique(),
        "label_counts": df.label.value_counts().to_dict(), "sklearn": sklearn.__version__,
        "dataset": str((DATA_DIR / "dataset_training.csv").relative_to(ROOT)),
        "evaluation": "CV development; belum evaluasi independen",
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    # Run ulang boleh memperbarui kandidat tetap; model sebelumnya tetap bisa dipulihkan.
    if path.exists():
        archive = path.parent / "archive"
        archive.mkdir(exist_ok=True)
        shutil.copy2(path, archive / f"pipeline_rf_context_{datetime.now():%Y%m%d_%H%M%S_%f}.joblib")
    joblib.dump(model, path, compress=3)
    restored = joblib.load(path)
    np.testing.assert_array_equal(model.predict(df[INPUT_COLUMNS]), restored.predict(df[INPUT_COLUMNS]))
    print(f"Model tersimpan: {path}; {len(df):,} baris; prediksi save-load sama.")
    return restored
