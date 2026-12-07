# Standar skripsi S1 dan arsitektur utama Opsi 3

Keputusan pengguna 19 Oktober 2026 menggantikan status eksperimen sementara sebelumnya. Pedoman lama tersimpan di docs/archive/AGENTS_sebelum_opsi3.md.

- Kode sederhana, modular sesuai tanggung jawab, memakai Pandas/sklearn idiomatik. Komentar konseptual dalam bahasa Indonesia; hindari lapisan enterprise.
- Tidak membuat hash kriptografi, manifest berlebihan, atau round-trip CSV. Periksa null, dimensi, jumlah unik, distribusi label, serta invariansi domain yang memengaruhi kebenaran.
- Alur utama: notebooks/01_dataset_labeling.ipynb → 02_preprocessing_features.ipynb → 03_evaluasi_opsi3.ipynb → 04_model_final.ipynb. CLI: python -m src.pipeline all.
- Sumber Jumat baku data/eve_json/eve_friday.json, harus satu replay; fallback nama fixed hanya bila nama baku tidak ada. Tolak replay ganda/duplikasi; jangan menghapus alert untuk mengejar jumlah.
- Dataset tetap 68.221 resolved / 105 signature: 35.100 TP dan 33.121 FP, dengan 5.351 UNRESOLVED di dataset lengkap. Referensi historis run_20261016_focus7 dipertahankan. Perubahan sumber/label wajib dijelaskan sebagai versi baru, tidak dipaksa sama lewat relabel.
- Label adalah proxy asosiasi flow, bukan kepastian kebenaran keamanan rule. Pertahankan UNRESOLVED dan jejak GT.
- src/features.py satu sumber rumus: signature_clean + sembilan angka snapshot. Tidak memakai IP, timestamp absolut, metadata target, atau statistik akhir flow sebagai fitur. IP/port/hari hanya untuk pencocokan label dan kelompok split. Jangan mengeklaim seluruh bias/leakage hilang hanya karena overlap nol.
- Evaluasi utama memakai StratifiedGroupKFold lima fold, seed 42, grup hari+tuple dua arah. Stratifikasi label × keanggotaan tujuh target mengikuti fold focus7. Reproduksi dan gunakan keanggotaan tersimpan; tidak mencari seed/split terbaik. Split signature lama hanya historis.
- TF-IDF token_pattern eksplisit mempertahankan penghubung internal CVE. TF-IDF, median/indikator missing, rentang lookup, label mayoritas dan fallback hanya belajar dari train per fold.
- Lookup signature dan lookup numerik rentang tetap pembanding. Seri memilih TP. Empat rentang tetap, tidak dituning dari test.
- RF 100 pohon, seed 42, parameter statistik standar tetap. Pipeline mencakup pembentukan fitur + ColumnTransformer + RF. Model seluruh resolved disimpan models/pipeline_rf_context.joblib; hasil full-fit bukan skor test.
- Laporkan balanced accuracy, macro-F1, recall TP, FPR, jumlah TP/flow positif tersisih, dan cakupan bersama accuracy. Evaluasi independen belum tersedia. Tuning dan antarmuka bukan bagian arsitektur yang diminta saat ini.
- Hasil sumber/data lama tidak ditimpa; notebook lama di notebooks/archive, eksperimen di src/experiments dan notebooks/experiments, laporan di reports. Perubahan struktur dicatat di reports/restrukturisasi_opsi3.md.
- Jalankan python -m unittest discover -s tests -v dan Run All empat notebook utama setelah perubahan yang memengaruhi pipeline. Test harus menguji perilaku, bukan konstanta status.
