"""Split signature, baseline lookup, dan TF-IDF untuk eksperimen skripsi."""

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import GroupShuffleSplit, train_test_split

# Pertahankan penghubung internal pada CVE, versi, dan nama seperti ms17-010.
TOKEN_PATTERN = r"(?u)\b\w+(?:[.-]\w+)*\b"


def split_data(df, test_size=0.2, random_state=42):
    """Pisahkan signature utuh; split acak berstrata hanya menjadi pembanding."""
    splitter = GroupShuffleSplit(n_splits=1, test_size=test_size, random_state=random_state)
    train_index, test_index = next(splitter.split(df, groups=df["signature_clean"]))
    group_train, group_test = df.iloc[train_index], df.iloc[test_index]

    random_train, random_test = train_test_split(
        df, test_size=test_size, random_state=random_state, stratify=df["label"]
    )
    return {
        "signature": (group_train.reset_index(drop=True), group_test.reset_index(drop=True)),
        "random": (random_train.reset_index(drop=True), random_test.reset_index(drop=True)),
    }


def fit_lookup(train):
    """Pelajari mayoritas label per signature dan kelas pengganti dari train saja."""
    counts = pd.crosstab(train["signature_clean"], train["label"])
    # Jika jumlah sama, TP dipilih agar aturan seri tidak menekan alert serangan.
    counts = counts.reindex(columns=["TP", "FP"], fill_value=0)
    lookup = counts.idxmax(axis=1)
    fallback = train["label"].value_counts().reindex(["TP", "FP"], fill_value=0).idxmax()
    return lookup, fallback


def fit_tfidf(train_text, test_text):
    """Pelajari vocabulary/IDF dari train, kemudian transform test dengan hasilnya."""
    vectorizer = TfidfVectorizer(
        lowercase=False,             # signature_clean sudah dinormalisasi.
        token_pattern=TOKEN_PATTERN,
        ngram_range=(1, 1),           # Mulai dari satu token per fitur, tanpa tuning.
        stop_words=None,             # Negasi seperti 'not' tetap bermakna.
        min_df=1, max_df=1.0,         # Token langka tetap tersedia pada korpus kecil ini.
        max_features=None,
        use_idf=True, smooth_idf=True,
        sublinear_tf=False, norm="l2",
    )
    X_train = vectorizer.fit_transform(train_text)
    X_test = vectorizer.transform(test_text)
    return vectorizer, X_train, X_test
