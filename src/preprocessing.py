"""Normalisasi teks ringan; pemeriksaan dan penyimpanan ada di notebook."""

def validate_frame(df):
    """Periksa kelengkapan teks, identitas alert, dan target penelitian."""
    required = ["alert_id", "signature", "label", "training_eligible"]
    if not set(required).issubset(df.columns):
        raise ValueError(f"Dataset harus memiliki kolom {required}.")
    if df.empty or df[required].isna().any().any():
        raise ValueError("Dataset kosong atau kolom wajib mengandung nilai null.")
    if df["signature"].str.strip().eq("").any() or df["alert_id"].str.strip().eq("").any():
        raise ValueError("Teks signature dan ID alert tidak boleh kosong.")
    if df["alert_id"].nunique() != len(df):
        raise ValueError("ID alert duplikat perlu diperiksa sebelum preprocessing.")
    if not df["label"].isin(["TP", "FP"]).all():
        raise ValueError("Gunakan dataset resolved yang hanya berlabel TP/FP.")

    # Pembacaan CSV dapat menghasilkan boolean atau string; keduanya diterima.
    eligible = df["training_eligible"].astype(str).str.strip().str.lower()
    if not eligible.eq("true").all():
        raise ValueError("Input masih memuat alert yang belum layak menjadi target biner.")


def normalize_signature(signature):
    """Seragamkan kapitalisasi dan spasi pada satu Series teks."""
    # Regex Python juga mengenali spasi Unicode, termasuk non-breaking space.
    text = signature.astype("string[python]")
    return text.str.lower().str.replace(r"\s+", " ", regex=True).str.strip()


def preprocess_frame(df):
    """Tambahkan teks bersih tanpa mengubah teks asli, label, atau jumlah alert."""
    validate_frame(df)
    result = df.copy()
    result["signature_clean"] = normalize_signature(result["signature"])
    return result
