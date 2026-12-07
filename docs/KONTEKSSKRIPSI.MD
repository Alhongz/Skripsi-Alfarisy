> **Catatan perpindahan 19 Oktober 2026:** dokumen ini merekam tahap terdahulu. Arsitektur aktif dan lokasi baru dijelaskan pada README serta reports/restrukturisasi_opsi3.md. Nama/path lama di dalam isi merupakan jejak historis.

> **Audit labeling dan evaluasi, 12 Oktober 2026 — status terbaru**
>
> Laporan utama `notebooks/laporan_audit_labeling_evaluasi_v2.md`, bukti `notebooks/sampel_audit_labeling_v2.md`, notebook `05_audit_labeling_evaluasi_flow.ipynb`.
> Seluruh 74.435 alert direproduksi tanpa perbedaan label/alasan/kandidat. Tetap 35.100 TP, 33.956 FP, 5.379 UNRESOLVED. Cakupan resolved 92,77%; 57.160/69.056 resolved bergantung toleransi waktu.
> Makna TP/FP adalah asosiasi dengan flow serangan/BENIGN, bukan kebenaran rule pada paket. Audit 69 sampel memeriksa 112 relasi kandidat/interval dari field mentah dengan parser terpisah; validasi keamanan belum final.
> **Temuan prioritas: EVE Jumat mengandung dua rangkaian replay, 863 + 7.829 alert, dan 857 pasangan bermetadata sama dengan flow_id berbeda.** Verifikasi log/perintah/PCAP/ruleset sebelum dataset final. Tidak ada baris atau label dihapus.
> Evaluasi awal sudah dijalankan dengan 5-fold StratifiedGroupKFold seed 42, kelompok hari+tuple dua arah: nol overlap flow/tuple/GT; 835 pasangan ulang resolved berada pada fold sama. Ini evaluasi koneksi berbeda, bukan signature/hari/jaringan baru. TF-IDF dan lookup fit hanya train; RF awal 100 pohon tanpa tuning.
> OOF lengkap: RF balanced accuracy 97,8675%, macro-F1 97,8922%, recall TP 99,4929%; 32.680 negatif dan 178 positif tersisih. Lookup 32.674 negatif dan 172 positif tersisih. RF kehilangan 175/2.747 flow positif (6,37%). Manfaat tambahan RF belum meyakinkan.
> Tanpa signature dominan, prediksi RF dan lookup identik; sumber tetap utuh. Mean±SD, setiap fold, OOF, statistik replay, dan pasangan ulang tersimpan di `data/processed/audit_evaluasi_v2_20261012/`.
> **Hasil evaluasi bersifat sementara pada korpus saat ini**, bukan klaim final pengurangan false positive keamanan. Tuning, antarmuka, dan pemilihan dataset eksternal ditunda. Dahulukan validasi asal replay Jumat dan bukti keamanan sampel.
> Catatan lama tentang split signature sebagai satu-satunya evaluasi utama merupakan riwayat. Split signature dan split koneksi menjawab pertanyaan berbeda; jangan menyamakan kesimpulannya.

> **Random Forest awal, 10 Oktober 2026 — status terbaru**
>
> Notebook: `notebooks/04_random_forest.ipynb`; panduan: `notebooks/panduan_04_random_forest.md`; kode: `src/random_forest.py`.
> Memakai split dan TF-IDF tahap 3 tanpa refit atau perubahan anggota. Dua RF dilatih terpisah dengan 100 pohon, seed 42, parameter awal standar, class_weight=None.
> **Temuan utama: pada split signature, RF memprediksi semua 13.473 alert test sebagai FP.** Accuracy 72,72%, balanced accuracy 50%, macro-F1 42,10%, recall TP 0%. Seluruh 3.676 aktual TP salah diprediksi FP. Model awal belum layak untuk penyaringan alert otomatis.
> Pada split acak, accuracy RF 97,91% dan lookup 97,89%; RF hanya menambah tiga prediksi benar. Keduanya salah memprediksi 36 aktual TP sebagai FP. Skor acak tidak membuktikan keunggulan besar dibanding hafalan signature.
> Fitur tetap hanya teks. Pipeline utama/pembanding disimpan di `models/random_forest_v2/signature/pipeline_rf.joblib` dan `models/random_forest_v2/random/pipeline_rf.joblib`. Pipeline berisi vectorizer dan RF fitted, menerima signature_clean.
> Hasil penelitian: `data/processed/random_forest_v2/metrics.csv` (empat baris) dan `test_predictions.csv` (27.285 baris, sembilan kolom). Tabel prediksi memakai pasangan skenario dan alert_id sebagai identitas.
> Dua tes perilaku lulus, sembilan cell kode dijalankan, dan kedua pipeline dimuat kembali dengan hasil prediksi sama pada seluruh test. Kode tetap sederhana tanpa hash/manifest/round-trip CSV.
> **Tahap RF awal selesai secara implementasi; hasil generalisasi belum memenuhi kebutuhan triase.** Tidak ada tuning, CV, threshold alternatif, kalibrasi, Naive Bayes, atau deployment. Pertahankan hasil ini dan jangan memilih parameter/seed dari skor test.
> Lookup tetap pembanding wajib; split signature tetap utama. Jika tuning/CV diminta nanti, fit TF-IDF pada setiap fold train melalui pipeline. Keterbatasan 21 signature test dan 1.842 flow bersama tetap berlaku.
> Catatan di bawah yang menyebut RF belum dikerjakan merupakan riwayat dan digantikan oleh status ini.

> **Tahap split, lookup, dan TF-IDF, 9 Oktober 2026 — status terbaru**
>
> Notebook baru: `notebooks/03_split_lookup_tfidf.ipynb`; panduan: `notebooks/panduan_03_split_lookup_tfidf.md`; fungsi: `src/tfidf.py`.
> Input hasil preprocessing v2 tetap 69.056 alert, 105 signature, 35.100 TP, dan 33.956 FP.
> Split utama menggunakan signature_clean sebagai kelompok, test_size=0.20 dan seed 42: train 55.583 alert/84 signature, test 13.473 alert/21 signature, overlap signature nol.
> Split acak berstrata hanya pembanding: train 55.244 alert, test 13.812 alert, 76 signature muncul pada kedua sisi. Split signature masih memiliki 1.842 flow bersama; jangan mengklaim pemisahan flow/hari/keluarga serangan.
> Baseline lookup wajib: label mayoritas per signature train; signature baru memakai mayoritas global train; seri memilih TP. Coverage lookup 0% pada split utama dan sekitar 99,98% pada split acak. Akurasi masing-masing 27,28% dan 97,89%; ini skor lookup, bukan TF-IDF atau RF.
> TF-IDF unigram memakai token_pattern eksplisit yang menjaga penghubung internal CVE/versi. Setiap skenario memiliki vectorizer sendiri, fit train dan transform test. Dimensi fitur utama 252, pembanding 283; tidak ada baris vektor nol.
> Artefak berada di `data/processed/tfidf_v2/signature/` dan `random/`: train.csv, test.csv, X_train.npz, X_test.npz, serta tfidf_vectorizer.joblib. Urutan baris CSV dan matriks berpasangan.
> Empat tes tahap baru lulus dan seluruh sepuluh cell kode notebook telah dijalankan. Tidak ada manifest, hash antarberkas, atau inventaris tambahan.
> **Berhenti pada TF-IDF dan baseline lookup. Belum ada Random Forest, tuning, cross-validation, atau evaluasi manfaat triase.** Gunakan split tersimpan untuk kelanjutan; bila CV/tuning diminta, fit TF-IDF di setiap fold train.
> Catatan sebelumnya bahwa split/TF-IDF belum dikerjakan adalah riwayat dan digantikan status ini.

> **Revisi gaya kode S1, 9 Oktober 2026 — status terbaru**
>
> Labeling dan preprocessing disederhanakan sesuai permintaan pengguna; standar untuk perubahan berikutnya ada di `AGENTS.md`.
> Gunakan `notebooks/01_labeling_v2.ipynb`, `notebooks/02_preprocessing.ipynb`, dan kedua panduan pasangannya.
> Tidak ada lagi hash antarberkas, manifest, inventaris collision, round-trip CSV, atau assertion terhadap flag status konstan.
> `src/labeling.py` mempertahankan tuple dua arah, interval flow, serta konflik kandidat. Hasil seluruh 74.435 alert tetap sama: 35.100 TP, 33.956 FP, 5.379 UNRESOLVED.
> `src/preprocessing.py` menjalankan normalisasi Pandas dan validasi esensial. Hasil 69.056 baris/30 kolom; hanya `signature_clean` ditambahkan. `signature_changed` telah dihapus.
> Signature unik tetap 105, perubahan whitespace 0. Normalisasi merupakan persiapan data, bukan kontribusi metode atau bukti perbaikan performa.
> Penyimpanan aktif hanya tiga CSV labeling dan satu CSV preprocessing. Versi kode/laporan lama tersimpan di `data/processed/arsip_sebelum_penyederhanaan_20261009/` dan tidak dibaca pipeline.
> Sembilan tes perilaku serta seluruh 8 cell kode labeling dan 6 cell kode preprocessing lulus. Perbandingan saat revisi memastikan label, anggota subset, dan teks bersih tetap sama.
> Belum ada split, fit TF-IDF, atau model. Saat TF-IDF diminta, tetapkan `token_pattern` secara eksplisit; tanda hubung di CSV tidak menjamin token utuh.
> **Catatan di bawah adalah riwayat. Penyebutan `signature_changed`, manifest, dan jumlah tes/cell lama telah digantikan oleh revisi ini.**

> **Pembaruan preprocessing, 9 Oktober 2026**
>
> Langkah 2 selesai pada [notebooks/02_preprocessing.ipynb](notebooks/02_preprocessing.ipynb).
> Panduan dan konteks AI ada di [notebooks/panduan_02_preprocessing.md](notebooks/panduan_02_preprocessing.md).
> Input utama adalah `data/processed/labeling_v2/dataset_alert_training_v2.csv`; hasil berada di `data/processed/preprocessing_v2/`.
> 69.056 alert dan label asli tetap utuh. Lowercase dan perapian whitespace menambahkan `signature_clean` serta `signature_changed`.
> Signature unik tetap 105; tidak ada collision, penghapusan alert, atau relabeling.
> **Belum ada split, TF-IDF, training, tuning, atau evaluasi. Pengguna meminta berhenti pada preprocessing untuk diperiksa terlebih dahulu.**
> Kode ada di `src/preprocessing.py`; 7 tes dan 10 cell kode telah lulus. Seluruh riwayat konteks di bawah dipertahankan.

> **Pembaruan labeling, 5 Oktober 2026**
>
> Versi baru tersedia di [notebooks/01_labeling_v2.ipynb](notebooks/01_labeling_v2.ipynb).
> Penjelasan lengkap dan konteks AI terdapat di [notebooks/panduan_01_labeling_v2.md](notebooks/panduan_01_labeling_v2.md).
> Kode inti berada di `src/labeling.py`; hasil audit berada di `data/processed/labeling_v2/`.
> V2 memakai tuple koneksi dua arah dan interval flow, menghasilkan 35.100 TP, 33.956 FP, serta 5.379 UNRESOLVED dari 74.435 alert.
> Sebanyak 69.056 alert masuk subset biner resolved. Fitur model tetap hanya teks signature.
> Notebook `01_labeling.ipynb`, panduan `panduan_01_labeling.md`, dan CSV lama tetap utuh sebagai baseline waktu-saja.
> Bagian pelabelan dan status lama di bawah merupakan riwayat proyek; gunakan panduan v2 untuk keputusan dan hasil terbaru.

# Dokumentasi Proyek & Konteks Pengembangan Skripsi

> **File:** `PROGRESS_TRACKER.md`
> **Terakhir diperbarui:** Oktober 2026
> **Penulis:** Alfarisy Nafaro Gymnastiar — NPM 140810230020

---

## 1. Metadata Proyek

| Atribut | Detail |
|---|---|
| **Judul Skripsi** | Klasifikasi Teks Alert Suricata Menggunakan TF-IDF dan Random Forest untuk Mengurangi False Positive pada Triase Keamanan |
| **Program Studi** | Teknik Informatika, FMIPA, Universitas Padjadjaran (Unpad) |
| **NPM** | 140810230020 |
| **Pembimbing 1** | Dr. Setiawan Hadi, M.Sc., CS. |
| **Pembimbing 2** | Rudi Rosadi, S.Si., M.Kom. |

### Target Deliverables

1. **Paper Skripsi** — BAB I–V lengkap mengikuti template dan standar penulisan Unpad
2. **Model ML** — Pipeline TF-IDF + Random Forest terlatih, disimpan sebagai `vectorizer.pkl` dan `model_rf.pkl`
3. **Antarmuka Dashboard** — Aplikasi Streamlit untuk upload `eve.json`, klasifikasi otomatis, dan visualisasi Alert Reduction Rate + Feature Importance

### Arsitektur Lingkungan

┌────────────────────────────────────────────────────────┐
│ KOMPUTER DESKTOP │
│ (i5 Gen 13 / RTX 4060 / RAM 16GB) │
│ │
│ ┌──────────────────────┐ ┌────────────────────────┐ │
│ │ WSL2 (Ubuntu 24) │ │ Windows (VS Code) │ │
│ │ ───────────────── │ │ ─────────────────── │ │
│ │ • Suricata 7.0.3 │ │ • Python venv │ │
│ │ • PCAP Replay │ │ • Jupyter Notebook │ │
│ │ • eve.json output │ │ • Streamlit App │ │
│ │ │ │ • Git (GitHub) │ │
│ └──────────────────────┘ └────────────────────────┘ │
└────────────────────────────────────────────────────────┘

Prinsip pemisahan:

WSL → semua pekerjaan yang membutuhkan tools Linux (Suricata)
Windows venv → semua pekerjaan Python/ML/data science
File eve.json dibaca langsung dari path Windows ke file di disk

---

## 2. Kemajuan yang Telah Dicapai

### 2.1 Standar Penulisan Akademik

- Hierarki subbab mengikuti konvensi skripsi Unpad: maksimal 3 level angka (3.1.1), diikuti huruf kapital A, B, C untuk sub-bagian di dalamnya — **tidak menggunakan 3.1.1.1**
- Setiap subbab yang memiliki sub-subbab wajib memiliki paragraf pengantar transisi sebelum masuk ke sub-subbab pertama
- Setiap paragraf minimal 5 kalimat (boleh 3 jika konten memang tidak memungkinkan lebih)
- Tidak menggunakan M-dash atau konstruksi titik dua dalam kalimat prosa (misalnya menghindari "FN: model memprediksi..."); menggunakan kata sambung bahasa Indonesia yang tepat sebagai gantinya
- Format tabel kebutuhan sistem mengikuti gaya kakak tingkat NPM 140810210040
- Daftar referensi mengikuti format APA, maksimal 10 tahun terakhir kecuali untuk paper fondasional algoritma (Breiman 2001 untuk Random Forest, Salton & Buckley 1988 untuk TF-IDF, McCallum & Nigam 1998 untuk Naive Bayes)

### 2.2 Konfigurasi Suricata & PCAP Replay

**Mengapa file PCAP di-replay dari dalam filesystem native WSL (`~/`) bukan dari `/mnt/d/`:**
- Membaca file dari `/mnt/` melibatkan layer translasi 9P protocol antara filesystem Linux dan NTFS Windows
- Overhead I/O bisa 5–10x lebih lambat untuk operasi baca file besar seperti PCAP
- Memindahkan PCAP ke `~/` di dalam WSL secara dramatis mempercepat proses replay

**Argumen penting yang sudah divalidasi:**

```bash
sudo suricata \
  -r ~/nama-file.pcap \
  -l ~/suricata_output/hari/ \
  --runmode=single \
  -k none
```

- `--runmode=single` — memastikan pemrosesan sekuensial dan deterministik
- `-k none` — menonaktifkan validasi checksum; tanpa ini, banyak paket diabaikan pada PCAP hasil capture

**Hasil replay 5 hari (CIC-IDS2017):**

| Hari | File PCAP | Jumlah Alert |
|------|-----------|-------------|
| Monday | Monday-WorkingHours.pcap | 12.167 |
| Tuesday | Tuesday-WorkingHours_2.pcap | 5.951 |
| Wednesday | Wednesday-workingHours.pcap | 18.031 |
| Thursday | Thursday-WorkingHours.pcap | 29.594 |
| Friday | Friday-WorkingHours.pcap | 8.692 |
| **Total** | | **74.435** |

Penjelasan variasi jumlah alert per hari:
- Senin tinggi (12.167) padahal benign → semua ini adalah False Positive, justru merepresentasikan data FP yang baik
- Kamis tertinggi (29.594) → Web Attacks (SQL Injection, XSS, Brute Force) match ke banyak signature berbeda
- Jumat rendah (8.692) meski PCAP besar → DDoS dan Port Scan menghasilkan trafik volume besar tapi pola monoton

### 2.3 Setup Environment Python (Windows venv)

**Pembuatan dan aktivasi virtual environment:**

```bash
# Buat venv di root folder repo
python -m venv venv

# Aktivasi (Windows PowerShell)
venv\Scripts\activate
```

**Pustaka yang terpasang dan fungsinya:**

| Pustaka | Versi | Fungsi |
|---------|-------|--------|
| scikit-learn | 1.x | TF-IDF, Random Forest, Naive Bayes, Grid Search CV, metrik evaluasi |
| pandas | 2.x | Baca/manipulasi CSV dan JSON |
| numpy | 2.x | Komputasi numerik |
| joblib | 1.x | Serialisasi model (`model_rf.pkl`, `vectorizer.pkl`) |
| streamlit | 1.x | Dashboard antarmuka akhir |
| matplotlib | 3.x | Visualisasi grafik dan confusion matrix |
| seaborn | 0.x | Visualisasi distribusi kelas |
| jupyter / notebook | — | Lingkungan eksperimen interaktif |
| ipykernel | — | Registrasi kernel venv ke Jupyter |

**Simpan dan restore dependensi:**

```bash
# Simpan versi yang terinstall
pip freeze > requirements.txt

# Install ulang dari file (di mesin lain atau venv baru)
pip install -r requirements.txt
```

**Registrasi kernel venv ke Jupyter/VS Code:**

```bash
python -m ipykernel install --user --name=skripsi-venv --display-name "Python (skripsi)"
```

Setelah ini, di VS Code saat membuka file `.ipynb`, pilih kernel **"Python (skripsi)"** dari dropdown kanan atas.

### 2.4 Manajemen Repositori Git

**File `.gitignore` yang sudah dikonfigurasi:**

```gitignore
# Dataset besar — jangan di-push ke GitHub
data/raw/
data/eve_json/
data/ground_truth/
data/processed/

# Model binary
models/

# Python
__pycache__/
*.pyc
.env
venv/
*.egg-info/

# Jupyter checkpoints
.ipynb_checkpoints/

# System
.DS_Store
Thumbs.db
```

**Strategi transfer file antar mesin (laptop → desktop):**
- File PCAP asli tidak dipindah (tidak lagi dibutuhkan setelah replay selesai)
- Yang dipindah ke desktop: folder `eve_json/` (5 file `eve_*.json`) dan folder `ground_truth/TrafficLabelling/` (semua CSV)
- Transfer dilakukan via HDD eksternal atau USB flashdisk; path tujuan di Windows diakses melalui VS Code

### 2.5 Integrasi Jupyter & VS Code

**Path Python di Windows harus menggunakan raw string atau forward slash:**

```python
# Gunakan raw string r"..." atau forward slash — jangan backslash biasa
from pathlib import Path

GT_FOLDER = Path(r"D:\NGODING\SEMESTER7\Github\Skripsi-Alfarisy\data\ground_truth\TrafficLabelling")
# atau:
GT_FOLDER = Path("D:/NGODING/SEMESTER7/Github/Skripsi-Alfarisy/data/ground_truth/TrafficLabelling")
```

**Filtering alert dari eve.json di terminal WSL:**

```bash
# Hitung total alert per hari sekaligus
for day in monday tuesday wednesday thursday friday; do
  path=~/suricata_output/$day/eve.json
  if [ -f "$path" ]; then
    count=$(grep -c '"event_type":"alert"' "$path")
    echo "$day: $count alerts"
  else
    echo "$day: belum ada"
  fi
done

# Lihat struktur satu alert (pastikan field alert.signature ada)
grep '"event_type":"alert"' ~/suricata_output/friday/eve.json | head -1 | python3 -m json.tool
```

---

## 3. Struktur Direktori Proyek Saat Ini

Skripsi-Alfarisy/ ← root repositori GitHub
│
├── data/
│ ├── eve_json/ ← output Suricata per hari [tidak di-push ke GitHub]
│ │ ├── eve_monday.json
│ │ ├── eve_tuesday.json
│ │ ├── eve_wednesday.json
│ │ ├── eve_thursday.json
│ │ └── eve_friday.json
│ │
│ ├── ground_truth/ ← CSV CIC-IDS2017 [tidak di-push ke GitHub]
│ │ └── TrafficLabelling/
│ │ ├── Monday-WorkingHours.pcap_ISCX.csv
│ │ ├── Tuesday-WorkingHours.pcap_ISCX.csv
│ │ ├── Wednesday-workingHours.pcap_ISCX.csv
│ │ ├── Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv
│ │ ├── Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv
│ │ ├── Friday-WorkingHours-Morning.pcap_ISCX.csv
│ │ ├── Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv
│ │ └── Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv
│ │
│ ├── processed/ ← hasil pelabelan [tidak di-push]
│ │ └── dataset_alert_labeled.csv ← (akan dibuat di Tahap 3)
│ │
│ └── raw/ ← file PCAP asli [tidak di-push]
│ └── pcap/
│
├── models/ ← model terlatih [tidak di-push]
│ ├── vectorizer.pkl ← (akan dibuat di Tahap 5)
│ └── model_rf.pkl ← (akan dibuat di Tahap 5)
│
├── notebooks/ ← semua Jupyter Notebook eksperimen
│ ├── 01_labeling.ipynb ← IN PROGRESS (Tahap 1–3)
│ ├── 02_preprocessing_tfidf.ipynb ← (akan dibuat di Tahap 4)
│ ├── 03_training_evaluation.ipynb ← (akan dibuat di Tahap 5)
│ └── verifikasi_environment.ipynb ← selesai (verifikasi library)
│
├── src/ ← modul Python helper
│
├── app/
│ └── app.py ← Streamlit dashboard (akan dibuat di Tahap 6)
│
├── venv/ ← virtual environment [tidak di-push]
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt


---

## 4. Konfigurasi Teknis Penting & Best Practices

### Replay Suricata (WSL)

```bash
# Template replay untuk satu hari
mkdir -p ~/suricata_output/[hari]
sudo suricata \
  -r ~/[NamaFile]-WorkingHours.pcap \
  -l ~/suricata_output/[hari]/ \
  --runmode=single \
  -k none

# Verifikasi output
grep -c '"event_type":"alert"' ~/suricata_output/[hari]/eve.json
```

### Filtering & Inspeksi Alert (WSL)

```bash
# Lihat 1 alert lengkap untuk verifikasi struktur JSON
grep '"event_type":"alert"' ~/suricata_output/friday/eve.json \
  | head -1 | python3 -m json.tool

# Hitung alert dari semua hari sekaligus
for day in monday tuesday wednesday thursday friday; do
  path=~/suricata_output/$day/eve.json
  [ -f "$path" ] && echo "$day: $(grep -c '"event_type":"alert"' "$path") alerts"
done
```

### Path Python di Windows (VS Code)

```python
from pathlib import Path

# Selalu gunakan Path() dari pathlib — hindari string backslash hardcoded
BASE_DIR    = Path("D:/NGODING/SEMESTER7/Github/Skripsi-Alfarisy")
EVE_FOLDER  = BASE_DIR / "data" / "eve_json"
GT_FOLDER   = BASE_DIR / "data" / "ground_truth" / "TrafficLabelling"
PROC_FOLDER = BASE_DIR / "data" / "processed"
MODEL_DIR   = BASE_DIR / "models"
```

### Mapping CSV Ground Truth ke Hari

```python
DAY_CSV_MAP = {
    'monday':    ['Monday-WorkingHours.pcap_ISCX.csv'],
    'tuesday':   ['Tuesday-WorkingHours.pcap_ISCX.csv'],
    'wednesday': ['Wednesday-workingHours.pcap_ISCX.csv'],
    'thursday':  [
        'Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv',
        'Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv',
    ],
    'friday':    [
        'Friday-WorkingHours-Morning.pcap_ISCX.csv',
        'Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv',
        'Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv',
    ],
}
```

### Normalisasi Timezone (Kritis untuk Pelabelan)

Karakteristik timestamp CSV CIC-IDS2017 (sudah diverifikasi pada data):
- Format tanggal `dd/mm/yyyy` (contoh `4/7/2017` = 4 Juli) → wajib `dayfirst=True`
- Jam 12-jam **tanpa AM/PM**; jam 1–7 adalah siang/sore → tambah 12 jam
- Resolusi menit (kecuali Monday yang memakai detik) → batas akhir jendela +59 detik
- Baris tidak berurutan dan ada baris nyasar → jendela dipecah per segmen kontinu (jeda > 5 menit = segmen baru)
- Label Web Attack memakai karakter latin-1 `\x96` (en-dash) → dinormalisasi ke `-`
- Verifikasi: alert pertama Monday `18:56 +0700` = `08:56 ADT`, cocok dengan baris pertama CSV `08:55:58`

```python
# CIC-IDS2017 CSV diasumsikan ADT (America/Halifax = UTC-3)
# Eve.json dari WSL menggunakan +0700 (WIB)
# Solusi: normalisasi KEDUANYA ke UTC sebelum perbandingan

# Untuk timestamp dari CSV (naive datetime tanpa tz)
ts_utc = (
    pd.to_datetime(row['Timestamp'], format='mixed')
    .tz_localize('America/Halifax', ambiguous=True, nonexistent='shift_forward')
    .tz_convert('UTC')
)

# Untuk timestamp dari eve.json (sudah ada tz info)
ts_utc = pd.Timestamp(event['timestamp']).tz_convert('UTC')
```

### Registrasi Kernel Jupyter

```bash
# Jalankan sekali setelah venv aktif
python -m ipykernel install --user \
  --name=skripsi-venv \
  --display-name "Python (skripsi)"
```

### Serialisasi Model

```python
import joblib

# Simpan setelah training selesai
joblib.dump(vectorizer, MODEL_DIR / 'vectorizer.pkl')
joblib.dump(rf_model,   MODEL_DIR / 'model_rf.pkl')

# Load di Streamlit app saat startup
vectorizer = joblib.load('models/vectorizer.pkl')
rf_model   = joblib.load('models/model_rf.pkl')
```

---

## 5. Rencana Kerja Selanjutnya

### Tahap 1 — Ekstraksi dan Filtering Alert dari `eve.json`
**Status:** IN PROGRESS (Cell 1–3 di `01_labeling.ipynb` selesai)

- [ ] Baca semua 5 file `eve_*.json` baris demi baris
- [ ] Filter hanya baris dengan `event_type == "alert"`
- [ ] Ekstrak field: `timestamp`, `alert.signature`, `alert.category`, `alert.severity`, `src_ip`, `dest_ip`, `proto`
- [ ] Konversi timestamp ke UTC menggunakan `pd.Timestamp(...).tz_convert('UTC')`

### Tahap 2 — Pembacaan Ground Truth CSV
**Status:** Menunggu (CSV sudah ada, mapping sudah ditetapkan)

- [ ] Baca semua 8 file CSV dari folder `TrafficLabelling/`
- [ ] Strip whitespace dari nama kolom (CIC-IDS2017 punya spasi di nama kolom)
- [ ] Filter baris dengan `Label != 'BENIGN'` untuk mendapatkan periode serangan
- [ ] Normalisasi timestamp CSV dari ADT (America/Halifax) ke UTC
- [ ] Bangun tabel jendela waktu serangan: `{hari: [(start_utc, end_utc, attack_type), ...]}`

### Tahap 3 — Timestamp Matching dan Pelabelan Binary
**Status:** Menunggu (kode sudah disiapkan di Cell 6–9)

- [ ] Untuk setiap alert, cocokkan timestamp UTC-nya dengan jendela waktu serangan hari yang bersangkutan
- [ ] Senin → otomatis label `FP` (100% benign)
- [ ] Alert dalam jendela serangan → `TP`, di luar → `FP`
- [ ] Validasi sanity check: senin harus 100% FP, hari lain harus ada TP
- [ ] **Titik kritis:** jika total TP = 0, berarti ada masalah timezone — perlu debug dan penyesuaian
- [ ] Simpan ke `data/processed/dataset_alert_labeled.csv`
- [ ] Laporan distribusi label: total TP, total FP, rasio per hari

### Tahap 4 — Preprocessing Teks dan Ekstraksi Fitur TF-IDF
**Notebook:** `02_preprocessing_tfidf.ipynb` (akan dibuat)

- [ ] Baca `dataset_alert_labeled.csv`
- [ ] Praproses kolom `signature`: lowercase → hapus simbol non-alfanumerik → tokenisasi → hapus stopword (NLTK English + custom ET Open prefixes: "et", "possible", "detected", "attempt")
- [ ] Split data 80:20 menggunakan `train_test_split` dengan `stratify=y` dan `random_state` tetap
- [ ] Fit `TfidfVectorizer` pada data latih saja (parameter: `max_features=5000`, `ngram_range=(1,2)`, `min_df=2`, `sublinear_tf=True`)
- [ ] Transform data latih dan data uji menggunakan vectorizer yang sudah di-fit
- [ ] Simpan `vectorizer.pkl`

### Tahap 5 — Pemodelan dan Evaluasi
**Notebook:** `03_training_evaluation.ipynb` (akan dibuat)

- [ ] **Baseline RF:** latih `RandomForestClassifier` dengan parameter default, evaluasi pada test set
- [ ] **Baseline NB:** latih `MultinomialNB` (alpha=1.0), evaluasi pada test set yang sama
- [ ] **Grid Search CV** untuk RF (5-fold stratified, metric: weighted F1-Score):
  - `n_estimators`: [50, 100, 200]
  - `max_depth`: [None, 10, 20, 30]
  - `min_samples_split`: [2, 5, 10]
  - `min_samples_leaf`: [1, 2, 4]
- [ ] Evaluasi RF teroptimasi pada test set
- [ ] Laporkan metrik: Accuracy, Precision, Recall, F1-Score, FPR per kelas
- [ ] Visualisasi confusion matrix untuk RF dan NB
- [ ] Visualisasi feature importance top 20 token
- [ ] Hitung Alert Reduction Rate (ARR)
- [ ] Simpan `model_rf.pkl`

### Tahap 6 — Antarmuka Streamlit
**File:** `app/app.py` (akan dibuat)

- [ ] Load `vectorizer.pkl` dan `model_rf.pkl` saat startup
- [ ] Komponen upload file `eve.json` (Streamlit file uploader)
- [ ] Parse file yang diunggah, ekstrak alert, jalankan praproses + inferensi
- [ ] Tampilkan tabel hasil klasifikasi (kolom: timestamp, signature, category, label, confidence score)
- [ ] Tampilkan scorecard: total alert, jumlah TP, jumlah FP, ARR (%)
- [ ] Tampilkan grafik distribusi label (bar chart)
- [ ] Tampilkan grafik feature importance top 20 token (horizontal bar chart)
- [ ] Penanda warna: baris TP = merah, baris FP = abu-abu
- [ ] Error handling: berkas bukan JSON, berkas tanpa entri alert

---

## Catatan Teknis Tambahan

### Mengapa Streamlit (bukan Flask/Node.js full-stack)
- Abdul Aziz (skripsi lain yang dibimbing supervisor yang sama) menggunakan Streamlit
- Untuk menghindari kesamaan permukaan, arsitektur Streamlit tetap dipilih karena **pembeda utama** bukan pada stack UI melainkan pada domain metode (NLP pada teks alert vs. klasifikasi flow numerik)
- Pembeda yang sudah dikunci dalam skripsi: (1) input berupa teks alert Suricata bukan fitur flow numerik, (2) pipeline NLP/TF-IDF, (3) sistem terintegrasi end-to-end yang bisa dipakai nyata

### Batasan yang Sudah Ditetapkan (Sesuai BAB III)
- IDS: Suricata 7.0 dengan ruleset Emerging Threats Open
- Sumber data: CIC-IDS2017 PCAP diputar ulang melalui Suricata
- Fitur: hanya teks `alert.signature`, tidak mencakup payload atau fitur flow
- Algoritma produksi: Random Forest; Naive Bayes hanya untuk validasi baseline di notebook
- Pengujian: offline/historis, bukan trafik real-time
- Tidak mencakup deep learning atau integrasi SIEM pihak ketiga

### Referensi Utama yang Sudah Diverifikasi
| Penulis | Tahun | Judul (Ringkas) | Venue |
|---------|-------|-----------------|-------|
| Alahmadi et al. | 2022 | 99% False Positives: SOC Analysts' Perspectives | USENIX Security |
| Jalalvand et al. | 2025 | Alert Prioritisation in SOCs: Systematic Survey | ACM Computing Surveys |
| Khraisat et al. | 2019 | Survey of Intrusion Detection Systems | Cybersecurity (Springer) |
| Sharafaldin et al. | 2018 | Toward Generating a New IDS Dataset (CIC-IDS2017) | ICISSP |
| Turcotte et al. | 2025 | AACT: Automated Alert Classification (Sophos) | arXiv |
| Zhu | 2022 | Automated False Positive Filtering for esNetwork Alerts | arXiv |
| Aktar et al. | 2024 | Enhancing False Positive Detection in SIEM | IEEE ICCIT |
| Dwianti et al. | 2025 | TF-IDF + RF untuk Klasifikasi Phishing Email | ROUTERS Journal |
| Kolawole et al. | 2025 | Optimized XGBoost for FP Reduction (UNSW-NB15) | AJSE |
| Chavan & Alone | 2025 | Optimizing IDS with RF on CIC-IDS2017 | IJCA |
| Breiman | 2001 | Random Forests *(fondasional)* | Machine Learning |
| Salton & Buckley | 1988 | Term-weighting in Automatic Text Retrieval *(fondasional)* | IPM |
| McCallum & Nigam | 1998 | Event Models for Naive Bayes Text Classification *(fondasional)* | AAAI Workshop |