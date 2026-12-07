> **Catatan perpindahan 19 Oktober 2026:** dokumen ini merekam tahap terdahulu. Arsitektur aktif dan lokasi baru dijelaskan pada README serta reports/restrukturisasi_opsi3.md. Nama/path lama di dalam isi merupakan jejak historis.

# Panduan preprocessing ringan untuk skripsi

Revisi 9 Oktober 2026. Tahap ini menyiapkan bentuk teks yang konsisten dan memeriksa kelengkapan kandidat eksperimen. Pada data saat ini, langkah ini **bukan kontribusi metode penelitian dan belum menunjukkan peningkatan akurasi**.

## 1. Input dan output

- Input: `data/processed/labeling_v2/dataset_alert_training_v2.csv`.
- Output tunggal: `data/processed/preprocessing_v2/dataset_alert_preprocessed_v2.csv`.
- Notebook: `notebooks/02_preprocessing.ipynb`.
- Fungsi: `src/preprocessing.py`.

Input dipilih pengguna karena berisi alert resolved TP/FP. Notebook membaca 69.056 baris dengan 29 kolom dan menambahkan hanya satu kolom, `signature_clean`, menjadi 30 kolom. Teks asli, label, metadata, urutan, dan jumlah alert dipertahankan. Signature yang berulang tidak otomatis dihapus karena satu signature dapat muncul pada banyak kejadian jaringan yang berbeda.

## 2. Operasi inti

```python
signature_clean = (
    df["signature"]
    .astype("string[python]")
    .str.lower()
    .str.replace(r"\s+", " ", regex=True)
    .str.strip()
)
```

| Operasi | Alasan |
|---|---|
| `.str.lower()` | Menyeragamkan huruf besar dan kecil. |
| `.str.replace(r"\s+", " ", regex=True)` | Mengganti rangkaian spasi, tab, atau baris baru dengan satu spasi. |
| `.str.strip()` | Menghilangkan spasi pada awal dan akhir teks. |

`astype("string[python]")` memilih penyimpanan string Python agar regex `\s` juga mengenali spasi Unicode seperti non-breaking space. Pengujian menemukan bahwa backend string Arrow pada lingkungan ini tidak membersihkan karakter tersebut dengan pola `\s` yang sama. Ini pilihan implementasi normalisasi, bukan langkah pembelajaran atau validasi tambahan.

Contoh `  ET Not recognized: CVE-2017-0144  ` menjadi `et not recognized: cve-2017-0144`. Kata `not`, angka, titik, dan tanda hubung tetap ada dalam teks bersih. Tidak ada stopword removal, stemming, penghapusan angka, atau penghapusan tanda baca, karena teks rule keamanan dapat memuat negasi dan identitas kerentanan yang bermakna.

## 3. Tiga fungsi yang perlu dipahami

`normalize_signature` menerima satu Series Pandas dan menjalankan tiga operasi di atas. Nama fungsi membuat langkah inti mudah ditemukan dan dipanggil kembali. Tidak ada tokenizer atau pembelajaran parameter di dalamnya.

`validate_frame` memeriksa kolom wajib, data kosong, null pada ID/teks/label/kelayakan, teks kosong, ID alert duplikat, target selain TP/FP, dan kelayakan data. Pemeriksaan ini mencegah dataset yang salah masuk tahap berikutnya. Fungsi tidak mengharuskan seluruh metadata lengkap; misalnya `pcap_cnt` yang kosong tidak membuat teks tidak layak.

`training_eligible` diperiksa setelah `.astype(str).str.strip().str.lower()`, sehingga boolean `True`, string `True`, dan string ` true ` diterima. Nilai lain tidak otomatis dianggap benar. Pemeriksaan tidak lagi bergantung pada satu ejaan persis `"True"` dari CSV.

`preprocess_frame` memanggil pemeriksaan tersebut, menyalin DataFrame, lalu menambahkan `signature_clean`. Pembacaan dan penyimpanan berkas dilakukan secara jelas di notebook, sehingga fungsi ini hanya menangani data dalam memori.

## 4. Mengapa CSV dibaca dengan `dtype=str`?

Input diperlakukan sebagai tabel teks agar ID flow yang panjang dan metadata identitas tidak berubah akibat inferensi tipe numerik. Target tetap berupa `TP`/`FP`, bukan angka hasil konversi. Pandas tetap membaca sel kosong sebagai nilai hilang sehingga `.isna().sum()` dapat menunjukkan kelengkapannya. Jika kelak suatu kolom numerik dipakai sebagai fitur, konversinya perlu dilakukan secara eksplisit pada tahap yang memang memerlukannya.

## 5. Urutan enam cell kode

1. **Persiapan dan pembacaan:** tentukan direktori, impor fungsi, dan baca input menggunakan `pd.read_csv(..., dtype=str)`.
2. **Pemeriksaan input:** jalankan `validate_frame`, lihat jumlah null, ID unik, dan distribusi label.
3. **Normalisasi:** jalankan `preprocess_frame`, kemudian tampilkan pasangan teks asli dan teks bersih.
4. **Ringkasan perubahan:** lihat shape, signature unik, berapa baris berubah akibat lowercase, dan berapa yang berubah karena whitespace. Angka ditampilkan dalam notebook, bukan kolom per baris.
5. **Teks dengan dua label:** gunakan `pd.crosstab` untuk melihat signature bersih yang muncul sebagai TP sekaligus FP. Label tetap mengikuti ground truth; tidak diganti mengikuti mayoritas teks.
6. **Penyimpanan:** tulis satu CSV hasil dengan `index=False`, lalu tampilkan lokasi dan ukuran hasil.

Semua cell dapat dijalankan dari atas ke bawah. Tahap ini cukup memakai hasil labeling CSV; PCAP dan EVE tidak diperlukan untuk menjalankan preprocessing.

## 6. Hasil aktual dan interpretasi

| Pemeriksaan | Hasil |
|---|---:|
| Baris sebelum/sesudah | 69.056 / 69.056 |
| TP / FP | 35.100 / 33.956 |
| Signature unik sebelum/sesudah | 105 / 105 |
| Baris berubah karena lowercase | 69.056 |
| Baris berubah karena whitespace | 0 |
| Signature bersih yang mempunyai dua label | 7 |
| Alert yang tercakup pada tujuh signature tersebut | 19.665 |
| Null pada kolom wajib | 0 |
| Null pada metadata `pcap_cnt` | 2 |

Semua signature berisi huruf besar, sehingga lowercase mengubah semua baris tanpa mengubah jumlah signature unik. Kolom `signature_changed` dihapus karena konstan dan tidak membantu pembahasan. Jumlah unik yang tetap menunjukkan tidak ada penggabungan signature berbeda akibat normalisasi ini; tidak perlu inventaris collision terpisah.

Lowercase bawaan `TfidfVectorizer` juga sudah aktif secara default. Oleh karena itu, jangan mengklaim tahap ini memperkaya kosakata, menambah informasi, atau meningkatkan performa. Rumusan yang sesuai untuk skripsi adalah: *normalisasi ringan dilakukan untuk menyeragamkan representasi teks dan memeriksa kelengkapan input; pada korpus ini, normalisasi tidak mengubah jumlah signature unik.*

## 7. Tanda hubung dalam CSV berbeda dengan token fitur

`cve-2017-0144` tetap utuh di `signature_clean`. Akan tetapi, tokenizer bawaan `TfidfVectorizer` memperlakukan tanda baca sebagai pemisah sehingga contoh itu dipecah menjadi `cve`, `2017`, dan `0144`. Penyimpanan teks bersih tidak menentukan cara tokenizer membentuk fitur.

Pada tahap TF-IDF nanti, tetapkan `token_pattern` secara eksplisit, uji contoh token keamanan yang relevan, dan jelaskan alasannya di BAB III. Pola tersebut belum dipilih dalam revisi ini karena pengguna meminta fokus pada labeling dan preprocessing. Detail default dapat diperiksa pada [dokumentasi resmi TfidfVectorizer](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html).

## 8. Penyederhanaan dan konteks AI

Tidak ada lagi hash SHA-256/MD5, manifest, inventaris signature/collision terpisah, ekspor tabel pemeriksaan tambahan, atau round-trip CSV. Flag konstan `split_created`, `tfidf_fitted`, dan `model_trained` beserta assertion-nya dihapus, bukan dianggap sebagai bukti pengujian. Tes yang tersisa memeriksa makna teks, pelestarian label/baris, dan penolakan input penting yang invalid.

Versi kode dan laporan lama dipindahkan/disalin ke `data/processed/arsip_sebelum_penyederhanaan_20261009/` sebagai riwayat revisi satu kali. Pipeline tidak membuat arsip baru setiap dijalankan. Standar sederhana untuk perubahan berikutnya tertulis di `AGENTS.md`.

Belum dilakukan pembagian train-test, fit TF-IDF, pelatihan model, atau evaluasi. Normalisasi ini bersifat deterministik per teks, sehingga tidak mempelajari statistik seluruh korpus. Pada tahap berikutnya, pembagian data harus ditetapkan sebelum mempelajari vocabulary/IDF. Jangan memakai label, `attack_type`, atau referensi ground truth sebagai fitur teks model.
