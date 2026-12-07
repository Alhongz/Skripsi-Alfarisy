# Studi ablasi TF-IDF: apakah sembilan fitur trafik sudah cukup?

Tanggal eksekusi: **21 Oktober 2026**. Repositori utama: `D:\NGODING\SEMESTER7\Github\Skripsi-Alfarisy`. Data: versi `opsi3_20261019`. Fold: `run_20261016_focus7`, dipertahankan. Hasil baru: `data/processed/ablasi_tfidf/run_20261021/`.

## Jawaban utama

**Fitur numerik saja sudah menghasilkan kinerja yang sangat tinggi. Penambahan TF-IDF masih memberikan perbaikan empiris pada konfigurasi dan data pengembangan ini, terutama mengurangi positif yang salah tersisih.** Perbaikannya kecil dalam poin persentase, tetapi terlihat dalam jumlah kesalahan. Belum ada dasar untuk menyebutnya signifikan secara statistik atau pasti berlaku pada jaringan lain.

Pada tujuh signature berlabel campuran, RF numerik menghasilkan accuracy **99,7137%**, sedangkan RF gabungan **99,8569%**. Selisihnya **+0,1431 poin persentase**. Total kesalahan turun **56 → 28**, dan alert positif yang salah diprediksi negatif turun **34 → 9**. Pada seluruh resolved, accuracy **99,8915% → 99,9502%**, total kesalahan **74 → 34**.

Dengan demikian, angka 99,86% tidak tepat diklaim seluruhnya berasal dari teks TF-IDF. Ablasi menunjukkan kinerja tinggi tetap ada ketika teks dihapus. Sebaliknya, tidak tepat juga mengatakan teks sama sekali tidak membantu. Bukti menunjukkan tambahan manfaat pada keputusan tertentu, dengan beberapa pertukaran kesalahan yang harus tetap dilaporkan.

## 1. Pertanyaan dan rancangan eksperimen

Pertanyaan: **apakah penambahan cabang teks signature meningkatkan hasil RF dibandingkan RF yang hanya menerima sembilan fitur snapshot trafik, pada data uji dan konfigurasi yang sama?**

| Varian | Input estimator | Tujuan |
| --- | --- | --- |
| `rf_numeric_only` | Sembilan angka + indikator missing hasil fit train | Ablasi utama: cabang teks dihapus sepenuhnya |
| `rf_text_only` | TF-IDF `signature_clean` | Kontrol tambahan: melihat kemampuan teks tanpa konteks numerik |
| `rf_text_numeric` | TF-IDF + sembilan angka + indikator missing | Kontrol gabungan, mereproduksi arsitektur resmi |

Lookup signature, lookup signature + rentang numerik, selalu FP, dan selalu TP tetap ditampilkan. Prediksinya diambil dari OOF utama yang sudah tersimpan setelah memeriksa kesamaan ID, label dan fold. Baseline tersebut tidak dilatih ulang pada seluruh data dan tidak menggunakan label test sebagai lookup. Nama historis `lookup_binned_numeric` **masih memakai signature bersama rentang numerik**, sehingga bukan baseline numerik saja.

Semua RF benar-benar dilatih ulang sebanyak lima kali, total **15 fit**. Model utama full-fit di `models/pipeline_rf_context.joblib` tidak dipakai untuk menilai data training dan tidak diganti oleh eksperimen ini.

### Data dan cakupan

- Dataset lengkap: **73.572** alert; TP **35.100**, FP **33.121**, UNRESOLVED **5.351**.
- Evaluasi: **68.221 resolved**, **105 signature**; cakupan labeling **92,73%**. UNRESOLVED tidak dianggap FP dan tidak masuk supervised evaluation.
- Fokus tujuh signature: **19.562** alert, terdiri atas TP **11.280** dan FP **8.282**.
- Sumber mengikuti dataset utama yang memakai Jumat bersih `eve_friday.json` dan Senin–Kamis. Eksperimen ini membaca dataset hasil penyiapan, tidak mereplay PCAP atau melabel ulang.
- Label tetap **proxy asosiasi flow terhadap ground truth**, bukan bukti bahwa setiap rule Suricata benar/salah secara semantik keamanan.

Lima fold SGKF lama digunakan kembali: grup **hari + tuple koneksi dua arah**, stratifikasi **label × keanggotaan tujuh target**, seed 42. Keanggotaan tersimpan diperiksa terhadap reproduksi algoritme; tidak dibuat split baru untuk memperoleh skor tertentu. Signature dapat berulang antar train/test; ini menguji koneksi yang terpisah dalam dataset yang sama, bukan generalisasi pada signature yang seluruhnya baru.

### Sembilan fitur dan penanganan missing

1. `pkts_toserver` dan 2. `pkts_toclient`: jumlah paket per arah saat alert.
3. `bytes_toserver` dan 4. `bytes_toclient`: jumlah byte per arah saat alert.
5. `flow_age_seconds`: selisih waktu alert dengan awal flow.
6. `client_packet_share`: paket ke client dibagi total paket kedua arah.
7. `client_byte_share`: byte ke client dibagi total byte kedua arah.
8. `bytes_per_packet_server`: byte ke server dibagi paket ke server.
9. `bytes_per_packet_client`: byte ke client dibagi paket ke client.

Semua dihitung ulang melalui `src.features.build_features`. Tidak ada join statistik akhir flow, IP, port, waktu absolut, label, attack_type, atau identitas sumber sebagai fitur estimator. Waktu absolut hanya dipakai untuk menghitung umur lalu dikeluarkan dari input model. Metadata tersebut dapat tetap berada di tabel audit/kelompok split.

Pembagian nol menjadi missing, bukan dipaksa nol. Median dan indikator missing dipelajari pada train setiap fold (`SimpleImputer(strategy="median", add_indicator=True, keep_empty_features=True)`). Pada data ini, **3.374** baris memiliki `bytes_per_packet_client` kosong; delapan fitur lainnya tidak kosong. Hasil numerik yang diterima RF adalah **10 kolom** di semua fold: sembilan fitur dasar dan satu indikator missing. Jadi “numerik saja” dalam laporan ini mencakup indikator tersebut, mengikuti preprocessing model utama.

RF numerik benar-benar menerima `features[NUMERIC]`, tanpa kolom signature. Pembentukan fitur bersama membaca signature untuk varian lainnya, tetapi teks tidak memasuki encoder numerik. Test memastikan perubahan teks tidak mengubah sembilan angka atau prediksi model numerik.

### Konfigurasi tetap

`n_estimators=100`, `criterion="gini"`, `max_depth=None`, `min_samples_split=2`, `min_samples_leaf=1`, `max_features="sqrt"`, `bootstrap=True`, `class_weight=None`, `random_state=42`, `n_jobs=1`. Parameter lain mengikuti factory RF utama dan versi sklearn 1.9.1. Tidak ada tuning, resampling, threshold baru, interpolasi atau perubahan label.

TF-IDF memakai `lowercase=False` karena teks sudah dinormalisasi, dengan `token_pattern=r"(?u)\b\w+(?:[.-]\w+)*\b"`. Kosakata dan IDF hanya dipelajari dari train. Tidak dilakukan scaling numerik tambahan; perlakuan numerik sama dengan model resmi.

**Batas penting untuk interpretasi ablasi:** nilai `max_features="sqrt"` sama, tetapi jumlah kandidat fitur nominal berbeda akibat dimensi input. RF numerik memiliki 10 kolom/3 kandidat, sedangkan gabungan memiliki 276–296 kolom/16–17 kandidat per split. Karena itu eksperimen mengukur dampak menghapus cabang teks **dalam algoritme dengan konfigurasi tetap**, termasuk perubahan representasi dan pemilihan fitur acak. Hasilnya bukan pemisahan kausal murni “makna bahasa” dari seluruh efek dimensi. Detail `max_features` dijelaskan pada [dokumentasi RandomForestClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html).

## 2. Hasil tujuh signature: 19.562 alert

Angka persentase berikut berasal dari gabungan prediksi out-of-fold: setiap alert menjadi test tepat sekali. “Positif tersisih” berarti label TP diprediksi FP; “negatif tertahan” berarti label FP diprediksi TP.

| Model | Accuracy % | Balanced accuracy % | Macro-F1 % | Recall TP % | FPR % | Positif tersisih | Negatif tertahan |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| RF numerik | 99,7137 | 99,7165 | 99,7069 | 99,6986 | 0,2656 | 34 | 22 |
| RF teks | 92,6183 | 91,5583 | 92,2795 | 98,4752 | 15,3586 | 172 | 1.272 |
| RF teks + numerik | 99,8569 | 99,8454 | 99,8534 | 99,9202 | 0,2294 | 9 | 19 |
| Lookup signature | 92,6183 | 91,5583 | 92,2795 | 98,4752 | 15,3586 | 172 | 1.272 |
| Lookup signature + rentang numerik | 97,0453 | 96,5811 | 96,9483 | 99,6099 | 6,4477 | 44 | 534 |
| Selalu FP | 42,3372 | 50,0000 | 29,7443 | 0,0000 | 0,0000 | 11.280 | 0 |
| Selalu TP | 57,6628 | 50,0000 | 36,5735 | 100,0000 | 100,0000 | 0 | 8.282 |

RF numerik menurunkan prioritas **8.260 dari 8.282 negatif** (99,7344%); gabungan **8.263** (99,7706%). Kenaikan jumlah negatif yang berhasil disisihkan hanya tiga secara bersih. Manfaat yang lebih jelas adalah penurunan positif tersisih sebesar 25 alert (34 → 9, berkurang 73,53% relatif). Ini simulasi triase dengan label rujukan, bukan bukti penurunan beban kerja analis di lingkungan produksi.

![Jumlah kesalahan tiap varian RF pada tujuh signature](figures/ablasi_tfidf_20261021.png)

Accuracy dengan bobot total satu untuk tiap flow: numerik **99,8394%**, gabungan **99,8677%**. Flow positif yang seluruh alert positifnya pada cakupan tujuh signature tersisih: **5 → 3**, dari **2.737** flow positif. “Seluruhnya” dihitung di dalam cakupan yang dianalisis; alert di luar cakupan tidak ikut dihitung.

### Konsistensi antar fold

| Fold | Accuracy numerik % | Accuracy gabungan % | Selisih (poin persentase) | Positif tersisih numerik → gabungan | Negatif tertahan numerik → gabungan |
| --- | ---: | ---: | ---: | --- | --- |
| 1 | 99,7955 | 99,9233 | +0,1278 | 5 → 1 | 3 → 2 |
| 2 | 99,5654 | 99,8466 | +0,2812 | 8 → 3 | 9 → 3 |
| 3 | 99,7956 | 99,8211 | +0,0256 | 6 → 3 | 2 → 4 |
| 4 | 99,7956 | 99,8211 | +0,0256 | 4 → 2 | 4 → 5 |
| 5 | 99,6166 | 99,8722 | +0,2556 | 11 → 0 | 4 → 5 |

Accuracy mean ± simpangan baku sampel (ddof=1): numerik **99,7137 ± 0,1135%**, gabungan **99,8569 ± 0,0428%**, teks **92,6183 ± 0,7978%**. Besaran setelah ± adalah poin persentase. Balanced accuracy mean ± SD: numerik **99,7165 ± 0,1166%**, gabungan **99,8454 ± 0,0445%**. Gabungan memperbaiki accuracy dan balanced accuracy pada kelima fold, tetapi FPR memburuk pada fold 3–5.

SD ini deskriptif, bukan confidence interval. Fold memiliki data latih yang beririsan sehingga lima hasil bukan lima eksperimen independen. Tidak dilakukan uji signifikansi yang menganggap ribuan alert saling independen.

### Pemeriksaan keputusan berpasangan

- Keduanya benar: **19.492** alert; keduanya salah: **14**.
- Numerik salah, gabungan benar: **42** alert (27 TP, 15 FP), tersebar pada **22 koneksi**.
- Numerik benar, gabungan salah: **14** alert (2 TP, 12 FP), tersebar pada **10 koneksi**.
- Perbaikan bersih: **28** keputusan, bukan seluruh 42 perbaikan tanpa biaya.

Beberapa perbaikan berulang dalam koneksi yang sama; koneksi dengan perbaikan terbanyak memiliki delapan alert. Karena itu 42 perbaikan tidak boleh diperlakukan sebagai 42 bukti independen. Semua ID dan keputusan tersedia di `oof_predictions.csv`; ringkasannya di `paired_comparison.csv`.

## 3. Hasil per signature: manfaat tidak seragam

Nama pada tabel menghilangkan awalan `suricata stream` saja. Notasi kesalahan = **positif tersisih / negatif tertahan**.

| Signature | TP / FP aktual | Accuracy numerik → gabungan % | Kesalahan numerik → gabungan | Balanced accuracy numerik → gabungan % |
| --- | --- | --- | --- | --- |
| 3way handshake synack with wrong ack | 29 / 4 | 87,8788 → 87,8788 | 4/0 → 2/2 | 93,1034 → 71,5517 |
| 3way handshake wrong seq wrong ack | 141 / 756 | 98,5507 → 99,8885 | 0/13 → 0/1 | 99,1402 → 99,9339 |
| closewait fin out of window | 31 / 6.254 | 99,9682 → 99,9682 | 2/0 → 2/0 | 96,7742 → 96,7742 |
| fin2 fin with wrong seq | 72 / 1 | 97,2603 → 98,6301 | 2/0 → 0/1 | 98,6111 → 50,0000 |
| packet with invalid ack | 1.838 / 289 | 99,6239 → 99,7649 | 4/4 → 1/4 | 99,1991 → 99,2808 |
| packet with invalid timestamp | 7.403 / 726 | 99,7540 → 99,9016 | 19/1 → 1/7 | 99,8028 → 99,5112 |
| shutdown rst invalid ack | 1.766 / 252 | 99,6531 → 99,6531 | 3/4 → 3/4 | 99,1214 → 99,1214 |

`invalid timestamp` kehilangan lebih sedikit TP tetapi menahan lebih banyak FP. `fin2` gabungan menyelamatkan dua TP, namun gagal pada satu-satunya FP; akibatnya accuracy naik sementara balanced accuracy turun ke 50%. `synack` accuracy tetap dengan pertukaran dua jenis salah. `closewait` tidak berubah; `shutdown` memiliki jumlah salah sama walaupun ada keputusan individual yang bertukar. Jangan menyimpulkan teks meningkatkan semua signature atau semua metrik.

## 4. Seluruh resolved: 68.221 alert

| Model | Accuracy % | Balanced accuracy % | Macro-F1 % | Recall TP % | FPR % | Positif tersisih | Negatif tertahan |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| RF numerik | 99,8915 | 99,8922 | 99,8914 | 99,8689 | 0,0845 | 46 | 28 |
| RF teks | 97,8746 | 97,8262 | 97,8702 | 99,4929 | 3,8405 | 178 | 1.272 |
| RF teks + numerik | 99,9502 | 99,9499 | 99,9501 | 99,9573 | 0,0574 | 15 | 19 |
| Lookup signature | 97,8628 | 97,8136 | 97,8584 | 99,5100 | 3,8827 | 172 | 1.286 |
| Lookup signature + rentang numerik | 99,1322 | 99,1101 | 99,1311 | 99,8746 | 1,6545 | 44 | 548 |

Perbaikan bersih gabungan: **40** keputusan (+0,0586 poin persentase); **55** keputusan diperbaiki dan **15** keputusan menjadi salah. Flow positif yang semua alert positifnya tersisih: **10 → 6**, dari **2.747** flow positif. Empat alert TP Heartbleed tetap tersisih pada kedua RF; skor tinggi tidak menyelesaikan kelemahan kelas langka ini.

Ukuran fold seluruh resolved berbeda jauh, sehingga pooled accuracy bukan rata-rata tak berbobot dari lima accuracy. Mean ± SD accuracy per fold: numerik **99,8675 ± 0,0842%**, gabungan **99,9344 ± 0,0433%**. Gunakan label yang jelas saat memilih ringkasan untuk BAB IV.

## 5. Narasi metode untuk BAB III

Bagian berikut dapat diadaptasi sebagai subbab **Pengujian Kontribusi Fitur melalui Studi Ablasi**. Angka hasil eksperimen ditempatkan pada BAB IV, bukan dipakai sebagai alasan awal penentuan rancangan.

> Penelitian ini melakukan studi ablasi untuk mengevaluasi kontribusi cabang representasi teks terhadap klasifikasi alert. Pengujian membandingkan Random Forest dengan fitur numerik snapshot trafik, Random Forest dengan fitur teks TF-IDF, dan Random Forest dengan gabungan kedua kelompok fitur. Varian numerik dibentuk dengan menghilangkan seluruh cabang TF-IDF, sedangkan rumus fitur trafik dan prosedur penanganan nilai hilang dipertahankan. Perbandingan ini digunakan untuk mengetahui apakah peningkatan kinerja model gabungan tetap terlihat setelah dibandingkan dengan konteks trafik saja, sehingga kontribusi teks tidak diasumsikan berdasarkan akurasi model gabungan semata.
>
> Data yang digunakan adalah 68.221 alert dengan label resolved, terdiri atas 35.100 label positif dan 33.121 label negatif. Status unresolved tidak dimasukkan ke pelatihan atau perhitungan kinerja klasifikasi, namun jumlah dan cakupannya tetap dilaporkan. Label positif dan negatif merepresentasikan hasil pencocokan alert terhadap flow ground truth pada metode pelabelan penelitian, bukan validasi semantik keamanan setiap aturan deteksi.
>
> Evaluasi menggunakan lima fold berbasis StratifiedGroupKFold dengan keanggotaan kelompok koneksi yang telah ditetapkan sebelumnya. Kelompok dibentuk dari hari dan tuple koneksi dua arah untuk mencegah alert dari koneksi yang sama muncul pada data latih dan data uji. Stratifikasi menggunakan kombinasi label dan keanggotaan tujuh signature target agar fokus analisis memiliki kedua kelas pada setiap fold. Keanggotaan fold, data, label, dan seed dipertahankan untuk seluruh varian. Dengan demikian, selisih hasil dapat diperiksa melalui prediksi pada alert uji yang sama.
>
> Setiap varian menggunakan Random Forest sebanyak 100 pohon dengan random_state 42 dan konfigurasi yang sama. Pembentukan sembilan fitur dilakukan secara deterministik dari snapshot event alert. Median imputasi serta indikator nilai hilang dipelajari hanya dari data latih. Pada varian yang memakai teks, kosakata dan bobot IDF juga dipelajari hanya dari data latih setiap fold. Model numerik tidak menerima teks signature, IP, timestamp absolut, metadata label, atau statistik yang baru tersedia setelah alert. Tidak dilakukan penyesuaian parameter berdasarkan hasil data uji dalam eksperimen ablasi ini.
>
> Kinerja dinilai menggunakan accuracy, balanced accuracy, macro-F1, recall kelas positif dan false positive rate. Dalam simulasi triase, dihitung jumlah alert negatif yang berhasil diturunkan prioritasnya serta alert positif yang ikut tersisih. Hasil dilaporkan pada seluruh data resolved, gabungan tujuh signature berlabel campuran, dan masing-masing signature. Prediksi out-of-fold dikumpulkan untuk perhitungan agregat; rata-rata serta simpangan baku per fold dilaporkan terpisah. Analisis berpasangan menghitung keputusan yang membaik dan memburuk setelah cabang teks ditambahkan.
>
> Besaran kontribusi empiris dinyatakan sebagai selisih metrik model gabungan terhadap model numerik, misalnya Δaccuracy = accuracy(gabungan) − accuracy(numerik). Selisih positif pada accuracy tidak serta-merta berarti semua jenis kesalahan berkurang, sehingga recall positif, FPR, dan jumlah salah tiap signature dianalisis bersama. Nilai max_features berupa akar jumlah fitur dipertahankan; perubahan dimensi input karena ablasi turut mengubah jumlah kandidat fitur pada pembentukan pohon. Oleh karena itu, hasil diinterpretasikan sebagai kontribusi cabang teks dalam konfigurasi model tersebut, bukan bukti kausal murni tentang pemahaman semantik teks.
>
> Evaluasi ini merupakan evaluasi pengembangan pada satu sumber dataset dengan fold yang sudah digunakan sebelumnya. Pemisahan koneksi mengurangi kebocoran antarkelompok yang didefinisikan, tetapi tidak menjamin ketiadaan seluruh bias testbed atau membuktikan generalisasi pada jaringan dan signature baru. Klaim signifikansi statistik maupun efektivitas operasional tidak dibuat hanya berdasarkan selisih akurasi pengembangan.

Alasan penggunaan kelompok dan batas stratifikasi didukung oleh [panduan cross-validation sklearn](https://scikit-learn.org/stable/modules/cross_validation.html#cross-validation-iterators-for-grouped-data). Rujukan tersebut menjelaskan mekanisme pemisahan kelompok; ia bukan sumber angka hasil penelitian ini. Untuk daftar pustaka, sesuaikan format sitasi kampus dan cantumkan versi pustaka yang benar-benar digunakan.

## 6. Narasi hasil singkat untuk BAB IV / jawaban penguji

> Ablasi menunjukkan bahwa RF dengan fitur numerik saja mencapai accuracy 99,7137% pada tujuh signature target. Model gabungan mencapai 99,8569%, dengan penurunan total kesalahan dari 56 menjadi 28. Penurunan terutama berasal dari jumlah alert positif yang salah tersisih, yaitu 34 menjadi 9. Hasil ini menunjukkan bahwa konteks trafik telah menyediakan kemampuan diskriminasi yang kuat dan cabang teks memberikan perbaikan tambahan pada konfigurasi yang diuji. Perbaikan tidak merata pada setiap signature; beberapa peningkatan recall positif disertai kenaikan false positive rate. Oleh karena itu, kontribusi teks dinyatakan sebagai manfaat empiris tambahan pada evaluasi pengembangan, bukan sebagai satu-satunya penyebab akurasi tinggi atau bukti generalisasi lintas jaringan.

Jawaban lisan yang sederhana: **“Saya sudah menguji model tanpa teks. Hasilnya tetap tinggi, jadi fitur trafik memang kuat. Teks memberi tambahan kecil pada persentase akurasi tetapi mengurangi positif yang terlewat. Saya tetap menunjukkan kasus yang memburuk dan belum mengeklaim signifikansi statistik atau hasil pada jaringan lain.”**

## 7. Batas bukti dan keputusan

- Dataset hanya memiliki 105 teks unik; teks dapat berperan sebagai identitas jenis rule. Ablasi ini belum membedakan manfaat representasi bahasa dari manfaat identitas signature, misalnya dibandingkan one-hot signature.
- Perbaikan beberapa alert dalam satu koneksi tidak independen. Tidak dilakukan uji p-value berbasis asumsi alert independen atau klaim confidence interval dari SD fold.
- Fold telah dipakai untuk pengembangan sebelumnya; hasil bukan final test independen. Model/testbed/sumber labeling tetap sama.
- Label proxy, toleransi waktu GT dan UNRESOLVED masih membatasi makna keamanan hasil. PCAP/ruleset belum diperiksa ulang pada eksperimen ini.
- Waktu fit dan satu batch predict dicatat sebagai diagnostik. Pengukuran tersebut tidak mencakup parsing EVE/penurunan snapshot, urutannya tetap, dan tidak diulang sebagai benchmark. Jangan menggunakannya sebagai klaim latensi satu alert atau kecepatan dashboard.
- Arsitektur resmi RF gabungan masih dipertahankan. RF numerik sekarang menjadi pembanding ablasi yang penting, bukan model final baru. Tidak ada tuning atau pergantian model demi menaikkan skor.

## 8. Berkas baru dan cara mempelajari kode

| Berkas | Isi |
| --- | --- |
| `src/experiments/ablasi_tfidf.py` | Factory tiga varian, loop fold tetap, metrik dan perbandingan keputusan |
| `tests/test_ablasi_tfidf.py` | Enam pengujian input numerik, median/kosakata train-only, rumus dan pasangan keputusan |
| `notebooks/experiments/ablasi_tfidf.ipynb` | Penjelasan dan tabel/visual interaktif untuk membaca hasil, opsi menjalankan eksperimen ulang |
| `reports/hasil_ablasi_tfidf.md` | Laporan ini dan draf BAB III/IV |
| `reports/rancangan_dashboard_streamlit.md` | Ide tab, alur, visual dan batas penggunaan dashboard |
| `reports/figures/ablasi_tfidf_20261021.png` | Grafik kesalahan kedua kelas pada tujuh signature |
| `data/processed/ablasi_tfidf/run_20261021/` | Empat CSV hasil: OOF, metrik, perbandingan berpasangan, diagnostik fold |

Urutan belajar fungsi:

1. `make_ablation_model`: memilih encoder teks/numerik/gabungan lalu memasang RF yang sama. Perbedaan model dapat dilihat langsung dari cabang `if`.
2. `input_columns`: membatasi kolom yang benar-benar dikirim ke estimator. Varian numerik mendapat tepat sembilan nama kolom dasar.
3. `run_experiment`: membaca data, memeriksa fold, menghitung fitur deterministik, lalu mengulang fit/predict train-test pada setiap fold. `.fit()` hanya menerima baris train.
4. `metric_rows`: menghitung metrik seluruh resolved, tujuh target dan masing-masing signature dengan fungsi metrik utama yang sudah ada.
5. `paired_rows`: membandingkan benar/salah pada alert yang sama untuk memisahkan perbaikan dan kemunduran.
6. CSV ditulis setelah semua fold selesai. Folder run baru wajib belum ada agar bukti sebelumnya tidak tertimpa; ini pemeriksaan praktis, bukan sistem hash/manifest.

Lingkungan aktual: Python 3.14.3, pandas 3.0.6, NumPy 2.5.3, SciPy 1.18.1, scikit-learn 1.9.1. Factory dan rumus bersama menggunakan versi kode arsitektur utama saat run ini; perubahan kode inti kelak memerlukan pencatatan versi eksperimen baru.

Jalankan dari root repositori utama:

```powershell
.\venv\Scripts\python.exe -X utf8 -m unittest discover -s tests -v
.\venv\Scripts\python.exe -X utf8 -m src.experiments.ablasi_tfidf
```

Perintah kedua otomatis membuat folder run baru berdasarkan waktu. Untuk nama tertentu, gunakan `--output data/processed/ablasi_tfidf/run_replikasi_01` dengan folder yang belum ada. Tidak perlu menjalankan kembali labeling atau melatih model final untuk mereproduksi ablasi ini. Input lokal yang dibutuhkan adalah dataset/OOF utama dan referensi focus7; berkas data besar tidak disertakan dalam Git.

Notebook default **membaca hasil run 21 Oktober** agar mudah dipelajari tanpa mengulang training. Ubah `RUN_EXPERIMENT = True` bila ingin melatih ulang; hasil ditulis ke folder baru dan tampilan notebook memakai run tersebut. Pilih kernel venv skripsi. Berkas notebook, laporan, dan grafik yang disimpan saat pekerjaan ini merujuk run 21 Oktober.

## 9. Verifikasi aktual

- **52/52 unit test lulus**, termasuk enam test ablasi baru; tanpa skip.
- Lima fold: overlap flow, koneksi dua arah dan kandidat GT **nol**.
- ID, label, fold dan kontrol RF gabungan cocok dengan artefak utama; kontrol gabungan juga identik dengan referensi historis, untuk seluruh 68.221 alert.
- Data/label/model utama serta eksperimen terdahulu tidak ditimpa. Hanya file baru dan folder hasil ablasi baru ditambahkan.
- Notebook baru lulus **Run All tujuh sel kode, nol error**, dengan output tersimpan memakai kernel venv skripsi. Eksekusi ini membaca hasil ablasi yang telah dilatih lewat CLI; tidak mengulang 15 fit secara redundan.
- **378 baris metrik** diperiksa ulang dari prediksi OOF menggunakan accuracy, balanced accuracy (untuk subset dua kelas), macro-F1 dan confusion matrix sklearn; semuanya cocok. Tidak ada prediksi RF yang kosong. Setiap alert muncul tepat sekali; setiap flow dan koneksi hanya berada pada satu fold uji.

Lihat [rancangan dashboard](rancangan_dashboard_streamlit.md) untuk pemanfaatan hasil. Dashboard sebaiknya menampilkan OOF untuk evaluasi dan model full-fit hanya untuk inferensi, dengan kedua mode diberi nama yang jelas.
