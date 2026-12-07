> **Catatan perpindahan 19 Oktober 2026:** dokumen ini merekam tahap terdahulu. Arsitektur aktif dan lokasi baru dijelaskan pada README serta reports/restrukturisasi_opsi3.md. Nama/path lama di dalam isi merupakan jejak historis.

# Perbandingan lookup dan RF: manfaat konteks, waktu, dan rancangan evaluasi akhir

Tanggal: 16 Oktober 2026. Status: **eksperimen pengembangan, bukan keputusan model final**.

## 1. Jawaban utama dan ruang lingkup sementara

Rancangan yang Anda ajukan tepat. Ruang lingkup sementara adalah klasifikasi alert memakai teks signature dan konteks trafik yang tersedia saat alert. RF teks + sembilan fitur numerik dipertahankan sebagai kandidat utama, bukan otomatis pemenang final. Eksperimen ini melengkapi pembanding dengan informasi numerik yang sama dan mengukur waktu kode yang dijalankan di komputer Anda.

Pada 19.562 alert dari tujuh signature berlabel campuran, lookup berbasis rentang numerik mencapai **97,05%**, lebih tinggi daripada lookup signature **92,62%**. RF mencapai **99,86%**, sehingga keuntungan atas pembanding numerik yang lebih kuat adalah **2,81 poin persentase**. Namun RF lebih lambat. Kelayakan triase harus mempertimbangkan kesalahan positif yang tersisih, biaya waktu, dan kebutuhan penggunaan, bukan accuracy saja.

Belum ada tuning, pemilihan dataset eksternal, perubahan label, atau pipeline final yang disimpan. Semua berkas baru terpisah; hasil sebelumnya dipertahankan.

## 2. Data, label, dan fold yang digunakan

- Dataset sumber tetap `data/processed/eksperimen_trafik_v3/run_20261016_focus7/dataset_snapshot_labeled.csv`.
- Total 73.572 alert: 35.100 TP, 33.121 FP, dan 5.351 UNRESOLVED. Sebanyak 68.221 alert memenuhi kriteria training (cakupan **92,73%**), dengan 105 signature unik.
- TP berarti alert berasosiasi dengan kandidat flow GT serangan; FP berarti kandidat yang cocok berlabel BENIGN. Ini **label asosiasi flow**, belum validasi bahwa rule benar/salah secara semantik keamanan. UNRESOLVED dipertahankan dan tidak dipaksa menjadi FP.
- Fokus tujuh signature terdiri dari 11.280 TP dan 8.282 FP. Model dilatih memakai seluruh resolved dalam train; fokus target hanya diterapkan ketika mengukur hasil.
- Jumat menggunakan sumber `eve_friday_fixed.json` yang telah diperiksa pada eksperimen sebelumnya. Kesamaan PCAP, versi Suricata, ruleset, dan konfigurasi berasal dari konfirmasi pengguna, bukan pemeriksaan berkas konfigurasi yang belum tersedia.
- Kelima fold **dibaca dari `oof_predictions.csv` versi focus7**, tidak dibentuk ulang. Setiap alert menjadi test tepat sekali. Kelompok adalah hari + tuple koneksi dua arah; tidak ada overlap flow, koneksi, maupun referensi kandidat GT antara train dan test.
- TF-IDF, median imputasi, batas rentang, tabel lookup, dan fallback hanya dipelajari dari train fold masing-masing. Tidak ada pencarian parameter menggunakan test.

Fold sebelumnya dibuat dengan stratifikasi label × keanggotaan tujuh target. Pilot yang hanya memakai label pernah menghasilkan target tanpa TP di sebagian fold; perubahan rancangan itu sudah dicatat dan pilot dipertahankan. Eksperimen sekarang **tidak** melakukan perubahan fold lagi. Riwayat eksplorasi tersebut ikut menjadi alasan hasil ini disebut pengembangan.

Signature, hari, dan testbed masih dapat berulang antarfold. Pemisahan koneksi menguji transfer ke koneksi lain dalam dataset ini, bukan generalisasi ke signature/domain yang sama sekali baru.

## 3. Pembanding dengan informasi masukan yang sama

Sembilan angka adalah jumlah paket dan byte ke server/client (4), umur flow ketika alert (1), proporsi paket/byte menuju client (2), dan byte per paket masing-masing arah (2). Semua berasal dari snapshot `flow` dalam event alert; tidak ada penggabungan statistik akhir flow. Umur dihitung dari waktu alert dikurangi `flow.start`, bukan memakai waktu absolut sebagai fitur.

IP, flow ID, label, jenis serangan, referensi ground truth, dan kualitas pencocokan bukan fitur. Category, severity, protocol aplikasi, dan kelompok port juga tidak menjadi fitur keempat kandidat di perbandingan ini. Pilihan ini mengikuti kandidat RF numerik sebelumnya, bukan mencari kombinasi baru dari hasil sekarang.

| Metode | Mekanisme |
| --- | --- |
| Lookup signature | Mayoritas label untuk teks utuh pada train. Signature baru memakai mayoritas global train. |
| Lookup numerik persis | Kunci adalah teks utuh + sembilan angka setelah imputasi + indikator missing. Nilai angka harus identik. |
| Lookup numerik rentang | Informasi masukan sama, tetapi masing-masing angka dibagi menjadi paling banyak empat rentang kuantil berdasarkan train. Kunci memakai nomor rentang dan indikator missing. |
| RF teks + numerik | Teks menjadi TF-IDF, sembilan angka diimputasi median dengan indikator missing, lalu dipelajari RF 100 pohon. |

Lookup numerik yang tidak menemukan kunci menggunakan fallback lookup signature, lalu mayoritas global train. Seri label memilih TP, sesuai baseline sebelumnya. Jadi cakupan kunci langsung rendah tidak berarti semua prediksi hilang; artinya lebih banyak keputusan kembali ke baseline teks.

| Lookup | Kunci langsung ditemukan pada target |
| --- | --- |
| Lookup signature | 100.00% |
| Lookup numerik persis | 0.34% |
| Lookup numerik rentang | 96.68% |

Nilai numerik kontinu jarang sama persis. Lookup persis hanya mencakup **0,34%** alert target, sehingga hampir seluruh manfaat konteksnya hilang. Lookup rentang mencakup **96,68%** dan merupakan pembanding numerik yang lebih berguna.

Empat rentang diputuskan sebelum eksperimen ini dijalankan, tanpa grid search atau pemilihan berdasarkan skor. Batasnya dipelajari dengan `KBinsDiscretizer(n_bins=4, strategy="quantile", encode="ordinal", quantile_method="linear", subsample=None)`. Nilai yang berulang dapat menyusutkan jumlah rentang; fold 1 memiliki tiga rentang untuk `client_packet_share`, fitur lainnya empat. Peringatan dan jumlah aktual tercatat di `fit_times.csv`. Mekanismenya mengikuti [dokumentasi KBinsDiscretizer](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.KBinsDiscretizer.html).

Informasi sumber setara antara dua lookup numerik dan RF; representasinya berbeda sesuai cara kerja metode. Ini tidak membuktikan RF mengalahkan setiap rancangan lookup yang mungkin dibuat. Lookup rentang lain masih mungkin berbeda hasilnya, tetapi tidak dicari pada eksperimen ini.

RF memakai `n_estimators=100`, `criterion="gini"`, `max_depth=None`, `min_samples_split=2`, `min_samples_leaf=1`, `max_features="sqrt"`, `bootstrap=True`, `class_weight=None`, dan `random_state=42`. Untuk pengukuran waktu digunakan `n_jobs=1` serta satu thread pustaka numerik. **Seluruh prediksi RF sama persis dengan eksperimen v3 sebelumnya** yang memakai paralelisasi; parameter statistik tidak diubah.

TF-IDF tetap memakai `lowercase=False` sesudah normalisasi dan `token_pattern=r"(?u)\b\w+(?:[.-]\w+)*\b"`, agar rangkaian seperti CVE dengan tanda hubung tidak dipecah sembarangan. Vocabulary dan IDF dipelajari dari train saja.

## 4. Hasil klasifikasi dan konsekuensi triase

Tabel berikut berasal dari prediksi out-of-fold (OOF): setiap baris diprediksi model yang tidak dilatih dengan koneksi baris tersebut.

| Metode | Accuracy | Balanced accuracy | Macro-F1 | Recall TP | FP tersisih | TP ikut tersisih | FP tetap lolos |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Lookup signature | 92.62% | 91.56% | 92.28% | 98.48% | 7010 | 172 | 1272 |
| Lookup numerik persis | 92.69% | 91.62% | 92.35% | 98.58% | 7012 | 160 | 1270 |
| Lookup numerik rentang | 97.05% | 96.58% | 96.95% | 99.61% | 7748 | 44 | 534 |
| RF teks + numerik | 99.86% | 99.85% | 99.85% | 99.92% | 8263 | 9 | 19 |

"FP tersisih" berarti label sumber FP diprediksi FP. "TP ikut tersisih" berarti label sumber TP salah diprediksi FP. Istilah tersisih menggambarkan **simulasi** apabila keluaran FP digunakan untuk menekan alert; belum ada alert operasional yang dihapus. FPR klasifikasi dapat dihitung sebagai `negative_retained / n_FP`, berbeda dari nama kelas sumber FP.

Dibanding lookup rentang, RF mengurangi kesalahan dari **578 menjadi 28 alert**: 550 kesalahan lebih sedikit (95,16% pengurangan jumlah kesalahan). RF menahan 35 TP yang sebelumnya ikut tersisih (44 menjadi 9), dan menyingkirkan 515 FP tambahan (7.748 menjadi 8.263). Secara berpasangan, ada 558 baris yang RF perbaiki, tetapi **8 baris yang lookup rentang benar justru RF salah**. RF tidak mendominasi setiap kasus individual.

Pengurangan FP adalah **93,55%** untuk lookup rentang dan **99,77%** untuk RF. TP yang tersisih adalah **0,390%** versus **0,080%** dari 11.280 TP target. Pada 2.737 flow yang mempunyai TP target, seluruh TP target dalam 9 flow tersisih oleh lookup rentang, dibanding 3 flow oleh RF. Hitungan tersebut terbatas pada subset target, bukan bukti bahwa seluruh aktivitas serangan dalam flow tidak terdeteksi sensor lain.

| Metode | Rata-rata accuracy ± SD antarfold |
| --- | --- |
| Lookup signature | 92.618% ± 0.798 poin persentase |
| Lookup numerik persis | 92.690% ± 0.775 poin persentase |
| Lookup numerik rentang | 97.045% ± 0.507 poin persentase |
| RF teks + numerik | 99.857% ± 0.043 poin persentase |

SD di atas adalah variasi antarfold; bukan interval kepercayaan dan bukan ukuran ketidakpastian domain baru. Accuracy berbobot sama per flow target mencapai 97,59% untuk lookup rentang dan 99,87% untuk RF; ini membantu agar flow dengan banyak alert tidak menjadi satu-satunya penentu kesimpulan.

| Signature (awalan suricata stream disingkat) | Lookup teks | Lookup rentang | RF numerik |
| --- | --- | --- | --- |
| 3way handshake synack with wrong ack | 87.88% | 87.88% | 87.88% |
| 3way handshake wrong seq wrong ack | 84.28% | 99.89% | 99.89% |
| closewait fin out of window | 99.51% | 99.87% | 99.97% |
| fin2 fin with wrong seq | 98.63% | 98.63% | 98.63% |
| packet with invalid ack | 86.41% | 90.08% | 99.76% |
| packet with invalid timestamp | 91.07% | 98.08% | 99.90% |
| shutdown rst invalid ack | 87.51% | 90.24% | 99.65% |

Terhadap lookup rentang, accuracy RF lebih tinggi pada **tiga** signature dan sama pada **empat** signature. Pada `synack with wrong ack`, accuracy sama tidak berarti kesalahannya sama: lookup kehilangan 0 TP dan meloloskan 4 FP; RF kehilangan 2 TP dan meloloskan 2 FP. Pada `fin2`, keduanya belum berhasil mengenali satu-satunya FP. Sampel kelas minoritas ini terlalu sedikit untuk kesimpulan kuat.

Hasil seluruh 68.221 resolved sebagai konteks tambahan:

| Metode | Accuracy seluruh resolved | FP tersisih | TP ikut tersisih | FP tetap lolos |
| --- | --- | --- | --- | --- |
| Lookup signature | 97.86% | 31835 | 172 | 1286 |
| Lookup numerik persis | 97.88% | 31837 | 160 | 1284 |
| Lookup numerik rentang | 99.13% | 32573 | 44 | 548 |
| RF teks + numerik | 99.95% | 33102 | 15 | 19 |

Walaupun accuracy seluruh resolved RF sangat tinggi, 15 TP tetap tersisih, termasuk seluruh 4 alert TP Heartbleed pada versi data ini. Maka hasil target tidak cukup untuk menyatakan aman menekan semua kategori alert. Kinerja utama dilaporkan bersama kehilangan TP, bukan accuracy tunggal.

## 5. Apakah dampaknya signifikan?

Secara praktis pada data pengembangan ini, tambahan 2,81 poin persentase dan 550 kesalahan lebih sedikit merupakan manfaat terukur. Saya juga menghitung ketidakpastian deskriptif dengan bootstrap berpasangan terhadap **8.693 kelompok koneksi** target, sebanyak 2.000 pengulangan (seed 42). Satu koneksi diambil beserta seluruh alertnya, sehingga alert dalam koneksi tidak diperlakukan sebagai sampel independen.

| Pembanding | Selisih accuracy RF (pp) | Interval eksploratif 95% (pp) | RF benar, lookup salah | RF salah, lookup benar |
| --- | --- | --- | --- | --- |
| Lookup signature | 7.239 | 6.323–8.223 | 1424 | 8 |
| Lookup numerik persis | 7.167 | 6.269–8.148 | 1410 | 8 |
| Lookup numerik rentang | 2.812 | 2.417–3.204 | 558 | 8 |

`pp` berarti poin persentase, bukan persen relatif. Interval RF versus lookup rentang **+2,42 hingga +3,20 pp** tetap positif dalam resampling ini. Ini mendukung adanya keuntungan pada kumpulan prediksi OOF sekarang.

**Jangan menyebutnya bukti signifikansi konfirmatori atau hasil final.** Bootstrap ini bersyarat pada model dan prediksi OOF yang sudah terbentuk; model tidak dilatih ulang pada setiap bootstrap. Ia tidak menangkap semua ketergantungan akibat train fold yang saling tumpang tindih, proses pemilihan fitur, eksplorasi sebelumnya, atau pergeseran lingkungan. Tidak dihitung p-value naif dengan menganggap ribuan alert independen. Keputusan metode tetap memerlukan batas manfaat praktis, risiko kehilangan TP, dan evaluasi terpisah yang disepakati terlebih dahulu.

## 6. Waktu pelatihan dan prediksi aktual

Lingkungan: Windows, Intel Core i5-13400F generasi 13; Python 3.14.3, pandas 3.0.6, scikit-learn 1.9.1. Pengukuran metode dilakukan berurutan dengan satu thread komputasi. Ini satu sesi pada komputer pengguna, sehingga aktivitas latar belakang, cache, dan kondisi perangkat dapat memengaruhi waktu; tidak dimaksudkan sebagai benchmark hardware universal.

Prosedur prediksi: tiga warm-up per kombinasi di tiap fold (tidak dihitung); 50 pengulangan satu alert dan 20 pengulangan batch 256 alert per fold. Semua metode menerima baris target yang sama pada setiap pengulangan, dengan urutan metode diacak. Total 2.800 pengukuran: setiap sel hasil satu alert mencakup 250 sampel dan batch 100 sampel. P50 adalah median; p95 adalah waktu yang tidak dilampaui oleh sekitar 95% pengukuran dalam sesi ini. Pengukuran wall-clock menggunakan [perf_counter_ns](https://docs.python.org/3/library/time.html#time.perf_counter_ns).

**Dari snapshot di memori sampai label**: pembersihan signature, pembentukan umur/rasio, transformasi TF-IDF atau lookup, lalu prediksi ikut dihitung.

| Metode | 1 alert p50 / p95 (ms) | 256 alert p50 / p95 (ms) | Biaya rata-rata per alert dalam batch (ms) |
| --- | --- | --- | --- |
| Lookup signature | 0.651 / 0.869 | 1.098 / 1.296 | 0.0043 |
| Lookup numerik persis | 11.669 / 12.873 | 14.700 / 15.693 | 0.0574 |
| Lookup numerik rentang | 11.797 / 13.076 | 14.989 / 16.383 | 0.0585 |
| RF teks + numerik | 16.941 / 18.785 | 22.828 / 24.534 | 0.0892 |

RF lebih lambat: satu alert sekitar **1,44×** waktu lookup rentang dan **26,02×** lookup signature. Dalam batch 256, sekitar **1,52×** lookup rentang. Penggunaan batch mengurangi biaya rata-rata per alert, tetapi **0,0892 ms/alert dalam batch bukan latensi satu alert**: 256 alert tersebut diproses sekitar 22,83 ms, belum termasuk menunggu batch terkumpul. Perbedaan batch dan prediksi satu per satu dijelaskan dalam [panduan performa scikit-learn](https://scikit-learn.org/stable/computing/computational_performance.html).

**Dari fitur yang sudah dihitung sampai label**: biaya ekstraksi snapshot tidak dihitung, tetapi transformasi encoder/imputer/binning serta prediksi tetap dihitung.

| Metode | 1 alert p50 / p95 (ms) | 256 alert p50 / p95 (ms) |
| --- | --- | --- |
| Lookup signature | 0.638 / 0.767 | 0.866 / 1.137 |
| Lookup numerik persis | 1.102 / 1.409 | 1.708 / 2.048 |
| Lookup numerik rentang | 1.209 / 1.491 | 1.863 / 2.247 |
| RF teks + numerik | 6.187 / 6.899 | 9.662 / 10.972 |

Pada tahap ini median RF sekitar 6,19 ms per panggilan satu alert, sedangkan lookup rentang 1,21 ms. Jangan menyebut angka ini sebagai waktu sistem lengkap. Lookup signature pada implementasi Pandas memiliki overhead berbeda dari satu operasi dictionary Python; hasil ini bukan batas kecepatan teoritis lookup.

Batas pengukuran: data sudah berbentuk DataFrame di RAM. Pembacaan/parse EVE, replay Suricata, jaringan, startup/loading model, antrean, penulisan hasil, dan antarmuka tidak dihitung. Helper `build_features` yang dipakai bersama masih menyiapkan beberapa metadata lama sebelum kolom akhir diseleksi; biaya tersebut ikut dalam jalur snapshot lookup numerik dan RF, walaupun metadata itu tidak masuk model. Belum dilakukan optimasi kode. Jika helper nanti disederhanakan, benchmark harus diulang untuk implementasi baru dan hasil lama tetap dipertahankan.

Waktu fit mencakup pembelajaran preprocessing dan metode, dari fitur deterministik yang sudah dihitung:

| Metode | Median fit (detik) | Rentang fit 5 fold (detik) |
| --- | --- | --- |
| Lookup signature | 0.0151 | 0.0141–0.0156 |
| Lookup numerik persis | 0.2740 | 0.2250–0.2767 |
| Lookup numerik rentang | 0.1757 | 0.1483–0.1828 |
| RF teks + numerik | 4.0669 | 3.3009–4.2018 |

Masing-masing angka fit berasal dari lima training fold dengan jumlah baris berbeda (43.969–59.321). Ini ringkasan biaya pengembangan, bukan lima pengulangan training pada data identik. Apakah prediksi sekitar 17 ms cukup cepat harus ditentukan dari kebutuhan laju alert dan batas latensi yang disepakati, bukan diputuskan hanya karena angkanya terlihat kecil. Belum ada target operasional yang ditetapkan.

## 7. Rancangan evaluasi akhir yang dipisahkan dari pemilihan metode

1. **Bekukan data saat ini sebagai data pengembangan.** Seluruh hasil dari `run_20261016_focus7` dan perbandingan ini telah digunakan untuk memahami/menyeleksi metode. Membuat holdout baru dari baris yang sudah dianalisis tidak menjadikannya test final yang belum pernah dilihat. Pertahankan fold sekarang untuk perbandingan pengembangan berikutnya.
2. **Sepakati pertanyaan penelitian dan batas keberhasilan dengan pembimbing.** Misalnya kemampuan memisahkan TP/FP pada signature campuran menggunakan konteks saat alert. Tetapkan balanced accuracy, macro-F1, recall TP, FPR, jumlah TP/flow positif tersisih, cakupan label, dan p95 waktu prediksi. Batas kehilangan TP dan latensi harus berasal dari kebutuhan, bukan dipilih setelah melihat skor akhir.
3. **Siapkan sumber final yang benar-benar belum dipakai memilih metode.** Bisa sesi/capture baru yang sesuai, atau dataset eksternal jika definisi label dan fitur kompatibel. Replay ulang PCAP yang sama tidak menciptakan sampel independen. Belum memilih dataset eksternal pada tahap ini. Jika sumber baru belum tersedia, laporkan batasan dan tetap sebut hasil sekarang evaluasi pengembangan; jangan mengganti namanya menjadi validasi eksternal.
4. **Tetapkan protokol sebelum membuka hasil final.** Bekukan label proxy dan aturan UNRESOLVED, skema fitur saat alert, model/parameter, fallback lookup, metrik, dan prosedur waktu. Periksa pemisahan koneksi/asal paket terhadap development dan kecukupan kelas/flow, termasuk kelas langka. Sumber baru memerlukan pemetaan label yang terdokumentasi; jika tidak setara, jangan langsung mencampurkannya.
5. **Fit hanya pada development yang disetujui, lalu evaluasi sumber final sekali untuk keputusan tersebut.** TF-IDF, imputasi, rentang lookup, serta parameter tidak belajar dari final. Jika suatu hari tuning diperlukan, gunakan validasi di dalam development dan fit preprocessing per fold train. Setelah hasil final dilihat, perubahan yang terinspirasi hasil itu merupakan siklus pengembangan baru dan membutuhkan test independen baru untuk klaim konfirmatori berikutnya.
6. **Laporkan kegagalan dan cakupan.** UNRESOLVED bukan negatif; jangan mengekstrapolasi kinerja 92,73% data berlabel ke 100% alert. Laporkan kehilangan kelas serangan, konflik label, signature baru, dan pergeseran trafik, meskipun accuracy keseluruhan tinggi. Untuk klaim keamanan sebenarnya, audit packet/transaction dan rule tetap diperlukan; sekarang label masih asosiasi flow.

Evaluasi final bukan syarat untuk mulai menulis hasil pengembangan. Saat bimbingan Anda sudah dapat menunjukkan manfaat serta biayanya, lalu meminta kesepakatan ruang lingkup dan bukti tambahan yang realistis sebelum menyatakan model final.

## 8. Versi artefak yang konsisten dan langkah menyimpan pipeline

| Komponen | Versi/path yang dipakai laporan ini |
| --- | --- |
| Data + fold sumber | `data/processed/eksperimen_trafik_v3/run_20261016_focus7/` |
| Implementasi fitur sumber | `eksperimen_pola_trafik.py`: `build_features`, `make_encoder`, `scores` |
| Kode pembanding baru | `perbandingan_lookup_rf.py` |
| Notebook pembanding baru | `perbandingan_lookup_rf.ipynb` |
| Hasil yang ditampilkan | `data/processed/perbandingan_lookup_rf/run_20261016_195701_079612/` |
| Laporan | `laporan_perbandingan_lookup_rf.md` |
| Pengujian | `test_perbandingan_lookup_rf.py` |
| Pipeline final | **Belum dibuat; menunggu keputusan metode dan protokol final** |

Notebook menunjuk folder hasil ini secara eksplisit, tidak mengambil otomatis hasil paling baru. Jika mengulang eksperimen, kode membuat folder baru. Laporan dan path notebook perlu diperbarui secara sadar bila ingin menerbitkan versi hasil berikutnya. Helper bersama tidak diubah pada pekerjaan ini; jika helper/model/source berubah, hasil lama tidak otomatis berlaku untuk kode baru.

Sesudah keputusan metode dibuat, simpan seluruh transformasi yang dibutuhkan (normalisasi dan penurunan fitur, imputasi, TF-IDF/lookup, serta classifier), bukan hanya objek RF. Tetapkan kontrak input dan kelas output, simpan di satu folder versi bersama referensi dataset/fold dan laporan ringkas. Uji bahwa prediksi setelah save-load sama dengan sebelum disimpan pada contoh terpilih. Notebook final harus memakai path pipeline tersebut. Tidak perlu hash kriptografi atau manifest berlebihan untuk tujuan ini. Penyimpanan pipeline final dilakukan **sebelum** membuka hasil evaluasi final, sehingga artefak yang diuji sudah tetap.

## 9. Peta kode agar mudah dipelajari

| Fungsi | Penjelasan konseptual |
| --- | --- |
| `numeric_keys` | Membuat kunci lookup dari teks dan konteks numerik. |
| `fit_numeric_lookup` | Belajar median/rentang dari train, lalu menghitung label mayoritas tiap kunci dan fallback. |
| `fit_model` | Menyiapkan satu dari empat metode; RF mempertahankan konfigurasi sebelumnya. |
| `predict_model` | Mengubah input dengan alat yang sudah dilatih dan menghasilkan prediksi; lookup juga memberi tanda kunci ditemukan. |
| `snapshot_input` | Mengubah snapshot mentah dalam memori menjadi hanya fitur yang diizinkan. |
| `benchmark` | Mengukur jalur prediksi pada input sama dengan warm-up dan urutan metode acak. |
| `score_rows` | Menghitung metrik pada seluruh resolved, tujuh target, dan setiap signature. |
| `paired_cluster_summary` | Menggambarkan variasi selisih accuracy dengan mengambil ulang koneksi utuh, tanpa melatih ulang. |
| `run_comparison` | Memakai fold tersimpan, mengecek overlap, melatih/prediksi/benchmark, menyimpan bukti hasil baru. |

Operasi teks/angka deterministik boleh dihitung sebelum split karena tidak belajar distribusi data. Median, kuantil, vocabulary/IDF, dan label mayoritas berbeda: semuanya wajib dipelajari dari train. Ini alasan tahap-tahap tersebut ditempatkan di fungsi fit dalam loop fold.

Enam berkas hasil memiliki fungsi penelitian yang langsung dipakai: `metrics.csv` (skor), `oof_predictions.csv` (bukti prediksi per alert), `timing_samples.csv` (pengukuran mentah), `fit_times.csv` (biaya fit dan rentang aktual), `folds.csv` (pemisahan), `paired_comparison.csv` (perbandingan berpasangan). Dataset asli tidak disalin atau diubah oleh perbandingan ini.

Untuk membaca hasil: buka notebook dan jalankan semua sel; bawaan hanya membaca hasil tersimpan. Untuk mengulang eksperimen ke folder baru:

```powershell
.\venv\Scripts\python.exe -X utf8 .\perbandingan_lookup_rf.py
```

Untuk pengujian kode:

```powershell
.\venv\Scripts\python.exe -X utf8 -m unittest test_perbandingan_lookup_rf -v
```

Lima pengujian lulus: fallback hanya dari train, seri memilih TP, rentang mengenali angka berdekatan, median/batas rentang tidak berubah oleh test, dan seleksi input menyingkirkan label/identitas. Pemeriksaan eksekusi aktual mereproduksi semua prediksi RF/lookup signature v3, memverifikasi overlap nol, dan memastikan 68.221 ID test unik. Notebook memeriksa ulang metrik pooled dari prediksi serta jumlah pengukuran waktu. Ini pemeriksaan implementasi; tidak membuktikan keamanan label.

## 10. Kalimat untuk bimbingan

> Dengan fold koneksi yang sama, lookup yang juga menerima konteks numerik mencapai 97,05% accuracy pada tujuh signature campuran, sedangkan RF teks dan numerik 99,86%. RF mengurangi kesalahan dari 578 menjadi 28, tetapi membutuhkan waktu lebih lama: median sekitar 16,94 ms versus 11,80 ms per alert dari snapshot dalam memori. Hasil ini mendukung RF sebagai kandidat pada data pengembangan, belum sebagai pemenang final. Evaluasi akhir harus memakai sumber yang belum digunakan memilih metode, dengan definisi label, risiko kehilangan TP, dan target waktu yang disepakati terlebih dahulu.
