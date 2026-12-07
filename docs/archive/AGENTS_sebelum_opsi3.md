# Standar kode skripsi S1 Data Science / Machine Learning

Instruksi pengguna pada 9 Oktober 2026 berlaku untuk perubahan berikutnya di repositori ini.

- Prioritaskan kode yang bersih, terbaca, dan dapat dijelaskan mahasiswa S1 saat sidang.
- Gunakan Pandas dan Scikit-Learn secara idiomatik. Hindari lapisan fungsi defensif untuk operasi sederhana.
- Komentar dan penjelasan notebook memakai bahasa Indonesia, terutama alasan konseptual langkah penting.
- Jangan membuat pemeriksaan hash SHA-256/MD5 antarberkas, manifest, inventaris collision terpisah, atau round-trip CSV tanpa permintaan eksplisit pengguna.
- Simpan hanya dataset/model yang merupakan artefak penelitian; ringkasan sederhana ditampilkan langsung di notebook.
- Validasi praktis mencakup null, shape, ID unik, dan distribusi label. Pertahankan pemeriksaan domain yang mempengaruhi kebenaran labeling, seperti rentang waktu, tuple, durasi invalid, dan konflik kandidat.
- Jangan menampilkan konstanta status sebagai hasil pengujian. Normalisasi lowercase bukan kontribusi metodologis atau bukti kenaikan akurasi.
- Pertahankan notebook labeling v1 untuk pembanding. Jangan mengubah dataset sumber atau label saat preprocessing.
- TF-IDF memakai token_pattern eksplisit yang dijelaskan di panduan tahap 3. Vocabulary/IDF hanya dipelajari dari train; test hanya di-transform. Perubahan tokenizer harus dijelaskan dan tidak dipilih dari skor test.
- Split utama memakai kelompok signature_clean dengan GroupShuffleSplit, test_size=0.20 dan random_state=42; split acak berstrata hanya pembanding. Gunakan pembagian tersimpan saat pemodelan dilanjutkan, tanpa memilih seed berdasarkan skor test.
- Baseline lookup wajib menjadi pembanding model pada split yang sama. Tabel mayoritas signature dan fallback mayoritas global hanya berasal dari train; jika seri pilih TP.
- Bila tuning/CV nanti diminta, fit TF-IDF ulang pada setiap fold train melalui pipeline. Split signature tidak otomatis memisahkan flow/hari/keluarga serangan.
- Random Forest awal telah dilatih dengan 100 pohon, parameter awal standar, dan seed 42 pada kedua split tersimpan. Jangan menyesuaikan parameter berdasarkan hasil test.
- Laporkan recall TP dan jumlah aktual TP yang diprediksi FP bersama accuracy. Prediksi seluruh test menjadi FP bukan bukti model layak menekan alert, meskipun accuracy tinggi.
- Cakupan terbaru selesai sampai Random Forest awal dan perbandingan dengan lookup. Tuning/CV, threshold, kalibrasi, model lain, serta evaluasi manfaat triase menunggu permintaan pengguna. Jangan melanjutkannya otomatis.

## Arahan audit 12 Oktober 2026

- Pengguna memprioritaskan audit labeling dan rancangan evaluasi; tunda tuning, antarmuka, dan pemilihan dataset eksternal.
- Jangan menganggap TP/FP flow-association sebagai validasi keamanan rule. Pertahankan UNRESOLVED dan jejak sumber.
- Evaluasi baru memisahkan hari+tuple dua arah agar flow dan kandidat GT tidak melintasi fold. Signature boleh berulang; ini pertanyaan berbeda dari split signature lama.
- EVE Jumat memuat dua rangkaian replay dan 857 pasangan alert bermetadata sama. Jangan deduplikasi/relabel otomatis; verifikasi asal replay terlebih dahulu. Skor yang ada adalah hasil sementara.
- Artefak bukti audit diminta eksplisit pengguna; simpan bukti relevan dan laporan yang terbaca, tanpa hash/manifest berlebihan.
- Laporan terbaru: notebooks/laporan_audit_labeling_evaluasi_v2.md. Notebook baru: notebooks/05_audit_labeling_evaluasi_flow.ipynb. Pertahankan artefak lama.
