> **Catatan perpindahan 19 Oktober 2026:** dokumen ini merekam tahap terdahulu. Arsitektur aktif dan lokasi baru dijelaskan pada README serta reports/restrukturisasi_opsi3.md. Nama/path lama di dalam isi merupakan jejak historis.

# Hasil eksperimen opsi 3: konteks trafik pada tujuh signature campuran

Tanggal: 16 Oktober 2026. Hasil utama: folder **run_20261016_focus7**.

**Tambahan statistik trafik membantu secara kuat pada kelompok tujuh signature, tetapi belum menyelesaikan seluruh kasus.** Akurasi gabungan meningkat dari **92,62% (teks) menjadi 99,86% (teks + statistik numerik)**. Lima signature membaik akurasinya; dua tetap. Gabungan seluruh fitur mencapai 99,83%, sehingga menambah semua fitur bukan otomatis pilihan yang lebih baik.

Angka utama berasal dari eksperimen final dengan stratifikasi khusus kelompok target. Hasil pilot terdahulu tetap disimpan dan tidak digunakan sebagai hasil utama. Label sumber dan berkas penelitian lama tidak ditimpa.

## 1. Apa sebenarnya yang diuji?

Tujuh signature yang sebelumnya mempunyai label TP dan FP tetap menjadi target, ditetapkan sebelum pelatihan. Istilah campuran bukan tuduhan bahwa datanya pasti salah; teks signature sama dapat muncul pada konteks berbeda.

Model dilatih memakai **seluruh 68.221 alert resolved**, lalu dievaluasi khusus pada **19.562 alert dari tujuh signature**: 11.280 TP dan 8.282 FP. Semua model menggunakan baris dan fold yang sama. Signature dominan DOS prompt tidak termasuk kelompok target, meskipun tetap ada dalam data train keseluruhan.

Fokus utama sesuai permintaan adalah accuracy. Recall setiap kelas, balanced accuracy, dan jumlah kesalahan turut disertakan agar accuracy yang tinggi tidak menyembunyikan kelas kecil.

## 2. Pemeriksaan EVE Jumat baru

Eksperimen membaca `data/eve_json/eve_friday_fixed.json` secara eksplisit. EVE Jumat lama masih ada, tetapi tidak digabungkan ke eksperimen ini.

- 7.829 alert, sesuai counter detect.alert terakhir.
- Satu rangkaian replay menurut pemeriksaan reset uptime/counter paket.
- Nol JSON rusak; nol identitas alert/paket yang muncul pada flow ID berbeda.
- 9.997.874 paket menurut counter decoder; alert_queue_overflow = 0.
- 52.468 rules loaded dan nol rules failed, sama jumlahnya dengan hari lain.
- Pengguna mengonfirmasi PCAP, versi Suricata, ruleset, dan konfigurasi sama. Kesamaan isi ruleset/PCAP tidak dibuktikan melalui berkas sumber pada eksperimen ini.

Label Jumat dihitung ulang memakai aturan labeling v2 yang sama: 843 TP, 5.321 FP, dan 1.665 UNRESOLVED. Ada 47 baris GT invalid yang tetap ditangani oleh aturan v2, bukan dibetulkan untuk meningkatkan skor. ID Jumat baru memakai `friday_fixed:nomor_baris`, dan `friday_lineage.csv` menelusuri padanan lama.

Sebanyak 7.633 alert memiliki padanan identitas pada data lama dan seluruh labelnya konsisten. Ada 196 yang tidak memiliki padanan persis: 195 UNRESOLVED dan 1 FP. Karena itu jumlah sama dengan replay lama yang kedua tidak boleh dianggap bukti seluruh urutan/event identik.

Data Senin–Kamis diverifikasi cocok dengan artefak lama; labelnya dipertahankan. Korpus eksperimen: 73.572 alert = 35.100 TP + 33.121 FP + 5.351 UNRESOLVED. Cakupan resolved **92,73%**. Notebook labeling lama tetap menunjuk sumber lamanya; hasil baru ini belum mengganti seluruh pipeline utama secara otomatis.

Kesimpulan sumber: indikasi penggabungan dua replay Jumat yang ditemukan sebelumnya tidak muncul pada berkas fixed. Ini pemeriksaan struktur/replay, belum validasi makna keamanan label.

## 3. Fitur yang ditambahkan

| Fitur | Sumber dan makna |
|---|---|
| pkts_toserver / pkts_toclient | Jumlah paket kumulatif yang dicatat pada snapshot event alert, masing-masing arah |
| bytes_toserver / bytes_toclient | Counter byte pada snapshot yang sama; jangan dianggap otomatis ukuran payload aplikasi |
| flow_age_seconds | Timestamp alert dikurangi flow.start, setelah konversi UTC |
| client_packet_share | Paket ke client / jumlah paket kedua arah |
| client_byte_share | Byte ke client / jumlah byte kedua arah |
| bytes_per_packet_server / client | Counter byte dibagi counter paket pada masing-masing arah |
| app_proto dan direction | Protokol aplikasi dan arah alert yang tercatat saat event dibuat |
| category, severity, proto, kelompok port | Metadata yang sudah diuji pada eksperimen sebelumnya |

Jumlah fitur numerik baru: **sembilan**. Port tetap memakai aturan lama: nilai 0–1023 terpisah, 1024–49151 satu kategori, 49152–65535 satu kategori. To-server/to-client mengikuti orientasi flow Suricata, bukan identitas penyerang/korban.

Counter paket, byte, dan umur flow tersedia pada seluruh resolved; tidak ada umur negatif. Rata-rata byte per paket ke client tidak terdefinisi pada 3.374 alert karena jumlah paket ke client nol. Nilai itu menjadi NaN, lalu diimputasi median train dan diberi indikator missing. App_proto kosong pada 13.799 alert resolved; dijadikan kategori `missing`. Nilai missing tidak diisi dari label atau statistik test.

Fitur diambil **langsung dari event alert**, tanpa mengambil total dari event `flow` akhir, tanpa agregasi seluruh sesi, dan tanpa kolom statistik CSV ground truth. Alamat IP, waktu absolut, flow ID, pcap_cnt, attack_type, kandidat GT, match_quality, dan label_reason bukan fitur.

## 4. Rancangan evaluasi final dan jejak perubahan

Lima fold menggunakan StratifiedGroupKFold, shuffle=True, random_state=42. Grup = hari + tuple koneksi dua arah. Strata = **label × keanggotaan kelompok tujuh signature**. Kolom strata hanya untuk pembagian, bukan masukan model.

Setiap fold test kelompok target memuat 2.256 TP dan 1.656–1.657 FP. Overlap flow, koneksi, dan kandidat GT antara train/test adalah **nol di semua fold**. Setiap alert menjadi test tepat satu kali. Signature boleh berulang, karena tujuan eksperimen adalah membedakan konteks pada signature yang dikenal, bukan menguji signature baru.

TF-IDF, one-hot, median imputasi, dan seluruh baseline lookup hanya di-fit pada train tiap fold. RF tetap 100 pohon, random_state=42, max_features=sqrt, tanpa class_weight atau tuning. Penambahan dimensi ikut mengubah jumlah kandidat fitur per node pada sqrt; perbandingan ini menilai paket representasi pada konfigurasi tetap.

**Mengapa ada dua run?** Pilot pada `run_20261016_162213_381434` melakukan stratifikasi label global. Pemeriksaan menunjukkan dua fold target berisi nol TP, karena pembagian global dipengaruhi dua flow dominan di luar target. Rancangan diperbaiki agar cocok dengan pertanyaan penelitian. Tidak memilih seed atau parameter dari skor. Semua kandidat dilatih ulang pada fold final yang sama; hasil pilot tetap utuh. Total 50 pelatihan: 25 pilot dan 25 final.

## 5. Hasil gabungan tujuh signature

| Metode | Accuracy | Balanced accuracy | Recall TP | FP tersisih benar | TP ikut tersisih | FP salah dipertahankan |
|---|---|---|---|---|---|---|
| Selalu FP | 42,34% | 50,00% | 0,00% | 8282 | 11280 | 0 |
| Selalu TP | 57,66% | 50,00% | 100,00% | 0 | 0 | 8282 |
| Lookup signature | 92,62% | 91,56% | 98,48% | 7010 | 172 | 1272 |
| Lookup signature + konteks port | 95,44% | 94,84% | 98,76% | 7530 | 140 | 752 |
| RF teks | 92,62% | 91,56% | 98,48% | 7010 | 172 | 1272 |
| RF teks + metadata/port | 95,55% | 94,97% | 98,76% | 7551 | 140 | 731 |
| RF teks + metadata/port + aplikasi/arah | 95,69% | 95,11% | 98,91% | 7562 | 123 | 720 |
| RF teks + statistik trafik numerik | 99,86% | 99,85% | 99,92% | 8263 | 9 | 19 |
| RF teks + seluruh fitur | 99,83% | 99,82% | 99,86% | 8264 | 16 | 18 |

`FP tersisih benar` = negatif diprediksi negatif; `TP ikut tersisih` = positif salah diprediksi negatif. Ini simulasi keputusan triase, bukan penghapusan alert operasional.

RF teks membuat **1.444 kesalahan**: 172 positif ikut tersisih + 1.272 negatif salah dipertahankan. RF teks + numerik membuat **28 kesalahan**: 9 positif ikut tersisih + 19 negatif salah dipertahankan. Accuracy meningkat **7,24 poin persentase**, dan jumlah kesalahan turun sekitar 98,06% relatif terhadap RF teks pada subset ini.

RF seluruh fitur membuat **34 kesalahan**: 16 positif ikut tersisih + 18 negatif salah dipertahankan. Dibanding model numerik, hanya satu negatif tambahan tersisih, tetapi tujuh positif tambahan ikut hilang. Jadi hasil tidak mendukung anggapan bahwa seluruh metadata harus selalu ditambahkan.

Lookup konteks masih wajib dilaporkan (95,44%), tetapi kali ini statistik trafik memberi kenaikan lebih besar daripada metadata/port saja. RF numerik versus lookup konteks mengurangi TP tersisih dari 140 menjadi 9 dan FP salah dipertahankan dari 752 menjadi 19.

## 6. Hasil setiap signature

| Signature (awalan SURICATA STREAM dihilangkan) | TP | FP | Teks | Teks + numerik | Seluruh fitur |
|---|---|---|---|---|---|
| 3way handshake synack with wrong ack | 29 | 4 | 87,88% | 87,88% | 81,82% |
| 3way handshake wrong seq wrong ack | 141 | 756 | 84,28% | 99,89% | 100,00% |
| closewait fin out of window | 31 | 6254 | 99,51% | 99,97% | 99,97% |
| fin2 fin with wrong seq | 72 | 1 | 98,63% | 98,63% | 100,00% |
| packet with invalid ack | 1838 | 289 | 86,41% | 99,76% | 99,53% |
| packet with invalid timestamp | 7403 | 726 | 91,07% | 99,90% | 99,94% |
| shutdown rst invalid ack | 1766 | 252 | 87,51% | 99,65% | 99,45% |

**Lima accuracy membaik dan dua tetap untuk teks + numerik.** Angka gabungan 99,86% tidak berarti setiap signature mencapai angka tersebut. Jika masing-masing signature diberi bobot sama, rata-rata accuracy adalah 90,76% untuk RF teks, **97,96% untuk RF numerik**, dan 97,24% untuk RF seluruh fitur.

Jika yang dirata-ratakan adalah balanced accuracy setiap signature, hasilnya 50,00% untuk teks, 88,02% untuk numerik, dan 94,58% untuk seluruh fitur. Jadi urutan konfigurasi bergantung pada apa yang diprioritaskan. Perbedaan pada FIN2 sangat dipengaruhi satu FP saja; jangan menetapkan pemenang universal dari agregat mana pun.

![Perbandingan accuracy tujuh signature](data/processed/eksperimen_trafik_v3/run_20261016_focus7/akurasi_7_signature.png)

Rincian kesalahan model teks + numerik:

| Signature | TP salah menjadi FP | FP salah menjadi TP | Recall TP | Recall FP |
|---|---|---|---|---|
| 3way handshake synack with wrong ack | 2 | 2 | 93,10% | 50,00% |
| 3way handshake wrong seq wrong ack | 0 | 1 | 100,00% | 99,87% |
| closewait fin out of window | 2 | 0 | 93,55% | 100,00% |
| fin2 fin with wrong seq | 0 | 1 | 100,00% | 0,00% |
| packet with invalid ack | 1 | 4 | 99,95% | 98,62% |
| packet with invalid timestamp | 1 | 7 | 99,99% | 99,04% |
| shutdown rst invalid ack | 3 | 4 | 99,83% | 98,41% |

Interpretasi penting:

- **Wrong seq wrong ack:** model teks kehilangan seluruh 141 TP. Dengan statistik numerik seluruh 141 dipertahankan; tersisa satu FP yang salah dipertahankan. Ini contoh kuat manfaat konteks dalam korpus ini.
- **Closewait:** accuracy teks sudah 99,51%, tetapi seluruh 31 TP justru tersisih. Statistik numerik mempertahankan 29/31 TP. Inilah alasan accuracy perlu dibaca bersama recall per kelas.
- **SYNACK wrong ACK:** accuracy numerik tetap 87,88%; empat kesalahan berpindah dari 4 FP menjadi 2 FP + 2 TP. Balanced accuracy naik dari 50% ke 71,55%, tetapi ada trade-off kehilangan positif. Seluruh fitur malah menurunkan accuracy menjadi 81,82%. Kasus ini belum terselesaikan.
- **FIN2:** hanya satu FP dari total 73 alert. RF numerik tetap salah pada FP tersebut. RF metadata/seluruh fitur benar pada satu contoh itu, tetapi sampelnya terlalu kecil untuk mengklaim kemampuan yang stabil. Pada fold yang menguji FP tunggal tersebut, tidak ada contoh FP signature itu dalam train; model hanya bisa memakai pola dari signature lain.

## 7. Variasi fold, flow, dan contoh pola

| Metode | Accuracy rata-rata ± SD, 5 fold |
|---|---|
| Selalu FP | 42,34 ± 0,01% |
| Selalu TP | 57,66 ± 0,01% |
| Lookup signature | 92,62 ± 0,80% |
| Lookup signature + konteks port | 95,44 ± 0,77% |
| RF teks + metadata/port + aplikasi/arah | 95,69 ± 0,74% |
| RF teks + metadata/port | 95,55 ± 0,77% |
| RF teks + statistik trafik numerik | 99,86 ± 0,04% |
| RF teks | 92,62 ± 0,80% |
| RF teks + seluruh fitur | 99,83 ± 0,06% |

SD adalah simpangan baku deskriptif antar-fold, bukan interval kepercayaan atau bukti signifikansi. Train antar-fold saling tumpang tindih. Untuk signature dengan kelas sangat sedikit, recall per fold dapat tidak terdefinisi; kode tidak mengarang nilai nol/satu untuk kelas yang tidak ada.

Dengan bobot total satu per flow di subset tujuh signature, accuracy RF teks = **94,44%**, RF numerik = **99,87%**, RF seluruh fitur = **99,83%**. Balanced accuracy berbobot flow = 94,24%, 99,86%, dan 99,80%. Peningkatan bukan hanya akibat menghitung pengulangan alert sebagai observasi independen, tetapi hubungan antar-koneksi dalam testbed tetap menjadi batasan.

Ada 2.737 flow positif dalam subset target. Seluruh positif dalam subset dari 172 flow tersisih oleh RF teks; turun menjadi **3 flow** dengan RF numerik dan **5 flow** dengan RF seluruh fitur. Ini hitungan dalam subset tujuh signature, bukan jaminan nasib seluruh alert dari flow tersebut.

Notebook menampilkan median fitur **train fold pertama** per signature/label untuk ilustrasi perbedaan pola. Pada kumpulan data ini, beberapa signature memperlihatkan perbedaan umur flow, jumlah paket, atau proporsi byte antar-kelas. Ini analisis deskriptif setelah evaluasi, bukan aturan universal 'flow muda berarti serangan' dan bukan penjelasan kausal tiap keputusan RF. Notebook juga menghitung kemunculan vektor fitur identik pada train/test; tidak dibuat inventaris/hash tambahan.

Contoh konkret pada train fold pertama: untuk `wrong seq wrong ack`, median TP memiliki 1 paket ke server, 2 ke client, dan umur 0,012057 detik; median FP memiliki 20 paket ke server, 29 ke client, dan umur 0,381051 detik. Untuk `closewait`, median umur TP 0,074419 detik dan FP 9,194645 detik. Teksnya sama, tetapi nilai konteksnya berbeda. Median tidak menunjukkan seluruh sebaran dan tidak membuktikan sebab keputusan RF.

Dari 19.562 alert target yang diuji, 66 mempunyai seluruh fitur teks+numerik identik dengan setidaknya satu baris train pada fold-nya (0,34%); untuk gabungan seluruh fitur, 32 (0,16%). Jadi hasil tidak seluruhnya berasal dari vektor fitur yang persis berulang. Kemiripan pola yang tidak identik dan bias testbed tetap belum dihilangkan. Tidak ada flow atau kandidat GT yang melintasi fold.

## 8. Hal yang belum dapat disimpulkan

1. **Label masih proxy asosiasi flow.** Konsistensi dengan CSV CIC-IDS2017 tidak sama dengan memastikan setiap rule benar mendeteksi aktivitas berbahaya. Penambahan konteks bisa mempelajari pola pembentukan label/testbed.
2. **Asumsi waktu masih berlaku.** Pada data baru, 56.329 dari 68.221 resolved mengandalkan toleransi timestamp. Eksperimen tidak mengoreksi label untuk meningkatkan skor dan mempertahankan 5.351 UNRESOLVED.
3. **Tidak memakai total masa depan, tetapi waktu internal logger belum diverifikasi pada paket.** Snapshot berasal dari event alert. PCAP/ruleset tetap diperlukan untuk audit makna keamanan dan ketepatan peristiwa secara lebih mendalam.
4. **Koneksi terpisah bukan domain baru.** Signature, host, keluarga serangan, hari, dan testbed masih dapat sama. Angka tinggi dapat mencerminkan pola layanan/serangan CIC-IDS2017 yang berulang; belum membuktikan generalisasi ke trafik nyata.
5. **Jumlah teks unik tetap 105.** Opsi 3 membantu kekurangan konteks pada sebagian besar signature campuran. Ia tidak menambah keragaman bahasa signature atau menyelesaikan seluruh masalah generalisasi signature baru.
6. **Jangan memilih model final hanya dari angka ini.** Tidak ada tuning/threshold/interpolasi/dataset tambahan. Jika konfigurasi dipilih berdasarkan perbandingan ini, evaluasi final perlu dipisahkan dari proses pemilihan tersebut.
7. **Ruang lingkup penelitian berubah jika diadopsi.** Metode menjadi teks + konteks trafik, sehingga judul/batasan masalah/BAB III perlu disepakati pembimbing. RF tidak otomatis diperlukan hanya karena skornya tinggi; baseline yang memanfaatkan konteks tetap perlu dipertahankan.

Pada seluruh resolved, bukan hanya target, accuracy RF numerik 99,95%, tetapi tetap ada 15 TP salah menjadi FP. Seluruh 4 TP Heartbleed masih tersisih, sebagaimana dapat ditelusuri pada OOF. Maka peningkatan pada tujuh signature tidak boleh dipakai untuk menyatakan sistem aman menekan semua jenis alert.

## 9. Peta implementasi dan cara menjalankan

| Fungsi/konstanta | Peran |
|---|---|
| TARGET_SIGNATURES | Menetapkan tujuh target berdasarkan temuan sebelum eksperimen |
| FEATURE_SETS | Menetapkan kelima kombinasi fitur sebelum skor dihitung |
| read_source | Membaca EVE per baris, mengambil snapshot alert, dan memeriksa counter replay |
| build_features | Menghitung sembilan statistik dari snapshot; menyeleksi fitur yang boleh masuk |
| prepare_dataset | Memeriksa Senin–Kamis, memberi label Jumat fixed dengan aturan v2, menyimpan dataset baru |
| make_encoder | TF-IDF untuk teks, one-hot kategori, median/indikator untuk angka hilang |
| scores / metric_rows | Accuracy, recall, kesalahan, dan bobot flow; kelas tidak tersedia ditandai NaN |
| evaluate | Membentuk fold target, memeriksa overlap, melatih pada train, memprediksi test |

Semua kode baru berada di root repositori utama:

- `eksperimen_pola_trafik.py`
- `eksperimen_pola_trafik.ipynb`
- `test_eksperimen_pola_trafik.py`
- `hasil_eksperimen_pola_trafik.md` (laporan ini)

Notebook membaca hasil tersimpan secara bawaan. Untuk mengulang semua tahap dengan direktori output baru:

```powershell
.\venv\Scripts\python.exe -X utf8 .\eksperimen_pola_trafik.py
```

Untuk menguji kode:

```powershell
.\venv\Scripts\python.exe -X utf8 -m unittest test_eksperimen_pola_trafik -v
```

Lima pengujian mencakup: snapshot alert tidak tertukar dengan flow akhir; umur/rasio dan daftar fitur; pembagian nol/umur negatif; encoder/imputer train-only; metrik saat kelas tidak tersedia. Pemeriksaan aktual fold menolak overlap dan ketiadaan kelas target. Tidak ada hash, manifest, atau penulisan model ke pipeline produksi.

## 10. Bukti tersimpan

Folder hasil utama: `data/processed/eksperimen_trafik_v3/run_20261016_focus7/`.

- `dataset_snapshot_labeled.csv`: sumber, nomor baris EVE, label, referensi GT, dan counter snapshot untuk reproduksi.
- `source_summary.csv`, `source_stats.csv`, `friday_lineage.csv`: bukti pemeriksaan sumber baru dan penelusuran padanannya.
- `feature_quality.csv`: null dan jumlah nilai unik setelah pembentukan fitur; kategori `missing` dihitung sebagai nilai kategori.
- `folds.csv`: jumlah target per kelas dan overlap; `oof_predictions.csv`: seluruh prediksi per alert.
- `metrics.csv`: setiap fold, pooled OOF, seluruh resolved, subset target, dan setiap signature.
- `akurasi_7_signature.png`: grafik yang dibuat notebook dari hasil final.

Folder pilot `run_20261016_162213_381434` dipertahankan sebagai jejak perubahan rancangan. Notebook yang baru hanya menggunakan hasil final secara bawaan. Lingkungan: Python 3.14.3, pandas 3.0.6, scikit-learn 1.9.1.

Referensi teknis: [format EVE beserta contoh alert/flow](https://docs.suricata.io/en/latest/output/eve/eve-json-format.html), [StratifiedGroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html), [SimpleImputer](https://scikit-learn.org/stable/modules/generated/sklearn.impute.SimpleImputer.html). Referensi menjelaskan mekanisme; angka hasil berasal dari eksperimen lokal, bukan dokumentasi tersebut.

Verifikasi akhir: lima pengujian kode lulus; delapan sel notebook telah dijalankan tanpa error; semua metrik pooled diperiksa ulang dari prediksi tersimpan; 68.221 ID test unik; setiap flow/koneksi hanya berada dalam satu fold; seluruh fold target memuat kedua kelas. Grafik diperiksa secara visual. Pemeriksaan ini memastikan konsistensi implementasi, bukan membuktikan kebenaran keamanan label.

## 11. Pernyataan yang dapat dipakai saat bimbingan

> Pada evaluasi lima fold yang memisahkan koneksi dan menyeimbangkan kelompok tujuh signature, statistik paket, byte, umur flow, dan proporsi dua arah meningkatkan accuracy dari 92,62% menjadi 99,86%. Lima signature membaik akurasinya dan dua tetap, sehingga belum semua kasus selesai. Manfaat ini mendukung perluasan ke teks dan konteks trafik, tetapi belum mengatasi rendahnya keragaman signature ataupun membuktikan generalisasi di luar testbed. Validitas label dan evaluasi lanjutan tetap perlu diperkuat.
