# Dashboard Streamlit klasifikasi alert Suricata

Implementasi: **24 Oktober 2026**. Lokasi: `D:\NGODING\SEMESTER7\Github\Skripsi-Alfarisy`.

Dashboard ini menampilkan hasil penelitian dan mendemonstrasikan alur inferensi. Tidak ada training, tuning, perubahan label, atau penggantian model. Pedoman yang ditemukan adalah **AGENTS.md**; tidak ada berkas AGENT.MD tunggal.

## 1. Menjalankan aplikasi

Dari terminal PowerShell di root repositori utama:

```powershell
cd D:\NGODING\SEMESTER7\Github\Skripsi-Alfarisy
.\venv\Scripts\python.exe -m streamlit run app/app.py
```

Jika venv sudah diaktifkan, perintah ringkasnya:

```powershell
streamlit run app/app.py
```

Untuk membatasi server pada komputer lokal, tambahkan `--server.address 127.0.0.1`. Buka URL lokal yang dicetak terminal, biasanya `http://localhost:8501`. Hentikan dengan **Ctrl+C** di terminal server.

Tidak perlu menjalankan kembali labeling, notebook, TF-IDF, atau training sebelum membuka aplikasi jika artefak penelitian yang ditentukan sudah tersedia.

## 2. Berkas yang ditambahkan/diisi

| Berkas | Peran |
| --- | --- |
| `app/app.py` | Halaman Streamlit, navigasi, cache data/model, kartu, tabel, grafik, form inferensi dan pesan kesalahan |
| `app/utils.py` | Pembaca OOF, perhitungan metrik, parser JSONL serta penghubung inferensi dengan modul penelitian |
| `app/__init__.py` | Menandai folder app sebagai package Python agar impor utilitas jelas |
| `tests/test_dashboard.py` | Pengujian pytest fungsi data/metrik/parser/inferensi tanpa framework UI tambahan |
| `DASHBOARD_NOTES.md` | Catatan ini |

`app/app.py` sebelumnya kosong. Folder `src/`, `models/`, `data/`, dan notebook dipertahankan. Requirements tidak diubah; pytest dipasang pada venv untuk menjalankan pengujian yang diminta.

## 3. Penyesuaian terhadap rancangan dashboard sebelumnya

Acuan: `reports/rancangan_dashboard_streamlit.md`. Rancangan 21 Oktober menyarankan empat tab; spesifikasi terbaru meminta **dua halaman dengan navigasi sidebar**. Isinya dipetakan sebagai berikut:

| Isi rancangan | Implementasi |
| --- | --- |
| Ringkasan data | Kartu total/resolved/unresolved/cakupan pada Evaluasi Kinerja; distribusi resolved per hari dalam expander |
| Evaluasi dan ablasi | Pilihan cakupan/metode, tabel perbandingan, grafik kesalahan, hasil per fold, confusion matrix dan rincian tujuh signature |
| Simulasi triase | Jumlah negatif yang berhasil diturunkan prioritasnya dan positif tersisih pada evaluasi; dua antrean prediksi pada inferensi |
| Detail alert | Contoh kesalahan OOF beserta ID/label/prediksi; sembilan fitur snapshot dan metadata alert pada inferensi |

Rancangan lama tetap merupakan dokumen historis dan tidak ditimpa. Pernyataan “UI belum dibuat” di dokumen tersebut berlaku saat rancangan ditulis; status implementasi terbaru mengikuti catatan ini.

Fitur filter yang disediakan adalah cakupan dan metode untuk evaluasi, serta pemilihan ID alert untuk detail. Belum ada filter global hari/signature yang mengubah semua kartu. Ini menjaga penyebut metrik tetap jelas dan sesuai dua cakupan eksperimen.

## 4. Halaman Evaluasi Kinerja

Sumber utama:

```text
data/processed/ablasi_tfidf/run_20261021/oof_predictions.csv
```

Halaman ini **tidak memanggil loader model joblib**. Semua angka kinerja dihitung dari pasangan label rujukan dan prediksi OOF. `metrics.csv` dari folder yang sama dipakai sebagai pembanding di pengujian, bukan sebagai angka yang diketik manual dalam kartu.

Pembaca CSV mengecek kolom wajib, ID unik, signature tidak kosong, label/prediksi TP atau FP, dan nomor fold 1–5. Halaman memastikan jumlah 68.221 resolved dan 105 signature sesuai versi penelitian; jika tidak cocok, tampilkan error alih-alih memadukan angka versi berbeda.

Total **73.572** dan UNRESOLVED **5.351** adalah metadata versi dataset yang telah ditetapkan. OOF hanya memuat **68.221 resolved**, sehingga cakupan **92,73%**. UNRESOLVED tidak diberi label negatif dan tidak masuk penyebut evaluasi.

Default tampilan adalah **Tujuh Signature Target + RF Gabungan**. Nilainya:

| Metrik | Tujuh signature | Seluruh resolved |
| --- | ---: | ---: |
| Sampel | 19.562 | 68.221 |
| Akurasi RF gabungan | 99,8569% | 99,9502% |
| Balanced accuracy RF gabungan | 99,8454% | 99,9499% |
| Recall TP RF gabungan | 99,9202% | 99,9573% |
| Positif tersisih | 9 | 15 |
| Negatif tertahan | 19 | 19 |

Kartu menyertakan pembilang/penyebut absolut. Tabel perbandingan memuat RF Gabungan, RF Numerik Saja, RF Teks Saja, Lookup Signature dan Lookup Numerik. Nama terakhir diberi catatan bahwa lookup tersebut menggunakan **signature + rentang numerik**, bukan numerik saja.

Studi ablasi menghitung selisih pada cakupan terpilih. Catatan khusus tujuh signature selalu menyebut TP tersisih **34 → 9**, tanpa klaim signifikansi statistik. Grafik memperlihatkan dua jenis salah, bukan hanya kenaikan accuracy. Rincian signature memperlihatkan sampel dan kedua kelas agar perubahan pada kelas kecil tidak tertutup oleh accuracy tinggi.

Confusion matrix memakai **baris Label Rujukan** dan **kolom Prediksi Model**:

| Label rujukan | Prediksi negatif | Prediksi positif |
| --- | --- | --- |
| FP / negatif | Negatif benar dikenali | Negatif masih tertahan (false positive) |
| TP / positif | Positif tersisih (false negative) | Positif benar dikenali |

TP/FP sebagai nama kelas dataset perlu dibedakan dari istilah benar/salah pada matriks. Label rujukan sendiri merupakan proxy asosiasi flow terhadap ground truth, bukan validasi makna keamanan setiap rule.

Distribusi per hari hanya memuat resolved karena OOF tidak memuat UNRESOLVED. Detail kesalahan OOF menampilkan metadata yang benar-benar ada. Snapshot lengkap, kandidat GT, paket dan ruleset tidak tersedia dalam CSV OOF tersebut dan tidak dikarang oleh UI.

## 5. Halaman Demonstrasi Inferensi

Banner: **“Mode Demonstrasi Alur Inferensi (Bukan Pengukuran Kinerja Evaluasi)”**.

Input dapat berupa path EVE lokal atau upload JSON/JSONL/NDJSON kecil. Formatnya **satu objek JSON per baris**. Path relatif dihitung dari root repositori. Batas upload **10 MB**; untuk log besar gunakan path lokal.

Urutan proses:

1. `parse_eve` membaca per baris, memilih hanya event `alert`, dan mencatat nomor baris asal.
2. Event `flow` akhir **ditolak dari daftar inferensi** dan jumlahnya ditampilkan. Event non-alert lainnya dilewati. Log campuran tetap bisa dipakai; berkas yang hanya memuat flow/non-alert tidak menghasilkan prediksi.
3. Signature kosong, JSON rusak atau struktur event tidak valid menghasilkan pesan error dengan lokasi baris bila tersedia. Batch yang gagal tidak menghasilkan hasil parsial yang ditampilkan sebagai sukses.
4. `get_model` memanggil `src.inference.load_pipeline` hanya ketika tombol inferensi dijalankan. Model berasal dari `models/pipeline_rf_context.joblib`; pengguna tidak mengunggah model pengganti.
5. `infer_events` menggunakan `src.features.alert_snapshot` dan `build_features` untuk menampilkan sembilan input. Rumus umur, rasio paket/byte dan bytes-per-packet tidak disalin ke UI.
6. Label diperoleh melalui **`src.inference.predict_alerts`**. Pipeline tersimpan menjalankan ekstraksi fitur, imputasi, TF-IDF dan prediksi yang sama dengan arsitektur utama.
7. Karena API `predict_alerts` saat ini hanya mengembalikan label, skor diambil melalui `predict_proba` pipeline yang sama, pada snapshot yang sama. Indeks kelas dibaca dari `model.classes_`, bukan diasumsikan tetap.

**Skor Model** adalah skor untuk kelas yang diprediksi, bernilai 0–1 dan belum terkalibrasi. Skor 1,0 tidak membuktikan kebenaran keamanan alert. Tidak dilakukan threshold tuning atau pemilihan parameter di dashboard.

Label TP dipresentasikan sebagai **Prediksi Positif / Prioritas tinggi**, dan FP sebagai **Prediksi Negatif / Prioritas rendah**. Semua prediksi tetap terlihat pada tab “Semua prediksi”; dua tab tambahan mengelompokkan antreannya. Tidak ada alert yang dihapus dari berkas sumber.

Snapshot yang missing atau tidak valid mengikuti imputasi model; UI menampilkan peringatan jumlah alert yang memiliki nilai missing. Detail memperlihatkan angka sebelum imputasi serta metadata rule/transaksi jika ada. Metadata tersebut bukan fitur tambahan bagi model. Prediksi dari data tanpa ground truth tidak diberi angka accuracy/FPR atau label kebenaran buatan.

### Batas pembacaan dan hasil terakhir

- Default: **1.000 alert**, dapat dipilih 1–5.000.
- Maksimal **200.000 baris** dibaca tiap proses.
- Ketika batas tercapai, UI menyatakan bahwa bagian berikutnya belum diperiksa. Data yang diproses merupakan awal berkas, bukan sampel acak atau keseluruhan berkas.
- JSON yang rusak setelah batas tersebut belum diperiksa; aplikasi tidak mengklaim seluruh berkas valid.
- Hasil terakhir disimpan pada session state agar pilihan detail alert tidak memicu inferensi ulang. Sumber berkas tetap tercantum. Tekan tombol lagi untuk menjalankan masukan yang diubah.
- Ketika proses baru gagal, hasil lama dibersihkan agar tidak terlihat seolah hasil dari input gagal.

## 6. Cache dan struktur kode

- `st.cache_data`: menyimpan hasil pembacaan OOF. Path dan waktu perubahan file menjadi kunci cache; tidak ada hash kriptografi antarartefak penelitian.
- `st.cache_resource`: menyimpan pipeline yang dimuat. Model tidak dilatih ulang pada rerun UI dan tidak dimutasi oleh aplikasi.
- `app/utils.py` berisi fungsi yang dapat diuji tanpa menjalankan server Streamlit.
- `app/app.py` mengatur tampilan dan menangkap error dengan `st.error`/`st.warning`.

Pemakaian ini mengikuti [cache data Streamlit](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.cache_data) dan [cache resource untuk model](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.cache_resource). Implementasi diperiksa dengan Streamlit **1.65.0** yang terpasang, tanpa meningkatkan versi paket penelitian.

## 7. Pengujian

Pytest **9.1.1** dipasang pada venv karena sebelumnya belum tersedia. Pada komputer baru:

```powershell
.\venv\Scripts\python.exe -m pip install pytest
.\venv\Scripts\python.exe -m pytest tests/test_dashboard.py -q
```

Test aktual: **31 pengujian dashboard lulus**, meliputi:

- Jumlah baris/kelas/signature dan subset tujuh target pada OOF aktual.
- Metrik lima metode × dua cakupan sesuai `metrics.csv` pooled OOF.
- Confusion matrix gabungan pada tujuh target `[[8263, 19], [9, 11271]]` dan ablasi 34 → 9.
- Penolakan ID duplikat, label/prediksi tidak valid, kolom hilang, signature kosong dan fold tidak valid.
- JSONL kosong/rusak, struktur salah, flow akhir, log campuran dan batas pembacaan.
- Penggunaan snapshot bersama, pemetaan antrean, dan skor kelas terpilih meski urutan `classes_` dibalik.

Pemeriksaan jalannya halaman dilakukan satu kali dengan pemeriksa bawaan Streamlit, tanpa menambah framework UI/dependensi lain: kedua cakupan dan semua metode tampil tanpa exception; loader model sengaja diblokir selama evaluasi dan tidak dipanggil. Demonstrasi berhasil memprediksi tiga alert EVE Senin dengan model sebenarnya, detail snapshot tetap dapat dipilih tanpa memuat ulang model, serta input kosong/berkas hilang ditangani dengan pesan yang sesuai. Ini pemeriksaan fungsi, bukan pengukuran akurasi baru atau benchmark latensi.

Seluruh suite repositori juga lulus melalui pytest: **83 test dan 5 subtest**. Pemeriksaan browser lokal digunakan untuk memastikan tampilan dapat dibaca; kartu metrik utama disusun dua kolom agar nilai persentase empat desimal tidak terpotong pada panel browser yang lebih sempit.

## 8. Batas interpretasi

Dashboard tidak memperkuat validitas label hanya karena hasilnya terlihat rapi. Fold tetap merupakan evaluasi pengembangan, sebagian signature dapat berulang antar train/test, dan data berasal dari testbed yang sama. Pengurangan alert pada simulasi tidak otomatis sama dengan pengurangan beban kerja analis di produksi.

Antarmuka ini belum mengukur waktu parsing, ekstraksi, dan inferensi secara terpisah; tidak membuat klaim latensi. Pemilihan model pada halaman evaluasi hanya memilih kolom OOF; halaman inferensi tetap memakai RF gabungan yang telah ditetapkan. Rujukan ilmiah dan pembahasan ablasi lengkap tetap berada di `reports/hasil_ablasi_tfidf.md`.
