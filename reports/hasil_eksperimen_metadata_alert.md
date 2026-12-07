> **Catatan perpindahan 19 Oktober 2026:** dokumen ini merekam tahap terdahulu. Arsitektur aktif dan lokasi baru dijelaskan pada README serta reports/restrukturisasi_opsi3.md. Nama/path lama di dalam isi merupakan jejak historis.

# Eksperimen fitur tambahan untuk triase alert

Tanggal: 12 Oktober 2026. Tujuan: bahan diskusi dengan pembimbing pada 13 Oktober 2026.

**Kesimpulan sementara: kelompok port membantu dibandingkan teks saja pada pembagian koneksi yang digunakan. Category + severity + proto tidak mengubah prediksi RF teks pada eksperimen ini. Namun, lookup konteks yang sederhana sudah mendekati hasil RF dengan metadata. Hasil ini belum membuktikan bahwa RF diperlukan atau bahwa alert boleh dibuang otomatis.**

## 1. Apa yang diuji?

Istilah yang tepat untuk signature, kategori, severity, protokol, dan port adalah **fitur masukan**. Parameter model, misalnya jumlah pohon Random Forest, tetap sama. Eksperimen ini menambah informasi yang tersedia kepada model, bukan melakukan tuning.

Lima konfigurasi RF ditetapkan sebelum skor dihitung:

| Nama di kode | Fitur |
|---|---|
| `rf_signature` | TF-IDF dari signature_clean |
| `rf_signature_meta` | TF-IDF + category + severity + proto |
| `rf_signature_port` | TF-IDF + proto + kelompok port sumber dan tujuan |
| `rf_signature_meta_port` | TF-IDF + category + severity + proto + kelompok kedua port |
| `rf_meta_port` | Category + severity + proto + kelompok kedua port, tanpa teks |

Tidak ada IP, hari/timestamp, flow ID, attack_type, match_quality, gt_refs, candidate_gt_labels, training_eligible, atau legacy_label sebagai fitur. Informasi identitas/koneksi hanya digunakan untuk pemisahan dan analisis. Semua metadata fitur berasal dari EVE saat alert dihasilkan, bukan statistik flow yang baru diketahui di masa depan.

**Mengapa memilih metadata tersebut?** Category/severity memberi konteks rule, protokol memberi konteks transport, sedangkan port memberi petunjuk jenis komunikasi atau layanan. Ini hipotesis yang diuji, bukan jaminan akan meningkatkan hasil.

Port diolah dengan aturan tetap, sebelum melihat skor:

- 0–1023: masing-masing nilai menjadi kategori sendiri, misalnya `port_80`.
- 1024–49151: satu kategori `port_1024_49151`.
- 49152–65535: satu kategori `port_49152_65535`.
- Kosong/invalid: kategori tersendiri; tidak ditemukan pada dataset aktual ini.

Pengelompokan ini membatasi penghafalan ribuan nomor port tinggi. Konsekuensinya, layanan seperti 8080 juga digabung. Port sumber dan tujuan tetap dibedakan menurut arah alert; kode tidak menganggap port yang lebih rendah selalu server. Port rendah pun masih dapat mencerminkan testbed CIC-IDS2017.

## 2. Data dan arti label

Sumber eksperimen: `data/processed/preprocessing_v2/dataset_alert_preprocessed_v2.csv`.

| Ukuran | Hasil |
|---|---:|
| Alert resolved yang dievaluasi | 69.056 |
| TP / positif | 35.100 |
| FP / negatif | 33.956 |
| Signature unik | 105 |
| Flow Suricata unik | 27.242 |
| Alert UNRESOLVED di korpus awal, tidak masuk model | 5.379 |
| Cakupan labeling dari 74.435 alert awal | 92,77% |

TP/FP mengikuti labeling v2: hubungan alert dengan kandidat flow serangan/BENIGN. **Ini belum merupakan keputusan independen bahwa makna keamanan rule tersebut benar/salah.** UNRESOLVED tetap belum disimpulkan; bukan otomatis FP. Eksperimen tidak mengubah label.

Semua metadata yang digunakan terisi. Category memiliki 13 nilai, severity 3, dan proto 2. Source port memiliki 11.134 nilai, destination port 11.598. Category dan severity masing-masing selalu tetap untuk signature yang sama. Protokol bervariasi pada hanya satu signature; source port bervariasi pada 71 signature dan destination port pada 43 signature. Jadi port berpotensi membedakan sebagian alert dengan teks sama.

## 3. Cara perbandingan dibuat adil

Keanggotaan lima fold dibaca dari hasil audit `data/processed/audit_evaluasi_v2_20261012/oof_predictions.csv`; tidak mencari seed/split baru. Audit tersebut memakai StratifiedGroupKFold, lima fold, shuffle=True, random_state=42, dengan grup **hari + tuple koneksi dua arah**.

- Flow Suricata, kelompok koneksi, dan referensi kandidat ground truth tidak menyeberangi train/test: overlap **nol pada seluruh 10 fold** dari dua skenario.
- Signature boleh muncul pada train dan test. Pertanyaannya adalah prediksi pada koneksi yang dipisahkan, dalam korpus yang sama; bukan generalisasi ke signature atau hari baru.
- TF-IDF dan OneHotEncoder di-fit pada train setiap fold. Test hanya ditransform. Kategori baru ditangani dengan `handle_unknown='ignore'`.
- Semua lookup dan fallback mayoritas dihitung dari label train saja. Jika seri, pilih TP.
- RF: 100 pohon, seed 42, criterion gini, max_features sqrt, max_depth None, min_samples_split 2, min_samples_leaf 1, bootstrap True, tanpa class_weight.
- TF-IDF sama dengan tahap lama: unigram, token_pattern eksplisit `(?u)\b\w+(?:[.-]\w+)*\b`, tanpa stopword/stemming; vocabulary dan IDF hanya dari train.
- Prediksi RF teks dan lookup signature berhasil direproduksi **identik pada setiap alert** dengan audit sebelumnya.
- Tidak ada tuning, pemilihan threshold, perubahan label, atau deployment.

Jumlah fitur tiap fold: teks 265–284, semua fitur 307–330, metadata tanpa teks 42–46. Karena `max_features='sqrt'`, penambahan dimensi juga mengubah jumlah kandidat fitur per node. Ini perbandingan representasi pada parameter tetap, bukan isolasi sempurna sebab perubahan skor.

Pembanding wajib: selalu FP, selalu TP, mayoritas train, lookup signature, dan **lookup konteks**. Lookup konteks menggunakan signature + proto + kelompok port sumber/tujuan; jika kombinasi belum ada, fallback ke lookup signature lalu mayoritas global train. Cakupan kombinasi konteks yang sudah dikenal pada test adalah 99,71–99,81% untuk skenario lengkap. Ini membantu menjelaskan mengapa lookup sederhana sangat kompetitif.

## 4. Hasil utama: seluruh alert resolved

Tabel berikut memakai **pooled out-of-fold**: setiap alert diprediksi saat menjadi test tepat sekali. Persentase dibulatkan dua desimal. FP/TP tersisih berarti simulasi prediksi FP; tidak ada alert nyata yang dihapus.

| Model | Balanced accuracy | Macro-F1 | Recall TP | FP tersisih dengan benar | TP ikut tersisih |
|---|---:|---:|---:|---:|---:|
| Lookup signature | 97,87% | 97,89% | 99,51% | 32.674 | 172 |
| Lookup konteks | 98,69% | 98,71% | 99,64% | 33.189 | 126 |
| RF teks | 97,87% | 97,89% | 99,49% | 32.680 | 178 |
| RF teks + category/severity/proto | 97,87% | 97,89% | 99,49% | 32.680 | 178 |
| RF teks + proto + port | 98,73% | 98,74% | 99,62% | 33.219 | 132 |
| RF teks + seluruh metadata | 98,72% | 98,74% | 99,62% | 33.216 | 132 |
| RF metadata tanpa teks | 90,40% | 90,41% | 91,31% | 30.390 | 3.050 |

Penafsiran utama:

1. **Port memberi tambahan informasi yang berguna pada eksperimen ini.** RF semua fitur dibanding RF teks memperbaiki balanced accuracy 0,85 poin persentase, menekan 536 FP tambahan, dan mengurangi TP tersisih sebanyak 46.
2. **Category/severity/proto tanpa port tidak mengubah satu pun prediksi RF teks**, baik pada skenario lengkap maupun tanpa signature dominan. Ini hasil pada korpus dan konfigurasi ini, bukan bukti bahwa fitur tersebut selalu tidak berguna.
3. Menghapus teks dari fitur memperburuk hasil. Metadata belum cukup menggantikan informasi signature.
4. RF dengan semua fitur versus lookup konteks hanya menekan **27 FP tambahan**, tetapi mengorbankan **6 TP tambahan**. Ini pertukaran yang perlu dinilai, bukan kemenangan mutlak RF. Selisih RF teks+port versus RF semua fitur juga hanya 3 FP, dengan TP tersisih sama; jangan menyatakan satu konfigurasi pasti unggul dari selisih kecil ini.

RF semua fitur menekan 97,82% dari negatif dan kehilangan 0,376% dari positif. FPR = 2,18%, yaitu bagian negatif yang masih diprediksi positif. Total alert tersisih 33.348/69.056 = 48,29% dari **subset resolved**, termasuk 132 positif. Bukan 48,29% dari seluruh korpus; UNRESOLVED tidak masuk denominator.

Baseline selalu FP memiliki balanced accuracy 50%, menekan semua 33.956 negatif tetapi juga kehilangan seluruh 35.100 positif. Selalu TP juga 50%, mempertahankan semua positif tanpa menekan negatif. Hasil lengkap seluruh baseline tersedia di notebook dan metrics.csv. Mayoritas train berganti antar-fold; karena bobot kelas antar-fold tidak sama, pooled balanced accuracy-nya 36,19%, walaupun balanced accuracy setiap fold 50%.

### Variasi fold dan pemeriksaan flow

| Model | Balanced accuracy, rata-rata ± SD | Macro-F1, rata-rata ± SD | Recall TP, rata-rata ± SD |
|---|---:|---:|---:|
| RF teks | 97,65 ± 0,57% | 97,44 ± 1,05% | 99,06 ± 0,86% |
| Lookup konteks | 98,54 ± 0,45% | 98,41 ± 0,76% | 99,34 ± 0,71% |
| RF teks + seluruh metadata | 98,56 ± 0,44% | 98,45 ± 0,74% | 99,30 ± 0,75% |

SD menggambarkan variasi lima fold, bukan interval kepercayaan atau uji signifikansi. Rata-rata fold berbeda dari pooled karena distribusi kelas/ukuran fold tidak sama. Alert dari flow dominan tidak dipotong untuk meratakan kelas.

Jika setiap flow mendapat bobot total satu, balanced accuracy RF teks = **96,16%**, RF semua fitur = **97,15%**, lookup konteks = **97,18%**. Manfaat tidak sepenuhnya hilang saat pengulangan alert dibatasi bobotnya, tetapi lookup konteks tetap kompetitif.

Dari 2.747 flow positif, seluruh alert positifnya tersisih pada 175 flow dengan RF teks, **129 flow dengan RF semua fitur (4,70%)**, dan 126 flow dengan lookup konteks. Recall tingkat alert yang tinggi tidak berarti seluruh flow serangan tetap terlihat.

## 5. Di mana perubahan terjadi?

Beberapa contoh pada skenario lengkap, memakai label operasional yang sama:

| Signature (awalan Suricata Stream disingkat) | Perubahan RF teks → semua fitur |
|---|---|
| Packet with invalid timestamp | Negatif tersisih 0 → 553 dari 726; seluruh 7.403 positif tetap dipertahankan |
| Packet with invalid ack | Negatif tersisih 0 → 68 dari 291; seluruh 1.838 positif tetap dipertahankan |
| Closewait fin out of window | Positif tersisih 31 → 19; negatif tersisih sedikit turun 6.353 → 6.333 |
| 3way handshake wrong seq wrong ack | Positif tersisih 141 → 107; negatif tersisih turun 756 → 649 |

Total ada 836 alert dengan perubahan prediksi dibanding RF teks: 663 negatif menjadi tersisih, 127 negatif menjadi dipertahankan, dan 46 positif kembali dipertahankan. Tidak ada positif tambahan yang hilang dibanding RF teks pada run lengkap ini. Pengurangan bersih negatif = 663 − 127 = 536. Semua tujuh signature campuran tersedia di `signature_comparison.csv` dan notebook.

Namun, agregat masih menyembunyikan kelemahan:

| Attack type dari label GT, hanya untuk analisis | Positif tersedia | TP tersisih RF teks | TP tersisih RF semua fitur |
|---|---:|---:|---:|
| Bot | 31 | 31 | 19 |
| DDoS | 808 | 23 | 21 |
| DoS Hulk | 9.795 | 118 | 86 |
| Heartbleed | 4 | 4 | 4 |
| PortScan | 4 | 2 | 2 |
| DoS GoldenEye | 717 | 0 | 0 |
| DoS Slowhttptest | 1 | 0 | 0 |
| Infiltration | 23.740 | 0 | 0 |

Jadi recall TP 99,62% tidak cukup untuk menyatakan triase aman: 19/31 positif Bot dan seluruh 4 positif Heartbleed tetap tersisih. Ini recall pada alert berlabel yang tersedia, **bukan recall deteksi seluruh serangan di PCAP**. Jenis serangan dengan sedikit/tanpa TP resolved belum dapat dinilai memadai.

## 6. Sensitivitas tanpa signature dominan

Sebanyak 23.727 alert `DOS prompt command Error not recognized` berasal dari dua flow. Eksperimen kedua menghapus **signature tersebut**, bukan seluruh kedua flow: beberapa alert lain dari flow itu tetap ada. Subsetnya 45.329 alert, terdiri dari 11.373 TP dan 33.956 FP. Pembagian subset memakai fold audit subset yang sudah ada; ini populasi berbeda, bukan perbandingan berpasangan dengan skenario lengkap.

| Model | Balanced accuracy pooled | Macro-F1 pooled | Recall TP | FP tersisih | TP tersisih |
|---|---:|---:|---:|---:|---:|
| RF teks | 97,35% | 95,87% | 98,45% | 32.680 | 176 |
| Lookup konteks | 98,28% | 97,42% | 98,79% | 33.200 | 138 |
| RF teks + seluruh metadata | 98,32% | 97,49% | 98,79% | 33.224 | 138 |

Manfaat terhadap RF teks masih terlihat: 544 FP tambahan ditekan dan 38 TP lebih sedikit tersisih. Rata-rata ± SD balanced accuracy RF semua fitur = 98,32 ± 0,23%; macro-F1 = 97,49 ± 0,58%; recall TP = 98,79 ± 0,32%. RF semua fitur terhadap lookup konteks hanya menekan 24 negatif tambahan, dengan kehilangan positif sama. Hasil ini memperkuat alasan membawa baseline lookup konteks ke diskusi.

## 7. Batasan yang harus dibawa ke pembimbing

1. **Label masih proxy berbasis flow.** Port ikut digunakan dalam pencocokan label v2. Memakai port saat prediksi tidak otomatis merupakan train/test leakage, karena nilainya tersedia dari alert, tetapi model bisa mempelajari pola dari proses pelabelan/testbed. Kenaikan skor tidak membuktikan makna keamanan rule telah diverifikasi.
2. **Asumsi waktu labeling masih berlaku.** Sebanyak 57.160/69.056 resolved (82,77%) bergantung pada interval toleransi, bukan inti waktu yang pasti. Eksperimen tidak memvalidasi ulang asumsi tersebut dengan paket.
3. **Dua replay Jumat belum diselesaikan.** Audit menemukan 857 pasangan metadata alert berulang; 835 pasangan FP resolved. Kelompok koneksi menahan pasangan resolved di fold yang sama, sehingga tidak menyeberangi train/test pada rancangan ini. Duplikasi tetap mempengaruhi bobot negatif. Tidak dideduplikasi atau diubah labelnya untuk memperbaiki skor.
4. **Generalisasi terbatas.** Flow terpisah tidak berarti hari, signature, host, keluarga serangan, dan testbed terpisah. Cakupan lookup konteks sangat tinggi. Hasil ini tidak membatalkan hasil lemah pada split signature lama dan tidak membuktikan keberhasilan pada signature baru.
5. **Eksploratif, tanpa tuning.** Semua kombinasi dilaporkan. Jika hasil ini dipakai memilih model/fitur untuk metode final, diperlukan evaluasi terpisah dari proses pemilihan tersebut. Tidak ada klaim signifikansi statistik.
6. **Ruang lingkup skripsi berubah bila diadopsi.** Metode akan menjadi teks + metadata alert, sehingga judul/batasan masalah/BAB III perlu disepakati pembimbing. Baseline lookup tetap wajib, sebab sebagian besar manfaat juga dicapai pendekatan sederhana.

Kebutuhan untuk memperkuat klaim akhir masih mengikuti audit: PCAP atau cuplikan paket yang sesuai, pemetaan asal dua replay Jumat dan log perintahnya, serta ruleset persis beserta SID/revision dan konfigurasi saat replay. Eksperimen fitur ini dapat dijalankan dengan berkas sekarang; data tambahan tersebut dibutuhkan untuk validasi keamanan/provenance, bukan agar kode RF berjalan.

## 8. Peta kode agar mudah dipelajari

| Bagian di `eksperimen_metadata_alert.py` | Peran dan alasan |
|---|---|
| FEATURE_SETS / BASELINES | Menyatakan seluruh kandidat sebelum evaluasi; mudah melihat apa yang dibandingkan |
| `port_groups` | Membuat kategori port dengan batas tetap; tidak belajar dari label |
| `prepare_features` | Memilih hanya kolom yang boleh menjadi masukan, sehingga hasil labeling tidak terselip |
| `make_encoder` | Menggabungkan TF-IDF teks dan one-hot metadata dengan ColumnTransformer |
| `context_lookup` | Baseline mayoritas konteks dari train; fallback signature lalu mayoritas train |
| `load_inputs` | Membaca CSV sebagai string agar ID besar tidak berubah; memeriksa ID unik, label, dan teks |
| `evaluate_scenario` | Menggunakan fold audit, memeriksa pemisahan, fit pada train, predict test, dan menghitung metrik |
| `compare_signatures` | Menunjukkan dampak pada setiap signature, terutama label campuran |
| `run_experiment` | Menjalankan dua skenario dan menyimpan hasil ke folder baru |

Script memakai ulang `src/tfidf.py` untuk lookup/token_pattern, `src/random_forest.py` untuk konfigurasi RF, dan `src/evaluasi_flow.py` untuk pemisahan/metrik. Ketiga berkas tersebut tidak diubah dalam eksperimen ini. TF-IDF di encoder memakai pengaturan yang sama dengan fungsi sebelumnya.

Notebook berisi delapan sel kode yang telah dijalankan. Mode bawaan membaca hasil run tersimpan, sehingga tidak melatih ulang saat dibuka. Untuk mengulang seluruh pelatihan, ubah `RUN_TRAINING=True` atau jalankan dari root repositori:

```powershell
.\venv\Scripts\python.exe -X utf8 .\eksperimen_metadata_alert.py
```

Setiap run membuat folder baru. Tidak menyimpan/mengganti model produksi. Lingkungan run: Python 3.14.3, pandas 3.0.6, scikit-learn 1.9.1.

## 9. Berkas, bukti hasil, dan verifikasi

Berkas baru di root repositori utama `D:\NGODING\SEMESTER7\Github\Skripsi-Alfarisy`:

- `eksperimen_metadata_alert.py`: implementasi dan perintah untuk mengulang eksperimen.
- `eksperimen_metadata_alert.ipynb`: penjelasan langkah dan hasil yang telah dijalankan.
- `hasil_eksperimen_metadata_alert.md`: laporan ini.
- `test_eksperimen_metadata_alert.py`: empat pengujian kecil untuk batas port, fitur yang diizinkan, encoder train-only, dan fallback lookup.

Bukti numerik ada di `data/processed/eksperimen_metadata_v2/run_20261012_211310_847986/`:

- `metrics.csv`: semua model, setiap fold, dan pooled OOF.
- `folds.csv`: ukuran fold, overlap, cakupan lookup, jumlah fitur, dan reproduksi baseline.
- `oof_predictions.csv`: prediksi per alert untuk penelusuran perubahan; tetap membawa alert_id/flow_group/label.
- `signature_comparison.csv`: perubahan keputusan RF teks versus seluruh metadata per signature.

Hasil verifikasi: empat pengujian lulus; 50 pelatihan RF selesai (5 kombinasi × 5 fold × 2 skenario); semua baseline teks cocok dengan audit lama; seluruh overlap flow/koneksi/GT nol; jumlah negatif/positif tersisih dicek ulang langsung dari prediksi tersimpan; delapan sel notebook dieksekusi tanpa error. Tidak ada label atau berkas penelitian lama ditimpa.

Referensi teknis: [ColumnTransformer](https://scikit-learn.org/stable/modules/generated/sklearn.compose.ColumnTransformer.html), [OneHotEncoder](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.OneHotEncoder.html), dan [pencegahan data leakage](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage). Dokumentasi tersebut mendasari penggabungan fitur dan aturan fit/transform, bukan bukti empiris kenaikan skor; angka pada laporan berasal dari eksperimen lokal ini.

## 10. Kalimat yang dapat digunakan saat bimbingan

> Saya menguji apakah metadata alert dapat membantu ketika teks signature yang sama muncul pada label berbeda. Pada lima fold yang memisahkan koneksi, penambahan kelompok port memperbaiki hasil dibanding teks saja; category dan severity belum memberi perbaikan tambahan yang jelas. Namun lookup konteks sederhana sudah hampir menyamai Random Forest, beberapa jenis serangan masih kehilangan banyak alert positif, dan label masih berupa asosiasi flow. Saya ingin mendiskusikan apakah penelitian tetap mengevaluasi batas pendekatan teks saja, atau secara eksplisit diperluas menjadi teks dan metadata dengan baseline kuat serta validasi label yang dilanjutkan.
