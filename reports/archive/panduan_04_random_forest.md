> **Catatan perpindahan 19 Oktober 2026:** dokumen ini merekam tahap terdahulu. Arsitektur aktif dan lokasi baru dijelaskan pada README serta reports/restrukturisasi_opsi3.md. Nama/path lama di dalam isi merupakan jejak historis.

# Panduan tahap 4: Random Forest awal

Dikerjakan 10 Oktober 2026 pada repositori utama. Notebook `04_random_forest.ipynb` telah dijalankan dengan data aktual. Kode inti berada di `src/random_forest.py`, mengikuti standar S1 pada `AGENTS.md`.

**Hasil utama:** RF berhasil dilatih dan disimpan, tetapi pada split signature memprediksi seluruh test sebagai FP. Akurasi 72,72% disertai recall TP 0%. Model awal ini belum memenuhi kebutuhan penyaringan alert yang harus mempertahankan alert terkait serangan. Hasil tersebut harus dilaporkan apa adanya.

## 1. Tujuan dan batas pekerjaan

Tahap ini melatih RF awal, membandingkannya dengan lookup, membaca kesalahan, dan menyimpan model serta prediksi. Konfigurasi awal tetap; tidak ada GridSearch, cross-validation, pengaturan threshold, resampling, atau model lain. Evaluasi manfaat triase secara operasional belum dilakukan.

Urutannya adalah **baca split/fitur tahap 3 → bentuk lookup dari train → latih RF pada train → prediksi test → bandingkan metrik → simpan**. Dataset sumber, labeling, preprocessing, split, serta vocabulary/IDF tidak diubah.

## 2. Input yang dipakai

Setiap folder `data/processed/tfidf_v2/signature/` dan `random/` menyediakan `train.csv`, `test.csv`, `X_train.npz`, `X_test.npz`, serta `tfidf_vectorizer.joblib`.

| Skenario | Train | Test | Fitur | Keterangan |
|---|---:|---:|---:|---|
| Signature, utama | 55.583 | 13.473 | 252 | 84 signature train, 21 signature test; overlap signature nol |
| Acak, pembanding | 55.244 | 13.812 | 283 | 76 signature bersama pada train/test |

CSV dibaca menggunakan `dtype=str` untuk menjaga identitas alert. Matriks sparse dibaca melalui `load_npz`. Target diambil dari kolom `label`, sedangkan input model hanya matriks TF-IDF dari `signature_clean`.

Urutan baris CSV harus sesuai dengan matriks. Notebook tidak mengurutkan atau memfilter baris sebelum training. Metadata seperti ID, hari, flow, dan label tidak dijadikan fitur. Pemeriksaan shape dan ID membantu menemukan masalah dasar; pemeriksaan tersebut bukan bukti bahwa isi berkas tidak pernah berubah.

## 3. Bagaimana Random Forest bekerja?

RF membangun banyak pohon keputusan. Bootstrap membuat sampel train dengan pengembalian, sedangkan pemilihan sebagian fitur saat pemisahan membantu menghasilkan pohon yang berbeda. Prediksi sklearn memakai rata-rata probabilitas kelas dari pohon, kemudian memilih kelas dengan nilai tertinggi. Jumlah pohon tidak menambah informasi baru ke data yang hanya memiliki sedikit teks unik. [Dokumentasi RandomForestClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html).

Fungsi `train_random_forest(X_train, y_train)` menerima data train saja. Bagian paling penting adalah:

```python
model = RandomForestClassifier(...)  # Konfigurasi tetap di src/random_forest.py.
model.fit(X_train, y_train)
return model
```

`fit` membangun pohon dari bobot token dan label train. `predict(X_test)` menerapkan pohon yang sudah terbentuk tanpa melatih ulang.

## 4. Parameter percobaan awal

| Parameter | Nilai | Alasan pemilihan |
|---|---|---|
| `n_estimators` | 100 | Titik awal standar, sebelum optimasi. |
| `criterion` | `gini` | Mengukur ketidakmurnian label pada pemisahan pohon. |
| `max_depth` | `None` | Mengikuti konfigurasi awal tanpa batas kedalaman tambahan. |
| `min_samples_split` | 2 | Nilai awal minimum untuk memisahkan node. |
| `min_samples_leaf` | 1 | Nilai awal minimum anggota daun. |
| `max_features` | `sqrt` | Mempertimbangkan sebagian fitur pada setiap pemisahan. |
| `bootstrap` | `True` | Variasi sampel train antar pohon. |
| `class_weight` | `None` | Mengikuti distribusi alert train tanpa pembobotan tambahan. |
| `random_state` | 42 | Mengulang eksperimen dengan seed yang sama. |
| `n_jobs` | -1 | Memakai CPU secara paralel untuk mempercepat eksekusi. |

Konfigurasi sama untuk kedua skenario dan ditulis sebelum hasil RF pada test dilihat. Tidak ada klaim bahwa konfigurasi ini optimal. Kelas train tidak diseimbangkan ulang; dominasi signature dan konflik label pada teks identik masih menjadi keterbatasan. Parameter lengkap dapat diperiksa melalui `model.get_params()`.

## 5. Lookup tetap menjadi pembanding wajib

Lookup dibentuk kembali menggunakan `fit_lookup(train)` dari tahap 3. Signature dikenal memakai label mayoritas signature pada train. Signature baru memakai mayoritas global train. Jika seri, pilihan adalah TP. Semua keputusan ini berasal dari train.

Pada split signature, seluruh teks test belum dikenal sehingga lookup selalu menggunakan fallback TP. Pada split acak, coverage lookup sekitar 99,98%. Lookup dan RF diuji pada baris test yang sama **di dalam setiap skenario**. Test antar skenario berbeda; skor antarskenario tidak boleh dianggap perbandingan berpasangan pada alert identik.

## 6. Arti metrik dan kesalahan

Fungsi `classification_metrics` menghitung accuracy, balanced accuracy, macro-F1, precision/recall kedua kelas, serta dua arah kesalahan. `classification_report` juga menampilkan F1 dan support per kelas. [Rujukan classification_report](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.classification_report.html).

- **Accuracy:** proporsi seluruh prediksi yang benar.
- **Balanced accuracy:** rata-rata recall kelas TP dan FP.
- **Macro-F1:** rata-rata F1 kedua kelas dengan bobot kelas sama.
- **Precision TP:** proporsi aktual TP di antara prediksi TP.
- **Recall TP:** proporsi aktual TP yang dipertahankan sebagai TP.
- **Precision FP:** proporsi aktual FP di antara prediksi FP.
- **Recall FP:** proporsi aktual FP yang berhasil dikenali sebagai FP.

Nama kelas dataset `TP`/`FP` tidak sama dengan nama empat sel confusion matrix. Agar tidak rancu, ekspor memakai nama panjang `aktual_TP_prediksi_FP` dan `aktual_FP_prediksi_TP`. Jika suatu kelas tidak pernah diprediksi, precision kelas tersebut tidak terdefinisi; `zero_division=0` menampilkannya sebagai nol.

Jika prediksi FP kelak digunakan untuk menekan alert, **aktual TP yang diprediksi FP** adalah kesalahan yang dapat menghilangkan alert terkait serangan. Jumlah prediksi FP yang tinggi saja bukan bukti manfaat triase.

## 7. Hasil aktual

| Skenario | Metode | Accuracy | Balanced accuracy | Macro-F1 | Recall TP | Recall FP |
|---|---|---:|---:|---:|---:|---:|
| Signature | Lookup | 27,28% | 50,00% | 21,44% | 100,00% | 0,00% |
| Signature | RF | 72,72% | 50,00% | 42,10% | **0,00%** | 100,00% |
| Acak | Lookup | 97,89% | 97,86% | 97,88% | 99,49% | 96,23% |
| Acak | RF | 97,91% | 97,88% | 97,91% | 99,49% | 96,27% |

Akurasi train RF sekitar 98,38% pada skenario signature dan 97,90% pada skenario acak. Akurasi train hanya diagnostik kemampuan menyesuaikan data yang sudah dilihat.

Confusion matrix RF pada split signature:

| Aktual / prediksi | TP | FP |
|---|---:|---:|
| TP | 0 | 3.676 |
| FP | 0 | 9.797 |

RF menganggap semua 13.473 alert test sebagai FP. Akurasi 72,72% berasal dari proporsi aktual FP dalam test; balanced accuracy tetap 50%. Jadi, peningkatan accuracy dibanding lookup tidak berarti keberhasilan mempertahankan serangan. Recall TP nol adalah keterbatasan utama model awal ini.

Seluruh aktual TP pada test utama berasal dari tiga signature berikut:

| Signature | Aktual TP yang diprediksi FP | Skor TP RF, kira-kira |
|---|---:|---:|
| `suricata stream packet with invalid ack` | 1.838 | 0,486466 |
| `suricata stream shutdown rst invalid ack` | 1.766 | 0,393492 |
| `suricata stream fin2 fin with wrong seq` | 72 | 0,190718 |

Pada seluruh test utama, skor TP tertinggi sekitar 0,486466. `predict()` tetap memilih FP. Angka yang dekat 0,5 tidak menjadi alasan untuk mengganti threshold setelah melihat label test. Jika pemilihan threshold diperlukan, harus ada rancangan validasi dari train pada tahap tersendiri.

Pada split acak, RF membuat 289 kesalahan dibanding 292 kesalahan lookup. Keduanya salah menekan 36 aktual TP. RF mengurangi aktual FP yang diprediksi TP dari 256 menjadi 253. Selisihnya hanya **3 prediksi benar**, sekitar 0,0217 poin persentase accuracy, tanpa bukti signifikansi statistik.

Ketiga perbedaan tersebut merupakan aktual FP dengan teks `suricata tls invalid certificate`, `suricata http host header invalid`, dan `et info exe - served inline http`. RF memprediksi FP, sementara lookup memakai prediksi TP. Skor acak yang tinggi tidak cukup membuktikan keunggulan besar dibanding hafalan signature.

## 8. Feature importance dan batas penjelasan

Notebook menampilkan sepuluh token teratas menggunakan `feature_importances_`. Ukuran ini berasal dari penurunan impurity selama training, dan dipasangkan dengan nama fitur vectorizer skenario yang sama. Nilainya bukan probabilitas serangan atau bukti sebab-akibat. [Penjelasan resmi feature importance RF](https://scikit-learn.org/stable/auto_examples/ensemble/plot_forest_importances.html).

Pada model utama, token teratas antara lain `command`, `malware`, `error`, dan `windows`. Temuan ini konsisten dengan dominasi signature malware pada data train yang sudah dibahas dalam panduan labeling. Itu merupakan interpretasi dari hasil, belum membuktikan satu penyebab tunggal kegagalan generalisasi.

Hasil utama berasal dari satu holdout berisi 21 signature test. Masih ada 1.842 flow bersama pada split signature. Karena itu, belum dapat disimpulkan bahwa semua konfigurasi RF akan gagal, atau bahwa model telah dievaluasi pada flow/hari/keluarga serangan yang seluruhnya baru.

## 9. Apa yang disimpan?

| File | Isi |
|---|---|
| `models/random_forest_v2/signature/pipeline_rf.joblib` | Vectorizer utama dan RF utama yang sudah dilatih. |
| `models/random_forest_v2/random/pipeline_rf.joblib` | Vectorizer pembanding dan RF pembanding yang sudah dilatih. |
| `data/processed/random_forest_v2/metrics.csv` | Empat baris metrik: dua metode pada dua skenario. |
| `data/processed/random_forest_v2/test_predictions.csv` | 27.285 baris prediksi test gabungan kedua skenario, sembilan kolom. |

Kolom prediksi adalah `skenario`, `alert_id`, `day`, `flow_group`, `signature_clean`, `label`, `prediksi_lookup`, `prediksi_rf`, dan `score_TP_rf`. Identitas prediksi adalah pasangan skenario dan alert_id karena suatu alert dapat muncul pada test kedua skenario.

Pipeline dibuat dari objek yang sudah fitted:

```python
pipeline = Pipeline([
    ("tfidf", vectorizer),
    ("random_forest", model),
])
joblib.dump(pipeline, path_model)
```

Constructor tidak melatih ulang TF-IDF. Pipeline ini menerima **teks signature yang sudah dinormalisasi**; bukan EVE JSON atau metadata jaringan. `score_TP_rf` diambil dari posisi kelas TP pada `model.classes_`. Skor tersebut belum dikalibrasi dan tidak dapat dianggap kepastian serangan nyata.

Contoh memakai kembali model untuk memeriksa hasil eksperimen:

```python
pipeline = joblib.load(path_model)
prediksi = pipeline.predict(test["signature_clean"])
```

Normalisasi teks mentah dilakukan dahulu melalui fungsi preprocessing yang sudah ada. Tidak ada refit pada gabungan train+test. Model tersimpan adalah kandidat eksperimen awal, bukan model produksi yang telah dinyatakan layak.

## 10. Peta sembilan cell kode

1. Menentukan lokasi dan memuat library/fungsi.
2. Membaca split, matriks, vectorizer, dan memeriksa kondisi dasar.
3. Menghitung lookup dari train dan memprediksi test.
4. Melatih dua RF terpisah dengan konfigurasi sama; melihat accuracy train.
5. Memprediksi test dan mengambil skor kelas TP.
6. Membandingkan metrik dan confusion matrix pada test yang sama.
7. Menampilkan signature yang menyumbang kesalahan terbesar.
8. Membaca feature importance dari train.
9. Menyimpan dua pipeline, tabel metrik, dan tabel prediksi.

Dua tes pada `tests/test_random_forest.py` lulus: arah penghitungan kesalahan/recall, serta konsistensi pipeline fitted terhadap prediksi matriks sparse tanpa fit pada test. Sembilan cell kode telah dijalankan. Kedua pipeline tersimpan juga dimuat kembali dan menghasilkan prediksi yang sama pada seluruh test masing-masing skenario. Tidak ada hash, manifest, atau pemeriksaan round-trip CSV.

## 11. Konteks AI dan kelanjutan

Tahap RF awal selesai secara implementasi; kualitas generalisasinya belum memenuhi tujuan triase. Pertahankan hasil negatif ini sebagai hasil eksperimen, bukan mengubah split/seed/label untuk meningkatkan angka.

Saat melanjutkan, lookup tetap wajib, skenario signature tetap utama, dan fitur hanya teks. Tuning/CV atau pemilihan threshold perlu diminta dan dirancang terpisah. Jika diizinkan, fit TF-IDF pada setiap fold train melalui pipeline; jangan memakai matriks hasil fit seluruh train sebagai fitur tetap untuk validasi internal. Test saat ini sudah dievaluasi dan tidak boleh dijadikan data untuk memilih parameter.

Belum ada Naive Bayes, GridSearch, kalibrasi, threshold alternatif, dashboard, atau penekanan alert otomatis. Catatan lama yang menyebut RF belum dikerjakan merupakan riwayat dan digantikan oleh status ini.
