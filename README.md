# Skripsi — triase alert Suricata dengan teks dan konteks trafik

Arsitektur utama **Opsi 3**: snapshot alert → teks TF-IDF + 9 fitur numerik → Random Forest 100 pohon. Dataset: 68.221 alert resolved / 105 signature. TP/FP adalah proxy asosiasi flow CIC-IDS2017; UNRESOLVED tidak dipaksa menjadi FP. Evaluasi saat ini adalah pengembangan, belum evaluasi eksternal.

## Mulai belajar

Jalankan dengan kernel `venv` dari notebook pertama hingga keempat:

1. [Dataset dan labeling](notebooks/01_dataset_labeling.ipynb): audit replay dan pelabelan ulang dengan aturan v2.
2. [Preprocessing dan fitur](notebooks/02_preprocessing_features.ipynb): seleksi resolved, teks, rumus snapshot.
3. [Evaluasi Opsi 3](notebooks/03_evaluasi_opsi3.ipynb): fold koneksi tetap, lookup, TF-IDF/RF train-only.
4. [Model final untuk aplikasi](notebooks/04_model_final.ipynb): fit seluruh resolved dan save-load pipeline.

[Laporan restrukturisasi, daftar berkas, dan panduan lengkap](reports/restrukturisasi_opsi3.md).

## Menjalankan dari terminal root repositori

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
.\venv\Scripts\python.exe -X utf8 -m src.pipeline all
```

Tahap terpisah: ganti `all` dengan `dataset`, `preprocess`, `evaluate`, atau `train` secara berurutan. Notebook dan CLI menggunakan fungsi yang sama. Labeling membaca beberapa GB EVE/GT. Tidak perlu memuat PCAP pada langkah ini.

Sumber lokal yang dibutuhkan: `data/eve_json/eve_{monday,tuesday,wednesday,thursday,friday}.json`, delapan CSV di `data/ground_truth/TrafficLabelling/`, dan referensi data/fold yang dibekukan di `data/processed/eksperimen_trafik_v3/run_20261016_focus7/`. Referensi ini sengaja tidak dibuat ulang secara diam-diam bila hilang. Data dan model besar diabaikan Git; clone kode saja belum membawa data penelitian.

## Struktur

```text
src/                    modul utama; pipeline.py adalah CLI
src/experiments/        eksperimen historis dan benchmark
notebooks/01–04         alur utama Opsi 3
notebooks/experiments/  notebook pembanding terdahulu
notebooks/archive/      notebook alur lama, output historis dipertahankan
tests/                  seluruh unit tests
reports/                laporan hasil dan restrukturisasi
reports/archive/        panduan/audit historis
docs/                   konteks lama dan catatan migrasi
data/processed/opsi3/   dataset, fold, OOF, metrik alur utama
models/pipeline_rf_context.joblib
app/                    lokasi aplikasi; UI belum dikembangkan
```

## Memakai model tanpa training ulang

Jalankan dari root proyek agar package `src` tersedia:

```python
from src.inference import load_pipeline, predict_alerts
model = load_pipeline()
hasil = predict_alerts(model, daftar_event_alert_eve)
```

Model memuat penurunan fitur, TF-IDF, imputasi, dan RF; `predict_alerts` hanya membaca snapshot pada event alert. Di Streamlit, pemuatan dapat dibungkus `st.cache_resource`; jangan memanggil fungsi training dalam alur prediksi. Simpan package `src` dan versi dependensi bersama model. Hasil pengukuran waktu terdahulu ada di [laporan perbandingan](reports/laporan_perbandingan_lookup_rf.md), bukan jaminan waktu implementasi baru.
