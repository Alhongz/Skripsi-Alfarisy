# Audit dan restrukturisasi arsitektur Opsi 3

Tanggal keputusan: **19 Oktober 2026**. Metode resmi: RF dengan teks TF-IDF dan sembilan statistik snapshot. Model seluruh resolved untuk aplikasi dipisahkan dari hasil evaluasi pengembangan.

## Temuan audit dan perbaikannya

1. Nama Jumat pada skrip eksperimen masih `eve_friday_fixed.json`, sedangkan berkas bersih sekarang bernama `eve_friday.json`. Alur utama memakai nama baku dan memeriksa replay/stats/duplikasi. ID lama berawalan `friday_fixed:` tetap dipertahankan agar identitas data dan fold tidak berubah; `source_file` menunjukkan nama aktual.
2. Root mencampur eksperimen, pengujian, laporan, dan notebook. Semua dipisahkan sesuai tanggung jawab; tabel perpindahan lengkap ada di bawah. README sebelumnya kosong, kini menjadi titik awal belajar.
3. Notebook utama sebelumnya memakai teks saja dan split signature. Versi lama diarsipkan; empat notebook aktif kini memakai Opsi 3 dan fold koneksi tetap. SGKF memakai stratifikasi label × target tujuh signature sesuai desain pengembangan terdahulu.
4. Rumus fitur dan konfigurasi RF tersebar. `src/features.py` kini menjadi sumber rumus sembilan angka; eksperimen historis memakainya juga. `src/random_forest.py` menyediakan konfigurasi RF tetap dan `src/modeling.py` menyatukannya dengan encoder.
5. Belum ada pipeline full-fit siap inferensi. Kini penurunan fitur ikut diserialisasi bersama ColumnTransformer dan RF, sehingga aplikasi tidak perlu menulis ulang rumus atau melatih model saat prediksi.
6. `AGENTS.md` memuat arahan yang sudah digantikan. Versi sebelumnya diarsipkan, versi aktif mengikuti keputusan pengguna ini. Requirements disederhanakan menjadi dependensi langsung dengan versi terpasang; snapshot lama dipertahankan.

## Alur utama dan tanggung jawab modul

| Lokasi | Tanggung jawab |
| --- | --- |
| `src/config.py` | Path proyek, versi, jumlah data yang disepakati, seed/fold, tujuh target |
| `src/data.py` | Membaca EVE per baris, verifikasi replay, labeling v2, pemeriksaan terhadap referensi, seleksi resolved |
| `src/labeling.py` | Aturan pasangan koneksi dan rentang waktu GT yang sudah ada; logika label dipertahankan |
| `src/preprocessing.py` | Normalisasi teks sederhana dan validasi data dasar |
| `src/features.py` | Sembilan rumus snapshot, daftar fitur eksplisit, ColumnTransformer, konversi event alert |
| `src/baselines.py` dan `src/tfidf.py` | Lookup numerik/teks, fallback train-only; utilitas split teks lama tetap untuk arsip |
| `src/evaluation.py` | SGKF, kesamaan fold referensi, pemeriksaan overlap, CV dengan preprocessing train-only |
| `src/metrics.py` | Accuracy, balanced accuracy, macro-F1, kehilangan TP, pengurangan FP, bobot flow |
| `src/modeling.py` dan `src/random_forest.py` | Pipeline dan konfigurasi RF, fit seluruh resolved, save-load |
| `src/inference.py` | Muat model dan prediksi event alert tanpa training |
| `src/pipeline.py` | CLI seluruh alur atau per tahap |
| `src/experiments/` | Pembanding dan benchmark historis yang dipindahkan dari root |
| `tests/` | Pengujian lama dan baru dalam satu discovery |

Modul audit lama `audit_labeling_v2.py`, `evaluasi_flow.py`, dan `laporan_audit.py` dipertahankan karena dipakai bukti historis. Alur aktif memakai `evaluation.py`; utilitas pembentukan kelompok tetap berasal dari `evaluasi_flow.py` agar definisi dua arah tidak berubah.

## Rumus sembilan angka

| Fitur | Rumus/sumber |
| --- | --- |
| pkts_toserver, pkts_toclient | Counter paket snapshot alert masing-masing arah |
| bytes_toserver, bytes_toclient | Counter byte snapshot alert masing-masing arah |
| flow_age_seconds | timestamp alert − flow.start, dalam detik |
| client_packet_share | pkts_toclient / (pkts_toserver + pkts_toclient) |
| client_byte_share | bytes_toclient / (bytes_toserver + bytes_toclient) |
| bytes_per_packet_server | bytes_toserver / pkts_toserver |
| bytes_per_packet_client | bytes_toclient / pkts_toclient |

Counter negatif/noninteger/tidak hingga, umur negatif, dan pembagian nol menjadi missing. Imputer median ditambah indikator missing dipelajari saat fit. `keep_empty_features=True` menjaga kolom yang seluruhnya kosong di train; mengikuti sklearn, nilai pengganti kasus tersebut nol. Indikator hanya dibuat untuk fitur yang memiliki missing saat fit; ini mempertahankan konfigurasi eksperimen sebelumnya, bukan menambah fitur baru berdasarkan test.

`build_features` mengembalikan hanya `signature_clean` dan sembilan angka. IP/hari/port digunakan untuk labeling atau grup, bukan model. Timestamp dibutuhkan untuk menghitung umur, tetapi tidak masuk ColumnTransformer. Nilai turunan di CSV dihitung ulang saat inferensi supaya metadata luar tidak dapat menggantikan rumus snapshot. Pembacaan EVE hanya mengambil `flow` di dalam event alert, tidak melakukan join event `flow` akhir.

## Notebook utama

| Urutan | Notebook | Hasil |
| --- | --- | --- |
| 01 | `notebooks/01_dataset_labeling.ipynb` | dataset lengkap, ringkasan sumber, stats replay |
| 02 | `notebooks/02_preprocessing_features.ipynb` | `data/processed/opsi3/dataset_training.csv` |
| 03 | `notebooks/03_evaluasi_opsi3.ipynb` | keanggotaan/summary fold, OOF dan metrik CV |
| 04 | `notebooks/04_model_final.ipynb` | `models/pipeline_rf_context.joblib` |

Setiap notebook memiliki impor dan pembacaan input sendiri; jalankan berurutan untuk menghasilkan prasyaratnya. Tidak bergantung pada variabel kernel notebook sebelumnya. Semua menggunakan fungsi modul yang sama dengan CLI.

## Menjalankan ulang

Dari root repositori utama, dengan Python 3.14.3 dan environment penelitian:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
.\venv\Scripts\python.exe -X utf8 -m src.pipeline all
```

Atau per tahap: `python -m src.pipeline dataset`, `preprocess`, `evaluate`, lalu `train`. Alternatif interaktif: pilih kernel venv dan Run All notebook 01 → 04. File EVE/GT besar, sehingga notebook 01 membutuhkan waktu membaca beberapa GB; label dihitung ulang dari GT dan dibandingkan dengan referensi, tidak disalin untuk mengejar skor.

Prasyarat lokal: lima EVE, delapan CSV TrafficLabelling, dan folder referensi `data/processed/eksperimen_trafik_v3/run_20261016_focus7/` yang berisi dataset dan prediksi OOF sebelumnya. Referensi dipakai untuk mencegah perpindahan fold atau perubahan label diam-diam. File besar diabaikan Git; penyiapan data dibutuhkan ketika memindahkan proyek ke komputer lain. PCAP dan ruleset tetap dibutuhkan jika ingin memvalidasi makna keamanan setiap alert secara mendalam, tetapi tidak untuk mereproduksi pipeline saat ini.

Hasil aktif ditulis ke `data/processed/opsi3/`. Run ulang memperbarui artefak aktif dengan konfigurasi tetap; folder historis tidak ditimpa. Jika model pada path baku sudah ada, model tersebut disalin ke `models/archive/` sebelum diganti. Tidak ada hash/manifest kriptografi atau penghapusan dataset.

## Memuat untuk Streamlit

```python
import streamlit as st
from src.inference import load_pipeline, predict_alerts

@st.cache_resource
def get_model():
    return load_pipeline()

# daftar_event_alert_eve diperoleh dari input aplikasi.
hasil = predict_alerts(get_model(), daftar_event_alert_eve)
```

Alternatif langsung: `joblib.load("models/pipeline_rf_context.joblib")`, lalu `predict` dengan DataFrame berkolom `signature_clean`, `timestamp`, `flow_start`, `pkts_toserver`, `pkts_toclient`, `bytes_toserver`, `bytes_toclient`. Nilai timestamp/start dipakai untuk penurunan umur di langkah pertama. Pipeline berisi `snapshot` (FunctionTransformer) → `features` (ColumnTransformer) → `rf`. Aplikasi harus membawa package `src` serta versi library yang sesuai; model ini memakai fungsi bernama dari `src.features`, bukan lambda di notebook. Pemuatan tidak melakukan fit. `app/app.py` tetap belum berisi UI; yang disiapkan adalah model dan antarmuka pemanggilan Python.

Penggabungan tahap mengikuti [Pipeline sklearn](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.Pipeline.html). Artefak joblib harus dimuat dengan lingkungan yang sesuai dan hanya dari sumber yang dipercaya, sebagaimana [panduan persistensi sklearn](https://scikit-learn.org/stable/model_persistence.html). Metadata singkat versi/data tersimpan sebagai `training_info_` pada pipeline, tanpa file manifest tambahan.

## Batas interpretasi

### Temuan identitas transaksi saat verifikasi

Pemeriksaan duplikasi mula-mula memakai timestamp, nomor paket, signature, dan tuple. Kunci itu terlalu kasar: pada Jumat ada 92 alert dalam 18 kelompok yang berbagi kunci tersebut (74 pengulangan setelah baris pertama), tetapi seluruhnya mempunyai `tx_id` berbeda dalam kelompok masing-masing. Contoh di `data/eve_json/eve_friday.json` baris 9017–9025: paket 79799, flow 1746540617909270, signature 2013504, dengan tx_id berturut-turut 9 hingga 1 dan URL HTTP berbeda. Setelah identitas transaksi disertakan, tidak ada duplikasi pada 92 baris ini. Tidak ada pengulangan identitas paket/signature lintas flow pada Jumat.

Karena itu pemeriksaan replay sekarang membedakan transaksi HTTP, bukan menghapus alert yang berbagi paket. `tx_id` ditambahkan sebagai metadata audit pada dataset, **tidak sebagai fitur model**. Pemeriksaan masih menolak reset rangkaian replay, jumlah alert yang tidak cocok dengan stats, dan identitas Jumat yang berulang setelah tx_id disertakan. Ditambahkan regression test transaksi berbeda serta duplikasi transaksi sama. Ini koreksi pemeriksaan yang terlalu ketat saat restrukturisasi; label, jumlah baris, dan fold tidak diubah.

RF full-fit adalah model yang dipilih untuk aplikasi sesuai keputusan pengguna. Ia bukan model yang sudah dievaluasi pada test independen. Skor tetap berasal dari lima model CV, tidak dari prediksi training full-fit. Identitas koneksi, flow, serta kandidat GT dipisahkan; ini tidak menjamin semua bentuk bias atau leakage lain hilang. Domain, signature dan pola testbed masih dapat berulang.

Label masih proxy asosiasi flow; mayoritas resolved memakai toleransi timestamp CSV. Tidak ada label yang diubah untuk menaikkan skor. Pemilihan Opsi 3 tidak menghilangkan keterbatasan kelas langka/Heartbleed atau jumlah 105 teks unik. Hasil benchmark waktu pada laporan lama tidak boleh dianggap ukuran pipeline yang baru disederhanakan; benchmark baru dapat dijalankan bila diperlukan.

## Perpindahan berkas

| Sebelum | Sesudah |
| --- | --- |
| `eksperimen_metadata_alert.py` | `src/experiments/metadata_alert.py` |
| `eksperimen_metadata_alert.ipynb` | `notebooks/experiments/eksperimen_metadata_alert.ipynb` |
| `test_eksperimen_metadata_alert.py` | `tests/test_eksperimen_metadata_alert.py` |
| `eksperimen_pola_trafik.py` | `src/experiments/pola_trafik.py` |
| `eksperimen_pola_trafik.ipynb` | `notebooks/experiments/eksperimen_pola_trafik.ipynb` |
| `test_eksperimen_pola_trafik.py` | `tests/test_eksperimen_pola_trafik.py` |
| `perbandingan_lookup_rf.py` | `src/experiments/perbandingan_lookup_rf.py` |
| `perbandingan_lookup_rf.ipynb` | `notebooks/experiments/perbandingan_lookup_rf.ipynb` |
| `test_perbandingan_lookup_rf.py` | `tests/test_perbandingan_lookup_rf.py` |
| `hasil_eksperimen_metadata_alert.md` | `reports/hasil_eksperimen_metadata_alert.md` |
| `hasil_eksperimen_pola_trafik.md` | `reports/hasil_eksperimen_pola_trafik.md` |
| `laporan_perbandingan_lookup_rf.md` | `reports/laporan_perbandingan_lookup_rf.md` |
| `KONTEKSSKRIPSI.MD` | `docs/KONTEKSSKRIPSI.MD` |
| `notebooks/laporan_audit_labeling_evaluasi_v2.md` | `reports/archive/laporan_audit_labeling_evaluasi_v2.md` |
| `notebooks/panduan_01_labeling.md` | `reports/archive/panduan_01_labeling.md` |
| `notebooks/panduan_01_labeling_v2.md` | `reports/archive/panduan_01_labeling_v2.md` |
| `notebooks/panduan_02_preprocessing.md` | `reports/archive/panduan_02_preprocessing.md` |
| `notebooks/panduan_03_split_lookup_tfidf.md` | `reports/archive/panduan_03_split_lookup_tfidf.md` |
| `notebooks/panduan_04_random_forest.md` | `reports/archive/panduan_04_random_forest.md` |
| `notebooks/sampel_audit_labeling_v2.md` | `reports/archive/sampel_audit_labeling_v2.md` |
| `notebooks/01_labeling.ipynb` | `notebooks/archive/01_labeling.ipynb` |
| `notebooks/01_labeling_v2.ipynb` | `notebooks/archive/01_labeling_v2.ipynb` |
| `notebooks/02_preprocessing.ipynb` | `notebooks/archive/02_preprocessing.ipynb` |
| `notebooks/03_split_lookup_tfidf.ipynb` | `notebooks/archive/03_split_lookup_tfidf.ipynb` |
| `notebooks/04_random_forest.ipynb` | `notebooks/archive/04_random_forest.ipynb` |
| `notebooks/05_audit_labeling_evaluasi_flow.ipynb` | `notebooks/archive/05_audit_labeling_evaluasi_flow.ipynb` |

`README.md`, `AGENTS.md`, `LICENSE`, `.gitignore`, dan `requirements.txt` tetap berada di root. README/AGENTS/requirements diperbarui; LICENSE dan .gitignore dipertahankan. Pedoman/dependensi lama tersimpan di `docs/archive/`. Semua notebook lama dipertahankan, termasuk labeling v1. Notebook arsip bukan alur utama yang dijanjikan Run All pada sumber baru.

## Berkas yang dibuat dan diperbarui

Berkas baru:

- `src/__init__.py`, `src/config.py`, `src/data.py`, `src/features.py`, `src/baselines.py`, `src/metrics.py`, `src/evaluation.py`, `src/modeling.py`, `src/inference.py`, `src/pipeline.py`, dan `src/experiments/__init__.py`.
- Empat notebook utama 01–04 pada tabel di atas, serta `tests/test_context_pipeline.py`.
- `reports/restrukturisasi_opsi3.md`, `docs/archive/AGENTS_sebelum_opsi3.md`, dan `docs/archive/requirements_sebelum_opsi3.txt`.
- `models/pipeline_rf_context.joblib`: model full-fit versi `opsi3_20261019`, ukuran 795.443 byte (sekitar 0,76 MiB).
- Artefak aktif di `data/processed/opsi3/`: `dataset_snapshot_labeled.csv`, `dataset_training.csv`, `source_summary.csv`, `source_stats.csv`, `fold_assignments.csv`, `fold_summary.csv`, `oof_predictions.csv`, dan `metrics.csv`.

Berkas yang diperbarui: README/AGENTS/requirements, `src/random_forest.py` (factory konfigurasi bersama), impor pada modul/test/notebook eksperimen yang dipindahkan, dan bootstrap lokasi notebook arsip. Modul labeling v2 tidak diubah logikanya. Metadata audit `tx_id` ditambahkan pada output baru. Sumber EVE/CSV GT, output dataset lama, LICENSE, dan .gitignore tidak diubah oleh pekerjaan ini.

```text
root/
  README.md, AGENTS.md, LICENSE, .gitignore, requirements.txt
  src/                  modul pipeline utama
    experiments/        eksperimen dan benchmark terdahulu
  notebooks/            empat notebook utama + verifikasi environment
    experiments/        notebook pembanding
    archive/            notebook 01–05 versi sebelumnya
  tests/                seluruh unit tests
  reports/              laporan eksperimen + laporan ini
    archive/            panduan/audit terdahulu
  docs/                 konteks skripsi dan arsip pedoman/dependensi
  data/processed/opsi3/  artefak aktif
  models/               pipeline_rf_context.joblib
  app/                  lokasi antarmuka, belum dikembangkan
```

## Bukti verifikasi aktual

- **46 dari 46 unit test lulus**, tanpa skipped test. Perintah: `python -m unittest discover -s tests -q`. Cakupan: labeling/toleransi waktu/konflik, preprocessing, TF-IDF train-only, lookup, pembentukan kelompok, rumus angka, missing, penolakan statistik masa depan, transaksi HTTP berbeda, perubahan label/snapshot, dan serialisasi.
- **Empat notebook utama lulus Run All, total 13 sel kode** (3 + 3 + 4 + 3), dengan output aktual tersimpan dan tanpa error. Seluruh fungsi CLI yang melakukan pekerjaan juga dipanggil oleh notebook; entry point `python -m src.pipeline --help` berhasil diperiksa. Tidak menjalankan ulang CLI `all` secara redundan setelah semua notebook berhasil.
- Kelima EVE terbaca tanpa JSON rusak; masing-masing menunjukkan satu rangkaian replay dan jumlah alert sama dengan stats akhir. Jumat: 7.829 alert, 0 identitas berulang sesudah `tx_id` disertakan. Sebanyak 74 pengulangan pada kunci kasar merupakan bagian dari 92 alert/18 kelompok transaksi yang dijelaskan di atas, bukan baris yang dihapus.
- Label dihitung ulang dari GT untuk semua hari dan cocok dengan referensi: **73.572 total**, **35.100 TP**, **33.121 FP**, **5.351 UNRESOLVED**; resolved **68.221**, signature unik **105**, cakupan **92,73%**. Snapshot sumber dan keputusan per alert dibandingkan tanpa hash. Nama sumber Jumat diperbarui, identitas alert/fold tetap.
- Keanggotaan SGKF direproduksi dan sama dengan fold focus7. Setiap alert menjadi test sekali; overlap flow/koneksi/kandidat GT pada kelima fold **nol**.
- Pemeriksaan terpisah atas OOF hasil baru dan hasil 16 Oktober menunjukkan seluruh ID/fold/label serta prediksi lookup signature, lookup numerik rentang, dan RF **identik**. Ini bukti bahwa refactoring mempertahankan hasil pengembangan, bukan meningkatkan skor lewat perubahan label/split.
- Pipeline full-fit berisi `snapshot`, `features`, `rf`, dengan **100 pohon**. Prediksi pada seluruh 68.221 baris sama sebelum/sesudah penyimpanan joblib. Pemuatan juga berhasil pada proses Python baru dan dapat langsung memprediksi tanpa `.fit()`.
- Satu pemeriksaan pemuatan pada proses baru mengukur `joblib.load` sekitar **0,057 detik** setelah impor pustaka. Ini pemeriksaan fungsi pemuatan, bukan benchmark latensi aplikasi atau janji pemuatan selalu instan.
- Seluruh **14 dependensi langsung** pada requirements cocok dengan versi terpasang. Package `src` dan environment yang kompatibel harus disertakan saat model dipakai aplikasi.

Ringkasan CV setelah refactoring (tetap evaluasi pengembangan):

| Cakupan | Metode | Accuracy | Balanced accuracy | TP salah tersisih | FP tetap lolos |
| --- | --- | --- | --- | --- | --- |
| Tujuh signature (19.562 alert) | Lookup signature | 92,62% | 91,56% | 172 | 1.272 |
| Tujuh signature | Lookup numerik rentang | 97,05% | 96,58% | 44 | 534 |
| Tujuh signature | RF konteks | 99,86% | 99,85% | 9 | 19 |
| Seluruh resolved (68.221) | RF konteks | 99,95% | 99,95% | 15 | 19 |

Dari 15 TP seluruh resolved yang tersisih, 4 adalah seluruh alert TP Heartbleed dalam versi ini. Keterbatasan tersebut tetap berlaku; penyimpanan pipeline bukan validasi keamanan atau generalisasi eksternal.

