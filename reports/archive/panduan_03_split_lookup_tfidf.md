> **Catatan perpindahan 19 Oktober 2026:** dokumen ini merekam tahap terdahulu. Arsitektur aktif dan lokasi baru dijelaskan pada README serta reports/restrukturisasi_opsi3.md. Nama/path lama di dalam isi merupakan jejak historis.

# Panduan tahap 3: split signature, baseline lookup, dan TF-IDF

Dikerjakan 9 Oktober 2026 langsung di repositori utama. Baca `03_split_lookup_tfidf.ipynb` dari atas ke bawah, lalu lihat tiga fungsi pada `src/tfidf.py`. Tahap ini menggunakan standar kode S1 dalam `AGENTS.md`.

## 1. Urutan dan cakupan

Urutannya adalah **input hasil preprocessing → pembagian train/test → baseline lookup → fit TF-IDF pada train → transform test → simpan artefak**. Pembagian data harus mendahului pembelajaran vocabulary dan IDF. Lookup dapat disiapkan sebelum TF-IDF karena hanya menggunakan kecocokan teks signature secara persis.

Input tetap `data/processed/preprocessing_v2/dataset_alert_preprocessed_v2.csv`, berisi 69.056 alert, 35.100 TP, 33.956 FP, dan 105 signature bersih yang unik. Pemeriksaan kolom pokok tidak menemukan null. Tidak ada penghapusan alert, deduplikasi signature, atau perubahan label.

Yang selesai adalah split, baseline lookup, dan representasi TF-IDF. **Random Forest, tuning, cross-validation, dan evaluasi manfaat triase belum dikerjakan.** Nilai akurasi di notebook hanya milik baseline lookup; TF-IDF sendiri bukan classifier.

## 2. Mengapa split berbasis signature menjadi skenario utama?

Satu signature dapat muncul ribuan kali. Jika alert diacak per baris, teks yang sama dapat ada pada train dan test. Skor tinggi pada kondisi tersebut dapat diperoleh melalui hafalan label per signature. Karena itu, `signature_clean` digunakan sebagai kelompok pada `GroupShuffleSplit`.

```python
splitter = GroupShuffleSplit(n_splits=1, test_size=0.20, random_state=42)
train_index, test_index = next(splitter.split(df, groups=df["signature_clean"]))
```

Semua kemunculan satu teks bersih masuk sisi yang sama. Signature yang memiliki dua label juga tidak dipecah berdasarkan label. Ini menjawab pertanyaan apakah representasi teks dapat membantu menghadapi **signature yang belum pernah terlihat pada train**.

Ukuran test 0,20 berarti 20% kelompok, bukan 20% alert. Jumlah alert dan proporsi kelas bisa berbeda karena ukuran kelompok tidak seragam. Seed 42 ditetapkan satu kali, tanpa mencoba seed lain untuk mendapatkan skor atau komposisi tertentu. [Rujukan GroupShuffleSplit](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.GroupShuffleSplit.html).

Pembanding memakai `train_test_split(..., test_size=0.20, random_state=42, stratify=df["label"])`. Stratifikasi menjaga proporsi TP/FP per baris, tetapi tidak memisahkan signature yang identik. Skenario ini dinamai `random` dan hanya menjadi pembanding.

## 3. Hasil pembagian aktual

| Skenario | Bagian | Alert | Signature unik | TP | FP |
|---|---|---:|---:|---:|---:|
| Signature, utama | Train | 55.583 | 84 | 31.424 | 24.159 |
| Signature, utama | Test | 13.473 | 21 | 3.676 | 9.797 |
| Acak, pembanding | Train | 55.244 | 102 | 28.080 | 27.164 |
| Acak, pembanding | Test | 13.812 | 79 | 7.020 | 6.792 |

Tidak ada ID alert yang muncul pada kedua bagian dalam setiap skenario. Gabungan train dan test mencakup seluruh input. Pada split signature, jumlah signature yang sama di kedua sisi adalah **nol**. Pada split acak, terdapat **76 signature bersama**, dan 13.809 dari 13.812 alert test menggunakan signature yang ada pada train.

Pemisahan ini tidak menjamin independensi flow: masih ada 1.842 `flow_group` bersama pada skenario signature dan 3.159 pada skenario acak. Satu flow dapat menghasilkan beberapa signature berbeda. Karena itu, jangan menyebut hasil ini sebagai evaluasi pada flow/hari/keluarga serangan yang sepenuhnya baru. Teks yang mirip juga dapat berbagi banyak token.

Hanya ada 21 kelompok test pada skenario utama. Dominasi beberapa signature dan perbedaan proporsi kelas membatasi kestabilan kesimpulan dari satu holdout. Jumlah alert yang besar tidak setara dengan jumlah jenis teks yang besar.

## 4. Baseline lookup sebagai pembanding wajib

`fit_lookup(train)` membuat tabel jumlah TP/FP untuk setiap signature train melalui `pd.crosstab`, lalu memilih label mayoritas dengan `.idxmax(axis=1)`. Teks test dicocokkan menggunakan `.map(lookup)`.

- Signature dikenal: gunakan label mayoritas signature tersebut di train.
- Signature belum dikenal: gunakan kelas mayoritas global train sebagai `fallback`.
- Jika jumlah seri, pilih TP, baik pada tabel signature maupun fallback. Keputusan seri ini mempertahankan alert, bukan menekannya sebagai FP.

Fallback ditentukan dari train dan bukan berarti signature baru terbukti TP. Pada kedua skenario saat ini, mayoritas train adalah TP. Label test hanya dipakai menghitung metrik setelah tabel dan fallback terbentuk; tidak digunakan untuk menentukan isi lookup.

| Hasil lookup | Split signature | Split acak |
|---|---:|---:|
| Coverage signature dikenal, dihitung per alert test | 0,00% | 99,98% |
| Accuracy | 27,28% | 97,89% |
| Balanced accuracy | 50,00% | 97,86% |
| Macro-F1 | 21,44% | 97,88% |
| Recall kelas TP | 100,00% | 99,49% |

Pada split signature, semua prediksi menjadi TP: 3.676 aktual TP dipertahankan, tetapi 9.797 aktual FP juga diprediksi TP. Recall TP 100% saja tidak menunjukkan baseline yang efektif mengurangi FP. Balanced accuracy menghitung rata-rata recall kedua kelas, sehingga hasil 50% memperlihatkan bahwa hanya satu kelas yang berhasil dikenali. Macro-F1 memberi bobot yang sama pada F1 setiap kelas.

Pada split acak, confusion matrix berisi 6.984 aktual TP yang diprediksi TP, 36 aktual TP yang diprediksi FP, 6.536 aktual FP yang diprediksi FP, dan 256 aktual FP yang diprediksi TP. Skor tinggi dapat dicapai tanpa TF-IDF atau Random Forest. Ini alasan lookup wajib menjadi pembanding model nanti pada **split yang sama**.

Kedua skenario memiliki test set berbeda, jadi selisih skor di atas bukan perbandingan berpasangan pada alert identik. Lookup bukan batas atas universal performa. Jangan mengganti label berdasarkan lookup atau menggunakan label test untuk memperbaiki tabelnya.

## 5. Aturan token yang eksplisit

```python
TOKEN_PATTERN = r"(?u)\b\w+(?:[.-]\w+)*\b"
```

Bagian `\w+` menerima huruf, angka, dan underscore. Bagian `(?:[.-]\w+)*` menerima lanjutan kata setelah titik atau tanda hubung, tanpa membuat capturing group. `\b` menandai batas kata dan `(?u)` menggunakan aturan Unicode. Token satu karakter diterima, misalnya angka `5` dalam nama protokol/versi.

| Teks contoh | Token |
|---|---|
| `cve-2017-0144` | `cve-2017-0144` |
| `tls 1.2` | `tls`, `1.2` |
| `ms17-010` | `ms17-010` |
| `not recognized` | `not`, `recognized` |
| `foo_bar` | `foo_bar` |
| `http/1.1 - end.` | `http`, `1.1`, `end` |

Pola bawaan sklearn memisahkan tanda baca. Pola penelitian ini dipilih agar identitas kerentanan dan versi yang memiliki penghubung internal dapat tetap terbaca sebagai satu token. [Rujukan parameter token_pattern](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).

Ini bukan parser lengkap URL atau perintah jaringan. Slash, tanda baca terpisah, dan titik penutup tetap memisahkan token. Teks contoh dipakai untuk menguji aturan, tidak dimasukkan sebagai dokumen pelatihan. Token yang utuh belum tentu menjadi fitur: token tetap harus pernah muncul pada train agar masuk vocabulary.

## 6. Konfigurasi TF-IDF dan alasannya

| Parameter | Nilai | Alasan desain penelitian |
|---|---|---|
| `lowercase` | `False` | Input `signature_clean` sudah lowercase. |
| `token_pattern` | Pola di atas | Identitas seperti CVE dan versi tidak dipecah pada penghubung internal. |
| `ngram_range` | `(1, 1)` | Mulai dengan unigram yang sederhana dan mudah dijelaskan. |
| `stop_words` | `None` | Negasi seperti `not` dipertahankan. |
| `min_df`, `max_df` | `1`, `1.0` | Tidak membuang token langka atau umum pada tahap awal. |
| `max_features` | `None` | Tidak membatasi vocabulary secara arbitrer. |
| `use_idf`, `smooth_idf` | `True`, `True` | Memakai pembobotan IDF dengan penghalusan. |
| `sublinear_tf` | `False` | TF memakai jumlah kemunculan token biasa. |
| `norm` | `"l2"` | Menormalkan panjang vektor setiap dokumen nonzero. |

Konfigurasi ini merupakan titik awal yang ditetapkan sebelum skor baseline dilihat. Tidak ada tuning atau klaim bahwa konfigurasi ini optimal. Unigram tidak mempertahankan urutan kata; misalnya kata `not` tetap tersedia, tetapi hubungan frasa/negasinya tidak dimodelkan secara eksplisit.

## 7. Apa yang dipelajari dari train?

`fit_tfidf(train_text, test_text)` memiliki tiga langkah inti:

```python
vectorizer = TfidfVectorizer(...)  # Konfigurasi tetap yang dijelaskan di atas.
X_train = vectorizer.fit_transform(train_text)
X_test = vectorizer.transform(test_text)
```

Train menentukan daftar token dan IDF. Test hanya diproyeksikan ke daftar token yang sama. Setiap skenario memiliki vectorizer sendiri; vectorizer dari split acak tidak dipakai pada split signature. Pola ini mencegah vocabulary dan IDF mempelajari informasi dari test. [Panduan pencegahan data leakage sklearn](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage).

Dengan `smooth_idf=True`, untuk token `t` berlaku:

`idf(t) = log((1 + n_train) / (1 + df_train(t))) + 1`

`df_train(t)` adalah jumlah dokumen train yang memuat token, bukan jumlah seluruh pengulangan token. Bobot awal dokumen adalah `tf(t, d) × idf(t)`, lalu dibagi panjang L2 vektor dokumen. [Penjelasan pembobotan TF-IDF sklearn](https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting).

Satu alert dihitung sebagai satu dokumen. Signature berulang tetap ikut menghitung frekuensi dokumen, sehingga dominasi signature mempengaruhi IDF. Tidak dilakukan deduplikasi atau penyeimbangan data pada tahap ini.

Contoh aktual pada alert `monday:31`, token `closewait` memiliki IDF sekitar 3,163944 dan bobot TF-IDF 0,471867. Angka itu menyatakan bobot representasi teks, bukan probabilitas serangan atau feature importance model.

## 8. Hasil matriks aktual

| Skenario | X train | X test | Token unik test di luar vocabulary | Baris vektor nol pada test |
|---|---|---|---:|---:|
| Signature | 55.583 × 252 | 13.473 × 252 | 34 | 0 |
| Acak | 55.244 × 283 | 13.812 × 283 | 3 | 0 |

Jumlah kolom berbeda karena data train setiap skenario berbeda. Di dalam satu skenario, jumlah dan urutan kolom train/test sama. Signature baru dapat berbagi token yang sudah dikenal, sehingga tidak semua signature baru menjadi vektor nol. Token yang belum dikenal diabaikan ketika transform, tanpa memperluas vocabulary.

Matriks disimpan dalam format sparse. Hanya bobot nonzero yang disimpan secara efisien; notebook tidak mengubah seluruh matriks menjadi tabel dense. Pemeriksaan token yang belum dikenal bersifat diagnostik dan tidak digunakan untuk mengubah tokenizer atau memilih seed.

## 9. File keluaran yang digunakan pada tahap berikutnya

Direktori `data/processed/tfidf_v2/signature/` berisi skenario utama, sedangkan `data/processed/tfidf_v2/random/` berisi pembanding. Masing-masing hanya menyimpan lima artefak:

| File | Isi dan kegunaan |
|---|---|
| `train.csv` | Identitas, metadata singkat, teks bersih, dan label train. |
| `test.csv` | Kolom yang sama untuk test. |
| `X_train.npz` | Matriks sparse TF-IDF train. |
| `X_test.npz` | Matriks sparse TF-IDF test. |
| `tfidf_vectorizer.joblib` | Vocabulary, IDF, dan konfigurasi vectorizer hasil fit. |

Kolom CSV adalah `alert_id`, `day`, `flow_group`, `signature_clean`, dan `label`. Hanya teks yang digunakan sebagai fitur. **Baris ke-i matriks berpasangan dengan baris ke-i CSV pada skenario dan subset yang sama.** Jangan mengurutkan atau memfilter CSV tanpa menerapkan perubahan yang sama pada matriks.

Label tidak diekspor lagi ke file terpisah karena sudah ada dalam CSV. Nama fitur tersedia melalui `vectorizer.get_feature_names_out()`. Tabel lookup dapat dibangun kembali menggunakan `fit_lookup(train)` dari train yang tersimpan, sehingga tidak perlu artefak lookup tambahan. Ringkasan metrik berada pada output notebook, tanpa manifest atau laporan audit terpisah.

Contoh membaca hasil ketika tahap model nanti diizinkan:

```python
train = pd.read_csv(folder / "train.csv", dtype=str)
X_train = load_npz(folder / "X_train.npz")  # from scipy.sparse import load_npz
vectorizer = joblib.load(folder / "tfidf_vectorizer.joblib")
y_train = train["label"]
lookup, fallback = fit_lookup(train)
```

## 10. Peta sepuluh cell kode

1. Menentukan lokasi, seed, ukuran test, dan membaca input.
2. Memeriksa kelengkapan data serta memilih lima kolom eksperimen.
3. Membuat split dan memeriksa anggota train/test aktual.
4. Menampilkan overlap signature dan flow.
5. Membuat dan mengukur baseline lookup pada kedua skenario.
6. Memeriksa tokenisasi melalui contoh sintetis.
7. Fit TF-IDF pada train, transform test, dan memeriksa dimensi/vektor nol.
8. Menampilkan token test yang tidak ada dalam vocabulary.
9. Menjelaskan bobot nonzero satu contoh alert train.
10. Menyimpan lima artefak pada setiap skenario.

Empat tes pada `tests/test_tfidf.py` lulus: pemisahan kelompok/ID, keputusan lookup dan fallback, token keamanan, serta pencegahan token test masuk vocabulary/IDF. Seluruh sepuluh cell kode telah dijalankan pada dataset aktual.

## 11. Konteks untuk AI berikutnya

Ikuti standar S1 pada `AGENTS.md`. Kandidat utama tetap resolved v2, fitur hanya `signature_clean`, dan skenario utama adalah split signature. Lookup wajib hadir dalam perbandingan model pada split yang sama. Split acak hanya pembanding untuk kondisi signature yang banyak berulang.

Gunakan pembagian tersimpan saat melanjutkan pemodelan; jangan memilih ulang seed setelah melihat hasil test. Test tidak boleh dipakai untuk tuning. Jika cross-validation atau tuning diminta nanti, masukkan TF-IDF ke pipeline dan fit ulang di setiap fold train; matriks yang sudah di-fit pada seluruh train holdout tidak boleh dianggap bebas leakage untuk validasi internal.

Tidak ada Random Forest, pencarian parameter, resampling, atau evaluasi manfaat triase dalam tahap ini. Metode lebih lanjut menunggu permintaan pengguna. Catatan lama bahwa split/TF-IDF belum dikerjakan merupakan riwayat dan digantikan oleh panduan ini.
