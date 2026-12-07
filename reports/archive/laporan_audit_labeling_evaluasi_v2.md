> **Catatan perpindahan 19 Oktober 2026:** dokumen ini merekam tahap terdahulu. Arsitektur aktif dan lokasi baru dijelaskan pada README serta reports/restrukturisasi_opsi3.md. Nama/path lama di dalam isi merupakan jejak historis.

# Audit labeling v2 dan rancangan evaluasi

**Ringkasan untuk dibaca dahulu**

**Temuan prioritas: EVE Jumat berisi dua rangkaian replay dan 857 pasangan alert bermetadata sama. Skor bagian 11 adalah hasil sementara pada korpus saat ini; asal replay perlu diselesaikan sebelum kesimpulan akhir. Lihat bagian 12.**

- Implementasi cocok dengan definisi **asosiasi flow** dan hasil lama dapat direproduksi. Ini belum memvalidasi makna keamanan setiap alert.
- Cakupan label biner 92,77%; 82,77% data resolved bergantung pada toleransi timestamp. Asumsi waktu tetap menjadi keterbatasan utama.
- Evaluasi baru memisahkan flow, tuple per hari, dan kandidat GT. Signature boleh berulang; hasil tidak membuktikan kemampuan menghadapi signature baru.
- RF dan lookup sama-sama memperoleh accuracy OOF sekitar 97,89%. RF menyisihkan enam negatif tambahan sekaligus enam positif tambahan. Manfaat tambahan RF belum meyakinkan.
- RF menyisihkan 178 alert positif dari 175 flow positif. Hasil ini belum cukup untuk penekanan alert otomatis.
- Tidak ada label sumber, notebook lama, model lama, atau antarmuka yang diubah. Tidak ada tuning.

Baca bagian 1 untuk arti label, bagian 3–6 untuk kualitas/bukti, dan bagian 11 untuk hasil. Lampiran A memuat seluruh signature. Bukti setiap contoh ada di `sampel_audit_labeling_v2.md`.

Tanggal 12 Oktober 2026. Repositori utama: `D:/NGODING/SEMESTER7/Github/Skripsi-Alfarisy`. Sumber EVE, ground truth, dataset, label, notebook lama, dan model lama dipertahankan.

## 1. Apa arti label?

**Positif (`TP`)**: pada tuple dua arah, protokol, hari, dan interval waktu yang sesuai, semua kandidat CSV mempunyai label selain BENIGN. **Negatif (`FP`)**: semua kandidat yang sesuai berlabel BENIGN. **UNRESOLVED**: bukti tidak cukup, tidak dapat dicocokkan, rusak, atau kandidat BENIGN dan serangan bertentangan. Tidak menemukan pasangan tidak dianggap FP. Konflik beberapa jenis serangan tetap TP dengan attack_type ambigu; kasus ini tidak muncul pada artefak aktual.

TP/FP di sini adalah **asosiasi alert dengan kelas flow**, bukan keputusan pakar mengenai ketepatan rule. Alert anomali TCP pada flow BENIGN bisa benar mendeteksi anomali; alert pada flow serangan belum tentu mendeteksi serangan itu. Karena itu istilah false positive keamanan dan pengurangan false alarm belum dapat diklaim hanya dari label ini.

## 2. Pemeriksaan implementasi dan artefak

| day | eve_alerts | csv_alerts | relevant_gt_keys | invalid_gt_keys |
| --- | --- | --- | --- | --- |
| monday | 12167 | 12167 | 9928 | 12 |
| tuesday | 5951 | 5951 | 3681 | 12 |
| wednesday | 18031 | 18031 | 7036 | 16 |
| thursday | 29594 | 29594 | 3912 | 13 |
| friday | 8692 | 8692 | 4653 | 16 |

Seluruh 74,435 alert cocok kembali pada identitas sumber, label, alasan, kandidat, referensi, kualitas, eligibility, dan flow_group. Subset training, strict, dan preprocessing juga dibandingkan seluruh kolomnya dengan subset yang seharusnya. Tidak ditemukan perbedaan; tidak ada relabeling. Ini **uji reproduksi dengan implementasi yang sama**, sehingga tidak membuktikan parser/ground truth bebas kesalahan sistematis. Penelusuran sampel menambah pemeriksaan aritmetika field mentah dengan parser terpisah, tetapi bukan pengganti validasi paket oleh pakar.

Kode sesuai definisi operasional di atas. Pemeriksaan kandidat dilakukan sebelum konsensus; key dengan GT invalid dikarantina untuk satu hari. Catatan kode: setiap string label nonkosong selain BENIGN dianggap serangan; untuk dataset ini perlu memeriksa daftar label CSV, bukan menganggap parser mengenali label baru secara umum. Kolom signature tidak dipakai menentukan label. Pencocokan tuple mempertahankan pasangan IP–port dan membedakan TCP/UDP.

## 3. Kualitas dan cakupan

| day | TP | FP | UNRESOLVED | coverage_pct |
| --- | --- | --- | --- | --- |
| friday | 843 | 6156 | 1693 | 80.522 |
| monday | 0 | 11900 | 267 | 97.806 |
| thursday | 23740 | 5301 | 553 | 98.131 |
| tuesday | 0 | 5348 | 603 | 89.867 |
| wednesday | 10517 | 5251 | 2263 | 87.449 |

Cakupan resolved: **69,056/74,435 = 92.774%**. Cakupan ini berlaku pada alert yang dihasilkan replay, bukan seluruh trafik atau seluruh serangan PCAP. UNRESOLVED tidak masuk training/evaluasi biner dan harus tetap diperiksa manual dalam simulasi triase.

Alasan status:

| label | label_reason | n |
| --- | --- | --- |
| FP | flow_consensus | 33956 |
| TP | flow_consensus | 35100 |
| UNRESOLVED | conflicting_benign_attack | 2372 |
| UNRESOLVED | invalid_ground_truth_for_tuple | 72 |
| UNRESOLVED | outside_flow_interval | 1923 |
| UNRESOLVED | tuple_not_in_ground_truth | 690 |
| UNRESOLVED | unsupported_or_missing_tuple | 322 |


Kandidat BENIGN–serangan yang bertentangan:

| kandidat | n |
| --- | --- |
| BENIGN  /  DDoS | 1328 |
| BENIGN  /  DoS Hulk | 900 |
| BENIGN  /  FTP-Patator | 141 |
| BENIGN  /  PortScan | 3 |


Kualitas waktu:

| label | interval_core | none | timestamp_tolerance |
| --- | --- | --- | --- |
| FP | 1614 | 0 | 32342 |
| TP | 10282 | 0 | 24818 |
| UNRESOLVED | 0 | 5379 | 0 |

Jumlah kandidat GT maksimum 7. Kandidat yang setuju kelas belum tentu merupakan satu flow yang berhasil diidentifikasi secara unik. Timestamp tolerance tidak berarti label pasti salah; interval core juga tidak memastikan GT benar.

## 4. Asumsi waktu dan risiko labeling

1. CSV dibaca hari/bulan/tahun; tanggal harus cocok hari rekaman. Waktu lokal diasumsikan America/Halifax (UTC−3 pada Juli 2017), EVE mempunyai offset eksplisit dan dikonversi ke UTC.
2. Jam 1–7 pada CSV tanpa AM/PM ditambah 12 jam, lalu hanya jam 08–18 diterima. Ini asumsi format dataset, bukan parser umum atau hasil sinkronisasi jam dari PCAP.
3. Flow Duration diasumsikan mikrodetik. Nilai negatif, noninteger, lebih dari sehari, atau kosong ditolak. Label kosong dan timestamp invalid juga ditolak.
4. Timestamp dianggap **dipotong**, bukan dibulatkan: awal sebenarnya berada di [t,t+q), q=60 detik atau 1 detik. Jika konvensi sumber ternyata berbeda, sebagian hasil tolerance dapat berubah.
5. Interval kandidat [t,t+q+d), batas kanan tidak ikut; interval core [t+q,t+d], kosong bila d<q. Core adalah uji lebih konservatif di bawah asumsi yang sama.
6. Satu GT invalid mengarantina tuple terkait sepanjang hari. Ini dapat mengurangi coverage. Baris GT invalid dengan tuple yang tidak dapat diparse tidak dapat ditautkan; tidak ada jaminan kelengkapan untuk kasus semacam itu.

| file | empty_rows | rows | invalid_rows | minute_precision | second_precision | invalid_time | labels |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv | 0 | 529918 | 15 | 0 | 529918 | 0 | BENIGN |
| Tuesday-WorkingHours.pcap_ISCX.csv | 0 | 445909 | 17 | 445909 | 0 | 0 | BENIGN  /  FTP-Patator  /  SSH-Patator |
| Wednesday-workingHours.pcap_ISCX.csv | 0 | 692703 | 21 | 692703 | 0 | 0 | BENIGN  /  DoS GoldenEye  /  DoS Hulk  /  DoS Slowhttptest  /  DoS slowloris  /  Heartbleed |
| Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv | 288602 | 170366 | 11 | 170366 | 0 | 0 | BENIGN  /  Web Attack - Brute Force  /  Web Attack - Sql Injection  /  Web Attack - XSS |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv | 0 | 288602 | 4 | 288602 | 0 | 0 | BENIGN  /  Infiltration |
| Friday-WorkingHours-Morning.pcap_ISCX.csv | 0 | 191033 | 9 | 191033 | 0 | 0 | BENIGN  /  Bot |
| Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv | 0 | 286467 | 36 | 286467 | 0 | 0 | BENIGN  /  PortScan |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv | 0 | 225745 | 2 | 225745 | 0 | 0 | BENIGN  /  DDoS |

Jadwal publik CIC dapat memberi konteks eksperimen, tetapi tidak membuktikan seluruh interval/label per flow. Perlu memeriksa proses ekspor timestamp, versi CICFlowMeter, dan paket sumber untuk menyelesaikan asumsi pembulatan, jam, serta satuan/durasi.

## 5. Pengulangan signature dan flow

| signature_clean | TP | FP | UNRESOLVED | total |
| --- | --- | --- | --- | --- |
| suricata stream 3way handshake synack with wrong ack | 29 | 4 | 22 | 55 |
| suricata stream 3way handshake wrong seq wrong ack | 141 | 756 | 25 | 922 |
| suricata stream closewait fin out of window | 31 | 6353 | 69 | 6453 |
| suricata stream fin2 fin with wrong seq | 72 | 1 | 0 | 73 |
| suricata stream packet with invalid ack | 1838 | 291 | 722 | 2851 |
| suricata stream packet with invalid timestamp | 7403 | 726 | 881 | 9010 |
| suricata stream shutdown rst invalid ack | 1766 | 254 | 722 | 2742 |

Terdapat 7 signature campuran pada 19,665 alert resolved. Input teks identik tidak membawa informasi konteks untuk membedakan kedua label itu. Signature DOS prompt menyumbang 23,727 alert positif dari 2 flow. Banyak alert bukan berarti banyak insiden independen. Ketergantungan ini perlu dibahas bersama metrik berbobot sama per flow.

## 6. Sampel audit dan pemisahan dua jenis ketepatan

Dipilih 69 alert secara purposif. Baca [sampel audit](sampel_audit_labeling_v2.md); data mentah tersimpan di `data/processed/audit_evaluasi_v2_20261012/sampel_audit.jsonl`. Setiap sampel menyertakan alert EVE asli, kandidat GT, interval, alasan, SID/GID/revisi, pcap_cnt/tx_id jika tersedia, serta event konteks yang tersedia. Jumlah sampel tidak boleh dipakai menghitung estimasi akurasi label populasi karena desainnya bukan sampel acak representatif.

**Ketepatan pencocokan**: apakah tuple/waktu/konsensus diterapkan benar pada berkas yang ada. **Makna keamanan**: apakah kondisi rule benar terpenuhi dan apakah alert relevan terhadap serangan. Seluruh putusan keamanan sampel masih belum final tanpa pemeriksaan rule dan paket/stream. ID rule atau nomor paket hanya penunjuk bukti, bukan isinya.

Jenis event dalam EVE:

| day | event_type | count |
| --- | --- | --- |
| monday | dns | 787914 |
| monday | dcerpc | 626 |
| monday | smb | 3395 |
| monday | krb5 | 2963 |
| monday | alert | 12167 |
| monday | http | 54748 |
| monday | fileinfo | 57499 |
| monday | anomaly | 1255 |
| monday | flow | 342968 |
| monday | tls | 92405 |
| monday | ftp | 3206 |
| monday | ssh | 1052 |
| monday | ftp_data | 457 |
| monday | quic | 1510 |
| monday | stats | 18 |
| tuesday | alert | 5951 |
| tuesday | krb5 | 3002 |
| tuesday | dcerpc | 714 |
| tuesday | dns | 700403 |
| tuesday | http | 48492 |
| tuesday | fileinfo | 56016 |
| tuesday | flow | 294866 |
| tuesday | tls | 63875 |
| tuesday | anomaly | 1180 |
| tuesday | smb | 4564 |
| tuesday | ftp | 35387 |
| tuesday | ftp_data | 499 |
| tuesday | ssh | 4022 |
| tuesday | stats | 16 |
| wednesday | dns | 714068 |
| wednesday | smb | 3441 |
| wednesday | alert | 18031 |
| wednesday | krb5 | 2396 |
| wednesday | anomaly | 2113 |
| wednesday | dcerpc | 476 |
| wednesday | fileinfo | 225997 |
| wednesday | http | 220222 |
| wednesday | tls | 65952 |
| wednesday | ssh | 1060 |
| wednesday | ftp | 3907 |
| wednesday | ftp_data | 532 |
| wednesday | flow | 471056 |
| wednesday | stats | 24 |
| wednesday | quic | 12 |
| thursday | dns | 644728 |
| thursday | tls | 57085 |
| thursday | krb5 | 1915 |
| thursday | alert | 29594 |
| thursday | anomaly | 979 |
| thursday | dcerpc | 754 |
| thursday | smb | 4934 |
| thursday | fileinfo | 62884 |
| thursday | http | 56161 |
| thursday | ftp | 3801 |
| thursday | ftp_data | 505 |
| thursday | flow | 334424 |
| thursday | ssh | 1112 |
| thursday | stats | 14 |
| thursday | quic | 12 |
| friday | flow | 541846 |
| friday | dns | 707488 |
| friday | dcerpc | 897 |
| friday | smb | 4169 |
| friday | krb5 | 3418 |
| friday | alert | 8692 |
| friday | anomaly | 1280 |
| friday | fileinfo | 157965 |
| friday | http | 154027 |
| friday | tls | 55380 |
| friday | ftp | 3900 |
| friday | ftp_data | 501 |
| friday | ssh | 1061 |
| friday | stats | 58 |


## 7. Kebocoran data dan rancangan yang ditetapkan sebelum skor baru

| split_lama | train | test | flow_overlap | signature_overlap |
| --- | --- | --- | --- | --- |
| signature | 55583 | 13473 | 1842 | 0 |
| random | 55244 | 13812 | 3159 | 76 |

Split lama memisahkan signature atau baris, tetapi masih berbagi flow. Angka lama tetap disimpan sebagai hasil pilot dan tidak diklaim mengukur generalisasi ke flow baru. Normalisasi teks tidak mempelajari statistik corpus. TF-IDF dan lookup lama memang hanya fit train, tetapi itu tidak menghilangkan dependensi flow pada split tersebut.

Evaluasi baru menggunakan **StratifiedGroupKFold 5 fold, shuffle=True, random_state=42**, dengan kelompok hari + tuple dua arah. Kelompok ini lebih konservatif daripada flow_id: beberapa sesi Suricata dengan tuple sama pada hari sama tetap bersama, agar kandidat CSV yang sama juga tidak menyeberangi train/test. Setiap fold diuji untuk nol overlap flow, tuple, dan gt_refs. Signature boleh sama; pertanyaannya adalah klasifikasi koneksi lain pada korpus yang sama, bukan signature baru, hari baru, atau jaringan baru.

TF-IDF di-fit ulang hanya pada train setiap fold; unigram, token_pattern `(?u)\b\w+(?:[.-]\w+)*\b`, lowercase=False, min_df=1, max_df=1.0, smooth_idf=True, norm=l2. Lookup mayoritas signature dan fallback mayoritas global hanya dihitung dari train, seri memilih TP. Pembanding: selalu FP, selalu TP, mayoritas train, lookup. RF tetap memakai konfigurasi awal 100 pohon, gini, max_depth=None, min_samples_split=2, min_samples_leaf=1, max_features=sqrt, bootstrap=True, class_weight=None, seed=42. Tidak ada tuning, pemilihan threshold, atau pemilihan seed berdasarkan skor test. Label hanya dipakai untuk stratifikasi dan penilaian test, bukan belajar dari test.

Laporkan setiap fold, mean±SD (deskriptif, bukan confidence interval), dan prediksi out-of-fold/OOF yang menguji setiap baris tepat sekali. Utama: balanced accuracy, macro-F1, recall positif, FPR, jumlah negatif tersisih, dan jumlah positif ikut tersisih. Tambahkan bobot total satu per flow untuk menunjukkan dampak alert berulang. Flow belum tentu insiden independen. Analisis sensitivitas tanpa signature dominan memakai aturan yang sudah ditentukan dari audit, bukan dipilih setelah skor; laporkan terpisah tanpa mengubah sumber.

Generalisasi signature baru tetap pertanyaan terpisah. Split signature lama tidak cukup karena flow overlap; desain berikutnya perlu memisahkan komponen keterkaitan signature–flow atau mengeluarkan flow yang melintasi sisi train/test dan melaporkan data yang terbuang. Jika kelompok terlalu besar, hasil tidak boleh dipaksa seimbang dengan membocorkan flow. Evaluasi baru ini eksploratif pada dataset yang sudah pernah diperiksa, bukan holdout eksternal yang belum pernah disentuh.

## 8. Bukti yang belum tersedia dan tindakan berikutnya

Pencarian berkas pada repositori saat audit tidak menemukan PCAP/PCAPNG, snapshot `.rules`, `suricata.yaml`, `suricata.log`, atau `stats.log`. Dokumen konteks menyebut Suricata 7.0.3 dan replay single/-k none; itu catatan konfigurasi, belum bukti log replay. Tidak perlu mengunggah seluruh PCAP untuk memulai verifikasi sampel.

Yang diperlukan secara spesifik:

- Snapshot ruleset **yang dipakai saat replay**, termasuk stream-events/decode-events dan custom rules; cocokkan GID:SID:rev pada daftar sampel. Rule versi sekarang belum tentu sama.
- Potongan paket beserta konteks stream dua arah untuk tuple dan waktu pada sampel. Sertakan pemetaan file PCAP asal serta nomor frame asli yang dirujuk pcap_cnt; jangan menganggap penomoran bertahan setelah ekspor potongan. Untuk alert stateful, satu paket pemicu saja dapat tidak cukup.
- Pemetaan pasti lima EVE ke PCAP, terutama Tuesday-WorkingHours_2.pcap, perintah replay lengkap, versi/build Suricata, yaml, konfigurasi rules, suricata.log/stats.log.
- Asal delapan CSV, versi/prosedur CICFlowMeter dan ekspor timestamp/durasi untuk memastikan pemotongan waktu, AM/PM, dan zona waktu.
- Pemeriksaan pakar untuk kasus BENIGN+serangan, tuple rusak, signature campuran, dan signature DOS prompt; beri status belum dapat disimpulkan bila buktinya kurang.

## 9. Jejak perubahan dan cara menjalankan

Ditambahkan notebook 05, modul `src/audit_labeling_v2.py`, `src/evaluasi_flow.py`, `src/laporan_audit.py`, serta tes. Laporan/sampel adalah keluaran audit yang diminta, bukan manifest atau pemeriksaan hash. Dataset lama tidak ditulis ulang. Buka notebook 05 dari repo utama dan Run All untuk reproduksi; pembacaan EVE/GT besar memerlukan waktu. Keputusan perubahan label di masa depan harus memakai bukti kasus, versi keluaran baru, dan tabel perubahan, bukan target skor.

## 10. Referensi metode

- [EVE Suricata 7.0.3](https://docs.suricata.io/en/suricata-7.0.3/output/eve/eve-json-output.html): metadata flow/transaksi/rule/payload tergantung konfigurasi logging.
- [CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html): konteks sumber dataset; jadwal tidak menggantikan audit paket.
- [StratifiedGroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html): grup tidak boleh terpecah; stratifikasi dapat tidak seimbang bila grup besar.
- [Data leakage](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage): transformasi yang belajar dari data hanya fit train.

## Lampiran A. Seluruh distribusi signature

| signature_clean | TP | FP | UNRESOLVED | total |
| --- | --- | --- | --- | --- |
| et malware windows microsoft windows dos prompt command error not recognized | 23727 | 0 | 0 | 23727 |
| suricata stream packet with invalid timestamp | 7403 | 726 | 881 | 9010 |
| suricata stream closewait fin out of window | 31 | 6353 | 69 | 6453 |
| et ja3 hash - [abuse.ch] possible adware | 0 | 6083 | 5 | 6088 |
| suricata stream fin out of window | 0 | 4366 | 0 | 4366 |
| suricata stream packet with invalid ack | 1838 | 291 | 722 | 2851 |
| suricata kerberos 5 weak encryption parameters | 0 | 2827 | 0 | 2827 |
| suricata stream shutdown rst invalid ack | 1766 | 254 | 722 | 2742 |
| suricata applayer detect protocol only one direction | 0 | 796 | 993 | 1789 |
| et info gnu/linux apt user-agent outbound likely related to package management | 0 | 1542 | 0 | 1542 |
| suricata http unable to match response to request | 0 | 242 | 924 | 1166 |
| et info tls handshake failure | 0 | 1072 | 0 | 1072 |
| et dns query for .to tld | 0 | 944 | 0 | 944 |
| suricata stream 3way handshake wrong seq wrong ack | 141 | 756 | 25 | 922 |
| suricata stream reassembly overlap with different data | 0 | 743 | 0 | 743 |
| et info observed dns query to .biz tld | 0 | 714 | 0 | 714 |
| et info session traversal utilities for nat (stun binding request) | 0 | 708 | 0 | 708 |
| suricata stream excessive retransmissions | 0 | 701 | 0 | 701 |
| suricata udpv6 invalid checksum | 0 | 0 | 676 | 676 |
| et user_agents microsoft device metadata retrieval client user-agent | 0 | 620 | 0 | 620 |
| et dns query for .cc tld | 0 | 581 | 0 | 581 |
| et info http request to a *.tw domain | 0 | 568 | 0 | 568 |
| suricata icmpv4 unknown code | 0 | 0 | 322 | 322 |
| et info session traversal utilities for nat (stun binding response) | 0 | 229 | 0 | 229 |
| suricata applayer wrong direction first data | 0 | 222 | 2 | 224 |
| et info ntlmv1 session setup response - challenge | 0 | 196 | 0 | 196 |
| et info ntlm session setup request - negotiate | 0 | 196 | 0 | 196 |
| et info ntlm session setup request - auth | 0 | 196 | 0 | 196 |
| suricata smb malformed request dialects | 0 | 175 | 0 | 175 |
| et info external ip lookup domain (freegeiop .net in dns lookup) | 0 | 137 | 0 | 137 |
| et info external ip lookup domain (ipify .org) in dns lookup | 0 | 129 | 0 | 129 |
| suricata stream 3way handshake syn resend different seq on syn recv | 0 | 112 | 0 | 112 |
| et dns query to a *.pw domain - likely hostile | 0 | 108 | 0 | 108 |
| et scan possible nmap user-agent observed | 0 | 96 | 0 | 96 |
| et info observed rmm domain in dns lookup (pubnub .com) | 0 | 95 | 0 | 95 |
| et info observed discord domain in dns lookup (discordapp .com) | 0 | 74 | 0 | 74 |
| suricata stream fin2 fin with wrong seq | 72 | 1 | 0 | 73 |
| suricata stream fin2 invalid ack | 72 | 0 | 0 | 72 |
| et info abused hosting domain in dns lookup (azurewebsites .net) | 0 | 71 | 0 | 71 |
| et info suspicious domain (polyfill .io) in dns lookup | 0 | 69 | 0 | 69 |
| suricata stream timewait ack with wrong seq | 0 | 60 | 0 | 60 |
| et info session traversal utilities for nat (stun binding request on non-standard high port) | 0 | 56 | 0 | 56 |
| et info windows os submitting usb metadata to microsoft | 0 | 55 | 0 | 55 |
| suricata stream 3way handshake synack with wrong ack | 29 | 4 | 22 | 55 |
| suricata applayer mismatch protocol both directions | 0 | 55 | 0 | 55 |
| et info observed telegram domain in dns lookup (telegram .me) | 0 | 49 | 0 | 49 |
| et info anonymous file sharing service domain in dns lookup (filemail .com) | 0 | 48 | 0 | 48 |
| suricata http gzip decompression failed | 0 | 46 | 0 | 46 |
| suricata http invalid response chunk len | 0 | 39 | 0 | 39 |
| et info suspicious domain (polyfill .io) in tls sni | 0 | 37 | 0 | 37 |
| et dns query for .su tld (soviet union) often malware related | 0 | 36 | 0 | 36 |
| et info session traversal utilities for nat (stun binding request on non-standard low port) | 0 | 36 | 0 | 36 |
| et info observed discord domain (discordapp .com in tls sni) | 0 | 34 | 0 | 34 |
| et info external ip address lookup domain (ipify .org) in tls sni | 0 | 31 | 0 | 31 |
| et info tencent cloud storage domain in dns lookup (myqcloud .com) | 0 | 31 | 0 | 31 |
| et info possible ip check api.ipify.org | 0 | 31 | 0 | 31 |
| suricata stream established packet out of window | 0 | 30 | 0 | 30 |
| et info dns query for xxx adult site top level domain | 0 | 28 | 0 | 28 |
| suricata smb file overlap | 0 | 26 | 0 | 26 |
| suricata stream established invalid ack | 0 | 26 | 0 | 26 |
| et info vulnerable java version 1.8.x detected | 0 | 26 | 0 | 26 |
| et info java - classid | 0 | 16 | 1 | 17 |
| suricata http invalid range header value | 0 | 16 | 0 | 16 |
| et info dropbox.com offsite file backup in use | 0 | 15 | 0 | 15 |
| et info pastebin-like service domain in dns lookup (jsfiddle .net) | 0 | 15 | 0 | 15 |
| suricata frag ipv4 fragmentation overlap | 0 | 0 | 14 | 14 |
| suricata stream fin invalid ack | 0 | 11 | 0 | 11 |
| et info observed telegram domain in dns lookup (t .me) | 0 | 10 | 0 | 10 |
| et info self signed ssl certificate (someorganizationalunit) | 0 | 8 | 0 | 8 |
| et drop spamhaus drop listed traffic inbound group 66 | 0 | 7 | 0 | 7 |
| suricata stream established synack resend | 0 | 7 | 0 | 7 |
| suricata http request abnormal content-encoding header | 0 | 7 | 0 | 7 |
| et info observed rmm domain in tls sni (pubnub .com) | 0 | 7 | 0 | 7 |
| et info openssl demo ca - internet widgits pty (o) | 0 | 6 | 0 | 6 |
| et info dropbox user content domain (dl .dropboxusercontent .com in tls sni) | 0 | 5 | 0 | 5 |
| et hunting [tw] likely javascript-obfuscator usage observed m1 | 0 | 5 | 0 | 5 |
| et malware win32/suspected reverse shell connection | 5 | 0 | 0 | 5 |
| gpl exploit microsoft cmd.exe banner | 5 | 0 | 0 | 5 |
| et info pe exe or dll windows file download http | 0 | 3 | 1 | 4 |
| et info http request to a *.asia domain | 0 | 4 | 0 | 4 |
| et scan behavioral unusual port 135 traffic potential scan or infection | 0 | 4 | 0 | 4 |
| et hunting javascript mobile device check | 0 | 4 | 0 | 4 |
| suricata http too many warnings | 0 | 3 | 0 | 3 |
| et malware windows dir microsoft windows dos prompt command exit outbound | 3 | 0 | 0 | 3 |
| et dns query to a *.top domain - likely hostile | 0 | 2 | 0 | 2 |
| suricata tls invalid encrypted heartbeat encountered, possible exploit attempt (heartbleed) | 2 | 0 | 0 | 2 |
| suricata stream 3way handshake right seq wrong ack evasion | 0 | 2 | 0 | 2 |
| suricata stream bad window update | 0 | 2 | 0 | 2 |
| et scan behavioral unusual port 1434 traffic potential scan or infection | 2 | 0 | 0 | 2 |
| et scan behavioral unusual port 1433 traffic potential scan or infection | 2 | 0 | 0 | 2 |
| et phishing possible phishing redirect dec 13 2016 | 0 | 2 | 0 | 2 |
| et info observed iesnare/iovation tracking activity | 0 | 2 | 0 | 2 |
| suricata tls invalid record type | 0 | 2 | 0 | 2 |
| suricata http file name too long | 0 | 2 | 0 | 2 |
| et info observed ua-cpu header | 0 | 1 | 0 | 1 |
| et info packed executable download | 0 | 1 | 0 | 1 |
| et info exe - served inline http | 0 | 1 | 0 | 1 |
| et exploit possible openssl heartbleed large heartbeat response (client init vuln server) | 1 | 0 | 0 | 1 |
| et exploit possible openssl heartbleed large heartbeat response (server init vuln client) | 1 | 0 | 0 | 1 |
| et info http request to a *.top domain | 0 | 1 | 0 | 1 |
| et info python-urllib/ suspicious user agent | 0 | 1 | 0 | 1 |
| suricata http request unrecognized authorization method | 0 | 1 | 0 | 1 |
| suricata http host header invalid | 0 | 1 | 0 | 1 |
| suricata http invalid response field folding | 0 | 1 | 0 | 1 |
| suricata http response field missing colon | 0 | 1 | 0 | 1 |
| suricata stream established synack resend with different seq | 0 | 1 | 0 | 1 |
| suricata tls certificate invalid length | 0 | 1 | 0 | 1 |
| suricata tls invalid certificate | 0 | 1 | 0 | 1 |

## 11. Hasil evaluasi awal konfigurasi tetap

| scenario | fold | train_n | test_n | train_TP | test_TP | test_FP | train_connections | test_connections | test_flows | flow_overlap | tuple_overlap | gt_overlap | signature_overlap | lookup_coverage | majority_train | vocabulary_size | zero_test_vectors |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lengkap | 1 | 53894 | 15162 | 26728 | 8372 | 6790 | 21774 | 4818 | 4913 | 0 | 0 | 0 | 69 | 0.9996 | FP | 279 | 0 |
| lengkap | 2 | 58473 | 10583 | 31310 | 3790 | 6793 | 20939 | 5653 | 5820 | 0 | 0 | 0 | 77 | 0.99991 | TP | 284 | 0 |
| lengkap | 3 | 46906 | 22150 | 19740 | 15360 | 6790 | 21774 | 4818 | 4891 | 0 | 0 | 0 | 72 | 0.99982 | FP | 282 | 0 |
| lengkap | 4 | 58477 | 10579 | 31312 | 3788 | 6791 | 20932 | 5660 | 5809 | 0 | 0 | 0 | 80 | 0.99972 | TP | 283 | 0 |
| lengkap | 5 | 58474 | 10582 | 31310 | 3790 | 6792 | 20949 | 5643 | 5809 | 0 | 0 | 0 | 75 | 0.99924 | TP | 272 | 0 |
| tanpa_dominan | 1 | 36261 | 9068 | 9098 | 2275 | 6793 | 21275 | 5317 | 5438 | 0 | 0 | 0 | 75 | 0.99956 | FP | 277 | 0 |
| tanpa_dominan | 2 | 36264 | 9065 | 9099 | 2274 | 6791 | 21268 | 5324 | 5444 | 0 | 0 | 0 | 77 | 0.99901 | FP | 268 | 0 |
| tanpa_dominan | 3 | 36261 | 9068 | 9097 | 2276 | 6792 | 21285 | 5307 | 5447 | 0 | 0 | 0 | 70 | 0.99835 | FP | 265 | 0 |
| tanpa_dominan | 4 | 36265 | 9064 | 9099 | 2274 | 6790 | 21271 | 5321 | 5455 | 0 | 0 | 0 | 74 | 0.99978 | FP | 279 | 0 |
| tanpa_dominan | 5 | 36265 | 9064 | 9099 | 2274 | 6790 | 21269 | 5323 | 5458 | 0 | 0 | 0 | 69 | 0.99978 | FP | 283 | 0 |


### Hasil gabungan OOF

| scenario | model | n | accuracy | balanced_accuracy | macro_f1 | precision_TP | recall_TP | fpr |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lengkap | always_FP | 69056 | 0.49172 | 0.5 | 0.32963 | 0.0 | 0.0 | 0.0 |
| lengkap | always_TP | 69056 | 0.50828 | 0.5 | 0.33699 | 0.50828 | 1.0 | 1.0 |
| lengkap | majority_train | 69056 | 0.36127 | 0.3619 | 0.36062 | 0.35811 | 0.32387 | 0.60007 |
| lengkap | lookup | 69056 | 0.97894 | 0.97867 | 0.97892 | 0.9646 | 0.9951 | 0.03775 |
| lengkap | random_forest | 69056 | 0.97894 | 0.97868 | 0.97892 | 0.96475 | 0.99493 | 0.03758 |
| tanpa_dominan | always_FP | 45329 | 0.7491 | 0.5 | 0.42828 | 0.0 | 0.0 | 0.0 |
| tanpa_dominan | always_TP | 45329 | 0.2509 | 0.5 | 0.20057 | 0.2509 | 1.0 | 1.0 |
| tanpa_dominan | majority_train | 45329 | 0.7491 | 0.5 | 0.42828 | 0.0 | 0.0 | 0.0 |
| tanpa_dominan | lookup | 45329 | 0.96797 | 0.97347 | 0.95869 | 0.8977 | 0.98452 | 0.03758 |
| tanpa_dominan | random_forest | 45329 | 0.96797 | 0.97347 | 0.95869 | 0.8977 | 0.98452 | 0.03758 |


### Rata-rata dan simpangan baku antar fold

| scenario | model | balanced_accuracy_mean | balanced_accuracy_std | macro_f1_mean | macro_f1_std | recall_TP_mean | recall_TP_std | fpr_mean | fpr_std | negative_reduction_mean | negative_reduction_std | positive_loss_mean | positive_loss_std |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lengkap | always_FP | 0.5 | 0.0 | 0.34335 | 0.07031 | 0.0 | 0.0 | 0.0 | 0.0 | 1.0 | 0.0 | 1.0 | 0.0 |
| lengkap | always_TP | 0.5 | 0.0 | 0.31126 | 0.06786 | 1.0 | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| lengkap | lookup | 0.97658 | 0.00562 | 0.97444 | 0.01051 | 0.99092 | 0.0084 | 0.03775 | 0.00417 | 0.96225 | 0.00417 | 0.00908 | 0.0084 |
| lengkap | majority_train | 0.5 | 0.0 | 0.267 | 0.02679 | 0.6 | 0.54772 | 0.6 | 0.54772 | 0.4 | 0.54772 | 0.4 | 0.54772 |
| lengkap | random_forest | 0.97651 | 0.00566 | 0.97443 | 0.0105 | 0.99061 | 0.00861 | 0.03758 | 0.00401 | 0.96242 | 0.00401 | 0.00939 | 0.00861 |
| tanpa_dominan | always_FP | 0.5 | 0.0 | 0.42828 | 2e-05 | 0.0 | 0.0 | 0.0 | 0.0 | 1.0 | 0.0 | 1.0 | 0.0 |
| tanpa_dominan | always_TP | 0.5 | 0.0 | 0.20057 | 3e-05 | 1.0 | 0.0 | 1.0 | 0.0 | 0.0 | 0.0 | 0.0 | 0.0 |
| tanpa_dominan | lookup | 0.97347 | 0.00373 | 0.95872 | 0.00651 | 0.98452 | 0.00157 | 0.03758 | 0.00678 | 0.96242 | 0.00678 | 0.01548 | 0.00157 |
| tanpa_dominan | majority_train | 0.5 | 0.0 | 0.42828 | 2e-05 | 0.0 | 0.0 | 0.0 | 0.0 | 1.0 | 0.0 | 1.0 | 0.0 |
| tanpa_dominan | random_forest | 0.97347 | 0.00373 | 0.95872 | 0.00651 | 0.98452 | 0.00157 | 0.03758 | 0.00678 | 0.96242 | 0.00678 | 0.01548 | 0.00157 |


SD di atas bukan ketidakpastian populasi atau interval kepercayaan. Komposisi fold sangat dipengaruhi grup besar. OOF menggabungkan prediksi lima model berbeda, bukan hasil satu model deploy.

### Simulasi triase pada label operasional

| scenario | model | n_positive | n_negative | negative_removed | positive_removed | negative_reduction | positive_loss | total_reduction |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| lengkap | always_FP | 35100 | 33956 | 33956 | 35100 | 1.0 | 1.0 | 1.0 |
| lengkap | always_TP | 35100 | 33956 | 0 | 0 | 0.0 | 0.0 | 0.0 |
| lengkap | majority_train | 35100 | 33956 | 13580 | 23732 | 0.39993 | 0.67613 | 0.54032 |
| lengkap | lookup | 35100 | 33956 | 32674 | 172 | 0.96225 | 0.0049 | 0.47564 |
| lengkap | random_forest | 35100 | 33956 | 32680 | 178 | 0.96242 | 0.00507 | 0.47582 |
| tanpa_dominan | always_FP | 11373 | 33956 | 33956 | 11373 | 1.0 | 1.0 | 1.0 |
| tanpa_dominan | always_TP | 11373 | 33956 | 0 | 0 | 0.0 | 0.0 | 0.0 |
| tanpa_dominan | majority_train | 11373 | 33956 | 33956 | 11373 | 1.0 | 1.0 | 1.0 |
| tanpa_dominan | lookup | 11373 | 33956 | 32680 | 176 | 0.96242 | 0.01548 | 0.72483 |
| tanpa_dominan | random_forest | 11373 | 33956 | 32680 | 176 | 0.96242 | 0.01548 | 0.72483 |

Negatif tersisih = aktual FP yang diprediksi FP. Pengurangan negatif = negatif tersisih / seluruh aktual FP test. Positif ikut tersisih = aktual TP yang diprediksi FP; positive_loss = jumlah itu / seluruh aktual TP test = 1−recall TP. FPR = aktual FP yang diprediksi TP / seluruh aktual FP, sehingga bukan metrik keselamatan yang cukup jika berdiri sendiri. Total reduction memakai denominator resolved test, bukan seluruh alert. Tidak ada alert benar-benar dihapus.

### Pemeriksaan dampak pengulangan flow

| scenario | model | balanced_accuracy_flow_weighted | macro_f1_flow_weighted | positive_flows | positive_flows_all_removed | positive_flows_any_removed |
| --- | --- | --- | --- | --- | --- | --- |
| lengkap | always_FP | 0.5 | 0.47345 | 2747 | 2747 | 2747 |
| lengkap | always_TP | 0.5 | 0.0916 | 2747 | 0 | 0 |
| lengkap | majority_train | 0.69972 | 0.42177 | 2747 | 2 | 2 |
| lengkap | lookup | 0.96203 | 0.95077 | 2747 | 172 | 172 |
| lengkap | random_forest | 0.96158 | 0.95088 | 2747 | 175 | 175 |
| tanpa_dominan | always_FP | 0.5 | 0.47345 | 2747 | 2747 | 2747 |
| tanpa_dominan | always_TP | 0.5 | 0.0916 | 2747 | 0 | 0 |
| tanpa_dominan | majority_train | 0.5 | 0.47345 | 2747 | 2747 | 2747 |
| tanpa_dominan | lookup | 0.96194 | 0.9511 | 2747 | 173 | 173 |
| tanpa_dominan | random_forest | 0.96194 | 0.9511 | 2747 | 173 | 173 |

Bobot setiap alert = 1/jumlah alert dalam flow pada test; total bobot satu per flow. Ini pemeriksaan sensitivitas bobot, bukan bukti flow saling independen dan bukan pelatihan ulang dengan bobot. Positive_flows_all_removed berarti semua alert positif dalam flow tersebut tersisih, bukan seluruh insiden pasti tidak terdeteksi.

### Jika UNRESOLVED tetap diteruskan untuk pemeriksaan

| model | total_removed | reduction_all_alerts_if_unresolved_retained |
| --- | --- | --- |
| always_FP | 69056 | 0.92774 |
| always_TP | 0 | 0.0 |
| majority_train | 37312 | 0.50127 |
| lookup | 32846 | 0.44127 |
| random_forest | 32858 | 0.44143 |

Denominator seluruh korpus termasuk unresolved. Ini simulasi akuntansi OOF pada dataset ini; belum merupakan kebijakan triase untuk data baru atau penghematan waktu analis yang terukur.

**lengkap:** RF menyisihkan 32,680 negatif dan 178 positif (recall TP 99.49%); lookup menyisihkan 32,674 negatif dan 172 positif. Selisih balanced accuracy RF−lookup = +0.00000. Nilai ini harus dibaca bersama kehilangan positif, bukan akurasi saja.

**tanpa_dominan:** RF menyisihkan 32,680 negatif dan 176 positif (recall TP 98.45%); lookup menyisihkan 32,680 negatif dan 176 positif. Selisih balanced accuracy RF−lookup = +0.00000. Nilai ini harus dibaca bersama kehilangan positif, bukan akurasi saja.


### Di mana RF dan lookup berbeda?

| signature_clean | label | lookup | random_forest | n |
| --- | --- | --- | --- | --- |
| et exploit possible openssl heartbleed large heartbeat response (client init vuln server) | TP | TP | FP | 1 |
| et exploit possible openssl heartbleed large heartbeat response (server init vuln client) | TP | TP | FP | 1 |
| et info exe - served inline http | FP | TP | FP | 1 |
| et info http request to a *.top domain | FP | TP | FP | 1 |
| et info observed ua-cpu header | FP | TP | FP | 1 |
| et info packed executable download | FP | TP | FP | 1 |
| et scan behavioral unusual port 1434 traffic potential scan or infection | TP | TP | FP | 2 |
| suricata http host header invalid | FP | TP | FP | 1 |
| suricata http request unrecognized authorization method | FP | TP | FP | 1 |
| suricata tls invalid encrypted heartbeat encountered, possible exploit attempt (heartbleed) | TP | TP | FP | 2 |

Pada skenario lengkap terdapat enam negatif tambahan yang disisihkan RF, disertai enam positif tambahan yang tersisih. Sebagian perbedaan positif terjadi pada signature Heartbleed yang jarang. Selisih accuracy agregat nol dapat menyembunyikan pertukaran jenis kesalahan ini. Pada sensitivitas tanpa signature dominan, seluruh prediksi RF dan lookup identik.

Pada data lengkap, 175/2.747 flow positif seluruh alert positifnya tersisih oleh RF (6,37%), dibanding kehilangan 178/35.100 alert positif (0,51%). Karena itu persentase alert saja tidak cukup. Dua flow DOS prompt masih mempunyai beberapa alert signature lain; mengeluarkan signature dominan tidak berarti mengeluarkan kedua flow tersebut seluruhnya.

Mayoritas-train mempunyai balanced accuracy 0,5 pada setiap fold, tetapi pooled OOF dapat di bawah 0,5 karena kelas fallback berubah menurut komposisi train setiap fold. Mean fold dan pooled OOF memakai pembobotan berbeda; keduanya bukan angka yang harus sama.


Data sensitivitas tanpa signature dominan merupakan populasi berbeda; jangan membandingkan skor seolah memakai test yang sama. Penghapusan hanya untuk eksperimen tambahan di memori, sumber tetap utuh. Tidak ada kesimpulan keunggulan statistik RF dari selisih kecil, dan belum ada bukti cukup untuk menekan alert produksi.

Artefak: `folds.csv`, `metrics.csv`, dan `oof_predictions.csv` di `data/processed/audit_evaluasi_v2_20261012/`. Prediksi menyimpan fold, alert_id, flow_group, kelompok koneksi, label, coverage lookup, dan hasil semua pembanding. Metrik tiap fold serta OOF dapat diperiksa kembali dari prediksi. Model lama tetap utuh; model CV tidak dijadikan model deployment.

## 12. Temuan tambahan: asal replay Jumat perlu dibenahi sebelum kesimpulan akhir

Pemeriksaan statistik EVE menemukan **dua rangkaian replay Jumat**. Uptime dan counter paket kembali turun, waktu `last_reload` berubah, dan timestamp paket yang sama muncul kembali. Counter akhir pertama 863 alert (3.192.065 paket); kedua 7.829 alert (9.997.874 paket). Jumlahnya tepat 8.692 alert CSV Jumat. Batas rangkaian yang diinferensikan berada setelah baris EVE Jumat 71.996; asal perintah dan file PCAP masih perlu dikonfirmasi dari log replay.

| day | inferred_run | eve_line | stats_timestamp | uptime | decoder_packets | detect_alerts | alert_queue_overflow | reassembly_gap | stream_depth_reached | rules_loaded | rules_failed | last_reload |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| monday | 1 | 1362183 | 2026-10-03T16:22:01.873284+0700 | 163 | 11709971 | 12167 | 0 | 1830 | 302 | 52468 | 0 | 2026-10-03T16:19:42.987545+0700 |
| tuesday | 1 | 1218987 | 2026-10-03T16:26:28.698275+0700 | 152 | 11551954 | 5951 | 0 | 1498 | 263 | 52468 | 0 | 2026-10-03T16:24:21.633990+0700 |
| wednesday | 1 | 1729287 | 2026-10-03T16:31:31.878644+0700 | 214 | 13788878 | 18031 | 0 | 2069 | 280 | 52468 | 0 | 2026-10-03T16:28:22.096579+0700 |
| thursday | 1 | 1198902 | 2026-10-03T16:34:47.565161+0700 | 131 | 9322025 | 29594 | 0 | 2406 | 322 | 52468 | 0 | 2026-10-03T16:33:01.069407+0700 |
| friday | 1 | 71996 | 2026-09-10T11:50:19.251087+0700 | 318 | 3192065 | 863 | 0 | 369 | 31 | 52468 | 0 | 2026-09-10T11:45:26.226888+0700 |
| friday | 2 | 1640682 | 2026-09-10T19:58:51.936851+0700 | 189 | 9997874 | 7829 | 0 | 2008 | 303 | 52468 | 0 | 2026-09-10T19:56:08.746976+0700 |

Ditemukan **857 pasangan satu-ke-satu** yang sama pada timestamp, SID, teks signature, tuple/protokol, dan pcap_cnt antara kedua rangkaian Jumat, tetapi flow_id berbeda. Penjodohan memakai nomor kemunculan agar alert berulang dengan identitas sama tidak menghasilkan perkalian pasangan. Ini bukti pengulangan metadata alert, belum perbandingan bytes paket. Sebanyak 835 pasangan berlabel FP dan 22 pasangan UNRESOLVED; label pasangan sama.

| alert_id_first | alert_id_later | signature | label_first | flow_group_first | flow_group_later |
| --- | --- | --- | --- | --- | --- |
| friday:26 | friday:72022 | SURICATA STREAM CLOSEWAIT FIN out of window | FP | friday:972645287157479 | friday:972645069322932 |
| friday:37 | friday:72033 | SURICATA STREAM CLOSEWAIT FIN out of window | FP | friday:948086622024585 | friday:948086466227456 |
| friday:113 | friday:72109 | SURICATA STREAM FIN out of window | FP | friday:20552346442029 | friday:20553513230724 |
| friday:114 | friday:72110 | SURICATA STREAM FIN out of window | FP | friday:20552346442029 | friday:20553513230724 |
| friday:126 | friday:72122 | SURICATA STREAM FIN out of window | FP | friday:259263581949084 | friday:259265449796403 |
| friday:127 | friday:72123 | SURICATA STREAM FIN out of window | FP | friday:259263581949084 | friday:259265449796403 |
| friday:191 | friday:72187 | SURICATA STREAM FIN out of window | FP | friday:614545865468821 | friday:614549643501236 |
| friday:192 | friday:72188 | SURICATA STREAM FIN out of window | FP | friday:614545865468821 | friday:614549643501236 |

**Dampak:** day:flow_id saja tidak cukup melindungi dari pengulangan lintas replay dengan ID flow berbeda. Kelompok hari+tuple yang dipakai evaluasi ini menempatkan seluruh 835 pasangan resolved pada fold sama: **0 pasangan melintasi fold**. Jadi pengulangan yang teridentifikasi tidak bocor pada split baru, tetapi tetap membobot ulang distribusi alert negatif dan jumlah flow. Nilai per-alert maupun per-flow karenanya masih bersifat sementara pada korpus yang tercampur.

Counter akhir menunjukkan rules_loaded sama (52.468) dan rules_failed/alert_queue_overflow nol pada snapshot itu. Kesamaan jumlah rule tidak membuktikan snapshot rule sama. Reassembly_gap dan stream_depth_reached juga tidak nol; jangan menganggap seluruh payload pasti diperiksa lengkap. Counter yang nol bukan jaminan tidak ada kehilangan di PCAP asal. Timestamp stats adalah waktu replay tahun 2026; timestamp alert adalah waktu paket tahun 2017. Keduanya tidak boleh dicampur untuk labeling.

**Tindakan berikutnya yang spesifik:** konfirmasi apakah output replay pertama ditambahkan ke file Jumat yang sama. Sediakan log kedua replay, perintahnya, snapshot rule/config, dan identitas PCAP. Jika confirmed, buat keluaran replay baru dalam direktori kosong atau turunkan dataset versi baru yang memilih sesi tervalidasi, dengan tabel baris yang dikeluarkan dan alasannya. Jangan menghapus 857 pasangan atau 863 alert awal secara otomatis: ada enam alert awal tanpa pasangan dan pencatatan berulang dalam sesi yang juga perlu dipahami. Audit ini menyimpan semua label dan hasil pilot, tanpa memilih pembersihan berdasarkan skor.

### Bukti sampel yang benar-benar tersedia

| bukti | sampel_memiliki |
| --- | --- |
| pcap_cnt | 68 |
| tx_id | 13 |
| HTTP tertanam | 10 |
| packet | 0 |
| payload | 0 |

Ada 69 sampel (35 FP, 24 TP, 10 UNRESOLVED). Sebanyak 112 referensi kandidat/flow terdekat diperiksa ulang dari field mentah dengan datetime standar, terpisah dari parser/classifier v2; semua relasi tuple/interval yang diperiksa sesuai. Pada 6 sampel tidak ada kandidat valid untuk uji interval terpisah. Ini belum memvalidasi konvensi timestamp dengan PCAP. Tidak ada rule mentah atau packet/payload bytes pada sampel. Tujuh sampel memiliki event konteks dengan tx_id sama; informasi HTTP/flow membantu penelusuran tetapi bukan pembuktian keamanan final. Seluruh 69 putusan keamanan tetap belum dapat disimpulkan.

### Keterwakilan serangan

| day | attack_type | alert_positif |
| --- | --- | --- |
| friday | Bot | 31 |
| friday | DDoS | 808 |
| friday | PortScan | 4 |
| thursday | Infiltration | 23740 |
| wednesday | DoS GoldenEye | 717 |
| wednesday | DoS Hulk | 9795 |
| wednesday | DoS Slowhttptest | 1 |
| wednesday | Heartbleed | 4 |

Tidak ada TP Selasa pada hasil v2, walaupun CSV memuat FTP/SSH-Patator. Tidak ada TP Web Attack atau DoS slowloris pada subset ini. Hal tersebut tidak membuktikan Suricata gagal mendeteksi seluruh serangan itu; bisa dipengaruhi rule, kecocokan sumber replay, dan keputusan unresolved. Evaluasi ini tidak mengukur recall serangan pada seluruh PCAP.

### Cara membaca kode tanpa menganggap audit sebagai metode ML

- `audit_matching`: baca ulang sumber, bandingkan keputusan dan isi subset.
- `select_samples` dan `collect_source_evidence`: pilih kasus penting dan salin bukti asal.
- `verify_sample_sources`: hitung ulang relasi tuple/waktu sampel dengan parser terpisah.
- `audit_replay`: baca counter stats, deteksi reset, dan cari pengulangan metadata lintas replay.
- `connection_groups`: satukan sesi dengan tuple/hari sama untuk split.
- `evaluate_flow_cv`: fit TF-IDF, lookup, dan RF hanya di train per fold.
- `triage_metrics`: hitung manfaat dan kehilangan positif secara bersamaan.
- `laporan_audit.py`: hanya format tabel dan narasi; bukan algoritma penelitian.

Artefak tambahan `replay_stats.csv` dan `repeated_alert_pairs.csv` adalah bukti temuan ini, bukan manifest. Penghitungan ulang label lulus; **validasi asal korpus Jumat dan validasi keamanan belum selesai**. Hasil evaluasi yang sudah diperoleh dipertahankan sebagai hasil awal, bukan evaluasi final untuk klaim pengurangan false positive keamanan.

## 13. Verifikasi akhir

20 tes perilaku lulus. Sembilan cell kode notebook memiliki hasil eksekusi tanpa output error; struktur notebook dan sintaks cell valid. Seluruh metrik OOF dihitung ulang dari prediksi tersimpan dan cocok. Tidak ada hasil ini yang menggantikan validasi paket/rule atau menyelesaikan asal replay Jumat.
