> **Catatan perpindahan 19 Oktober 2026:** dokumen ini merekam tahap terdahulu. Arsitektur aktif dan lokasi baru dijelaskan pada README serta reports/restrukturisasi_opsi3.md. Nama/path lama di dalam isi merupakan jejak historis.

# Panduan labeling v2 setelah penyederhanaan

Revisi 9 Oktober 2026. Baca notebook `01_labeling_v2.ipynb` bersama `src/labeling.py`. Versi ini menyederhanakan implementasi dan penyimpanan, dengan mempertahankan aturan label v2. Notebook `01_labeling.ipynb` dan hasil waktu-saja tetap menjadi pembanding.

## 1. Tujuan dan batas makna label

Setiap alert dicocokkan dengan flow CIC-IDS2017 menggunakan pasangan IP, port, protokol, dan waktu. TP berarti alert berasosiasi dengan flow berlabel serangan; FP berarti berasosiasi dengan flow BENIGN. Ini merupakan definisi operasional penelitian, belum membuktikan kebenaran isi rule Suricata pada setiap paket.

Alert yang buktinya tidak cukup atau saling bertentangan mendapat `UNRESOLVED`. Alert tersebut tetap ada dalam dataset lengkap, tetapi tidak masuk kandidat dataset biner. Tidak menemukan pasangan **bukan** bukti BENIGN. Karena itu, Senin juga tidak dipaksa menjadi 100% FP.

## 2. Fungsi yang perlu dipahami

| Fungsi | Tugas dan alasan |
|---|---|
| `connection_key` | Membentuk identitas koneksi dua arah. Urutan endpoint boleh dibalik, tetapi port harus tetap bersama IP-nya. TCP dan UDP dibedakan. |
| `parse_cic_timestamp` | Membaca tanggal hari/bulan, memperbaiki jam 12 jam tanpa AM/PM pada CSV ini, lalu mengubah waktu Halifax menjadi UTC. Presisi menit/detik dicatat per baris. |
| `read_alerts` | Membaca EVE per baris agar file besar tidak dimuat seluruhnya. Mengambil event alert dan metadata yang dibutuhkan. |
| `read_ground_truth` | Membaca delapan kolom CSV secara bertahap dan menyimpan flow yang koneksinya muncul pada alert. BENIGN dan serangan sama-sama dipakai. |
| `classify_alert` | Mengumpulkan semua flow yang cocok dan menetapkan label dari kesepakatan kandidat. |
| `label_dataset` | Menjalankan proses untuk lima hari dan mengembalikan DataFrame. Penyimpanan CSV serta pembahasan hasil dilakukan di notebook. |

`defaultdict(list)` hanya memetakan satu koneksi ke daftar flow, seperti kamus dengan nilai berupa daftar. Pembacaan bertahap masih diperlukan karena ukuran input besar. Struktur ini bukan metode klasifikasi machine learning.

`dtype=str` saat membaca ground truth menjaga bentuk data sumber sebelum kolom waktu dan durasi dikonversi secara eksplisit. Nomor `csv_row` serta `gt_refs` menghubungkan hasil dengan baris asal. Informasi ini berada dalam dataset utama, tanpa membuat laporan audit terpisah.

## 3. Mengapa pencocokan waktu tidak bisa hanya satu timestamp?

Misalkan timestamp CSV adalah `t`, durasi flow adalah `d`, dan presisi timestamp adalah `q`. Untuk timestamp sampai menit, `q = 60 detik`; jika sampai detik, `q = 1 detik`. Durasi CSV dibaca dalam mikrodetik. Timestamp dianggap dipotong sesuai presisinya, sehingga waktu awal sebenarnya berada dalam `[t, t + q)`.

- Interval yang mungkin mencakup flow adalah `[t, t + q + d)`. Batas kanan tidak disertakan.
- Bagian inti konservatif adalah `[t + q, t + d]`. Jika durasi lebih pendek dari presisi timestamp, bagian ini kosong.
- `timestamp_tolerance` berarti pencocokan bergantung pada ketidakpastian presisi waktu.
- `interval_core` berarti setidaknya satu kandidat mencakup waktu alert pada bagian inti, dan kandidat yang cocok tidak berkonflik dalam target biner.

Contoh: timestamp 14:28 dengan durasi 120 detik memberikan interval mungkin 14:28 sampai sebelum 14:31. Bagian inti berada pada 14:29 sampai 14:30. Ini asumsi pencocokan yang harus ditulis dalam metodologi, bukan kepastian waktu pada tingkat paket.

Koreksi jam 1–7 menjadi 13–19 hanya berlaku untuk format CSV dataset ini; setelah koreksi, kode memeriksa tanggal dan jam kerja 08–18. Jangan menggunakan aturan itu sebagai parser waktu umum untuk dataset lain.

## 4. Keputusan label

| Bukti dari seluruh kandidat | Hasil |
|---|---|
| Hanya BENIGN | FP |
| Hanya label serangan | TP |
| Beberapa jenis serangan tanpa BENIGN | TP; jenis serangan `AMBIGUOUS_ATTACK_TYPE` |
| BENIGN dan serangan bersamaan | UNRESOLVED |
| Tuple hilang/tidak didukung, waktu tidak valid, atau tidak ada interval cocok | UNRESOLVED |
| Ada ground truth invalid pada tuple terkait | UNRESOLVED untuk tuple itu pada hari tersebut |

Durasi negatif, kosong, pecahan mikrodetik, atau lebih dari satu hari dianggap invalid; begitu juga waktu dan label ground truth yang tidak valid. Batas satu hari adalah pemeriksaan kewajaran untuk rekaman per hari. Mengabaikan kandidat rusak dapat membuat kandidat yang tersisa tampak benar secara keliru. Oleh karena itu, penanganannya konservatif. Keterbatasannya: alert yang sebenarnya dapat diberi label mungkin ikut menjadi UNRESOLVED.

`training_eligible` memilih alert TP/FP yang memiliki teks. `strict_eligible` menambahkan syarat interval inti. `flow_group` menyimpan hari dan ID flow Suricata untuk membantu pembahasan pembagian data nanti; kolom ini belum dipakai membuat split.

## 5. Urutan belajar notebook

1. **Persiapan:** impor modul dan tentukan direktori proyek secara relatif terhadap lokasi notebook.
2. **Input:** periksa keberadaan lima EVE JSON dan delapan CSV.
3. **Labeling dan penyimpanan:** jalankan `label_dataset`, lalu simpan tiga dataset penelitian. `RUN_LABELING=True` membaca ulang input. Ubah menjadi `False` hanya jika ingin membaca hasil yang sudah tersimpan; itu tidak menjalankan labeling ulang.
4. **Pemeriksaan dasar:** lihat shape, ID unik, nilai null, dan distribusi TP/FP/UNRESOLVED per hari.
5. **Perbandingan v1:** tampilkan perpindahan label dari hasil waktu-saja. Identitas dan urutan alert harus cocok sebelum label lama disandingkan.
6. **Pembahasan:** lihat alasan label, kualitas pencocokan, dan jenis serangan.
7. **Contoh:** periksa referensi baris ground truth dan contoh alert yang berubah label.
8. **Kandidat eksperimen:** bandingkan ukuran dataset lengkap, resolved, dan strict.

## 6. Artefak penelitian dan hasil

Hanya tiga file berikut ditulis ulang dalam `data/processed/labeling_v2/`:

| File | Tujuan | Baris |
|---|---|---:|
| `dataset_alert_labeled_v2.csv` | Seluruh alert, termasuk UNRESOLVED | 74.435 |
| `dataset_alert_training_v2.csv` | Kandidat utama resolved TP/FP yang dipilih pengguna | 69.056 |
| `dataset_alert_training_strict_v2.csv` | Kandidat pembanding dengan syarat interval inti | 11.896 |

Dataset lengkap berisi 35.100 TP, 33.956 FP, dan 5.379 UNRESOLVED. Kandidat utama memiliki 105 signature unik. Angka ini diperiksa kembali saat menjalankan notebook revisi; penyederhanaan kode tidak dimaksudkan untuk mengubah label.

Kandidat utama masih didominasi signature `ET MALWARE ... DOS prompt command Error not recognized` sebanyak 23.727 alert, sekitar 67,60% TP. Kandidat strict bahkan memiliki 10.228 alert signature tersebut dari 10.282 TP. Label lebih ketat tidak otomatis menghasilkan dataset eksperimen yang lebih representatif. Teks identik juga masih dapat memiliki dua label karena konteks koneksinya berbeda.

## 7. Apa yang disederhanakan dan bagaimana menjelaskannya?

Hash kriptografi, manifest, ekspor laporan audit/collision, dan pemeriksaan round-trip CSV tidak lagi dijalankan. Pembacaan, penetapan label, dan penyimpanan sekarang memiliki tempat yang jelas. Ringkasan dibaca langsung melalui tabel Pandas di notebook.

Pemeriksaan tuple, waktu, dan konflik tetap diperlukan karena mempengaruhi kebenaran label. Pemeriksaan shape, null, dan ID unik membantu menemukan input yang tidak sesuai. Keduanya harus dibedakan dari metode model TF-IDF/Random Forest yang belum dikerjakan.

Kode dan laporan lama disimpan di `data/processed/arsip_sebelum_penyederhanaan_20261009/` sebagai riwayat satu kali, bukan keluaran rutin. Notebook revisi tidak membaca arsip tersebut. Uji perilaku pada `tests/test_labeling.py` memeriksa pembalikan endpoint, waktu, batas interval, konflik, dan input tidak valid.

## 8. Konteks untuk AI berikutnya

Ikuti `AGENTS.md`. Pertahankan notebook v1. Fitur model yang direncanakan tetap teks signature; metadata koneksi berperan dalam labeling, bukan otomatis menjadi fitur model. Jangan mengubah UNRESOLVED menjadi FP untuk menambah jumlah data. Revisi ini hanya menyederhanakan labeling dan preprocessing. Belum ada pembagian train-test, fit TF-IDF, atau pelatihan Random Forest.
