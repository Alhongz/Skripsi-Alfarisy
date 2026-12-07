# Rancangan dashboard Streamlit untuk skripsi

Tanggal: 21 Oktober 2026. Status: **rancangan**, belum implementasi UI. `app/app.py` tetap kosong. Rancangan ini melengkapi eksperimen, bukan menggantikan evaluasi ilmiah.

## Mengapa layak ditambahkan?

Dashboard membantu mendemonstrasikan bagaimana hasil klasifikasi dipakai untuk triase: alert yang diprediksi positif masuk antrean prioritas, sedangkan prediksi negatif masuk antrean tinjau lanjutan. Alert tidak dihapus otomatis. Penguji dapat menelusuri contoh benar/salah dan memahami konsekuensi pengurangan beban kerja.

Kontribusi ilmiah tetap terletak pada pertanyaan penelitian, pelabelan, rancangan evaluasi dan hasil ablasi. Dashboard adalah artefak penerapan dan komunikasi hasil. Jangan menyebut keberadaan UI sebagai bukti model lebih akurat atau sudah efektif pada jaringan produksi.

## Empat tab yang disarankan

| Tab | Isi utama | Tujuan |
| --- | --- | --- |
| Ringkasan data | Total alert, resolved/unresolved, cakupan, distribusi per hari dan signature, versi sumber | Menunjukkan data yang benar-benar dapat dievaluasi |
| Evaluasi & ablasi | Pilihan semua resolved/tujuh signature, tabel metrik, hasil tiap fold, confusion matrix, kasus salah | Membandingkan RF numerik, teks, gabungan dan lookup secara jujur |
| Simulasi triase | Dua antrean prediksi, jumlah FP yang dipindahkan dan TP yang ikut tersisih jika label tersedia | Memperlihatkan manfaat serta biaya kesalahan |
| Detail alert | Signature, sembilan angka snapshot, keputusan model, label rujukan, alasan labeling dan referensi GT | Membantu pengguna/penguji memeriksa bukti per alert |

Wireframe ringkas:

```text
Triase Alert Suricata                 [Versi data/model] [Mode: Evaluasi]
----------------------------------------------------------------------
[Ringkasan] [Evaluasi & Ablasi] [Simulasi Triase] [Detail Alert]

Cakupan data     Balanced accuracy     Recall positif     Positif tersisih
  92,73%            dari OOF               dari OOF              jumlah

[Semua resolved / Tujuh signature] [Model] [Hari] [Signature]

Grafik hasil tiap fold             Tabel numerik vs teks vs gabungan
Confusion matrix                  Daftar alert dengan prediksi berbeda

Pilih alert -> snapshot numerik -> label rujukan & bukti -> prediksi
```

Tampilan awal sebaiknya tidak hanya menonjolkan kartu accuracy 99,86%. Angka tersebut khusus tujuh signature pada evaluasi pengembangan RF gabungan. Tampilkan cakupan, balanced accuracy, recall positif, serta jumlah positif yang tersisih di tempat yang sama. Persentase perlu disertai pembilang/penyebut.

## Dua mode data yang harus dibedakan

**Mode evaluasi:** baca prediksi out-of-fold yang tersimpan, misalnya `data/processed/ablasi_tfidf/run_20261021/oof_predictions.csv`. Prediksi ini dibuat oleh model yang tidak dilatih pada kelompok koneksi alert tersebut. Tampilkan label rujukan dan metrik dari tabel ini. Jangan memakai model full-fit untuk menghitung ulang accuracy atas data training yang sama.

**Mode inferensi:** muat `models/pipeline_rf_context.joblib`, kemudian prediksi event EVE baru. Tampilkan “prediksi positif/negatif”, bukan “TP/FP terbukti”. Jika data baru tidak memiliki ground truth, accuracy, FPR dan jumlah TP yang tersisih tidak dapat dihitung. Tidak boleh memakai label prediksi sebagai label kebenaran.

RF gabungan tetap model aplikasi sesuai keputusan penelitian sekarang. Model numerik saja dalam ablasi belum disimpan sebagai model final. Pilihan model pada tab evaluasi hanya memilih kolom prediksi OOF, bukan secara otomatis mengganti model inferensi.

## Visual yang paling berguna

1. **Distribusi data:** batang bertumpuk per hari untuk TP/FP/UNRESOLVED. Jelaskan TP/FP adalah asosiasi terhadap flow ground truth, belum validasi makna keamanan setiap rule.
2. **Ablasi:** titik/garis accuracy dan balanced accuracy per fold; tabel jumlah salah kedua kelas. Untuk selisih kecil, tampilkan juga jumlah alert, bukan memperbesar grafik persentase tanpa konteks.
3. **Triase:** tampilkan berapa negatif berhasil diturunkan prioritasnya dan berapa positif ikut turun. Biaya salah negatif lebih mudah dipahami dari contoh konkret daripada accuracy saja.
4. **Tujuh signature:** tabel per signature berisi jumlah TP/FP, recall TP dan kedua jenis salah. Selalu tampilkan ukuran sampel; ada signature dengan sangat sedikit FP.
5. **Detail:** bandingkan dua arah paket/byte serta umur flow. Grafik ini menerangkan input, bukan membuktikan sebab keputusan model. Jangan menyajikan feature importance sebagai sebab-akibat.

## Jalur implementasi yang sederhana

Mulai dengan mode evaluasi lokal yang hanya membaca CSV hasil eksperimen. Tahap berikutnya menambahkan inferensi dari potongan EVE JSONL; tidak perlu mengunggah PCAP berukuran GB. Untuk EVE besar, sediakan pilihan berkas lokal yang diproses per baris/batch agar tidak memuat seluruh log ke RAM atau widget upload sekaligus.

Gunakan `src.inference.load_pipeline` dan `predict_alerts` untuk model utama. Fitur diambil dari `flow` dalam event alert, tidak dari event akhir flow. Rumus tetap berasal dari `src.features`; UI tidak menulis ulang rumus umur/share/bytes-per-packet.

Model dapat disimpan dalam cache resource agar rerun antarmuka tidak memuat ulang atau melatihnya. Ini sesuai penggunaan cache untuk objek model pada [dokumentasi Streamlit `st.cache_resource`](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.cache_resource). Berkas CSV hasil evaluasi dapat dibaca terpisah dan pilihan/filter tidak memanggil `.fit()`.

Metadata audit seperti IP, waktu, ID dan referensi GT boleh ditampilkan untuk penelusuran; metadata tersebut tetap tidak menjadi fitur estimator. Jika menampilkan `predict_proba`, beri nama **skor model**, bukan peluang pasti serangan, karena kalibrasi probabilitas belum diuji. Threshold baru merupakan perubahan metode yang memerlukan evaluasi sendiri.

## Kriteria selesai untuk versi awal

- Setiap tab menyebut versi data dan ruang lingkup metrik.
- Metrik evaluasi cocok dengan CSV OOF; baris yang difilter memiliki penyebut yang terlihat.
- Prediksi dan label rujukan dibedakan dengan nama/warna yang jelas.
- UNRESOLVED tetap terlihat sebagai data yang belum memiliki label evaluasi, bukan diam-diam menjadi FP.
- Prediksi negatif tidak menghapus alert, dan contoh positif tersisih dapat diperiksa.
- Input kosong/missing ditangani sesuai kontrak pipeline; nilai tanpa bukti tidak dikarang.
- Waktu pemuatan, ekstraksi dan inferensi diukur terpisah bila hendak dilaporkan sebagai performa aplikasi.

Prioritas pengerjaan yang disarankan: ringkasan + evaluasi/ablasi dahulu, detail kesalahan berikutnya, lalu inferensi. Dengan demikian dashboard langsung membantu diskusi skripsi, tanpa mengalihkan fokus ke dekorasi atau tuning model.
