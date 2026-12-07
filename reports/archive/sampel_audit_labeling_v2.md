> **Catatan perpindahan 19 Oktober 2026:** dokumen ini merekam tahap terdahulu. Arsitektur aktif dan lokasi baru dijelaskan pada README serta reports/restrukturisasi_opsi3.md. Nama/path lama di dalam isi merupakan jejak historis.

# Sampel audit labeling v2

12 Oktober 2026. Sampel purposif, bukan estimasi akurasi populasi. JSON EVE lengkap dan baris CSV sumber ada di `data/processed/audit_evaluasi_v2_20261012/sampel_audit.jsonl`. Referensi CSV adalah nomor record + header; bila CSV mempunyai record multiline atau baris fisik kosong yang dilewati parser, jangan langsung menganggapnya nomor baris editor.

## 1. monday:31 — FP

Alasan pemilihan: hari=monday, status=FP; alasan=flow_consensus; signature campuran, contoh FP; status=FP, kualitas=timestamp_tolerance

Alert asal: `data/eve_json/eve_monday.json`, baris **31**. Waktu `2017-07-03T18:56:38.109120+0700` = `2017-07-03 11:56:38.109120+00:00` UTC.

Signature: **SURICATA STREAM CLOSEWAIT FIN out of window**. Tuple `192.168.10.9:1034 ↔ 192.168.10.3:88` (TCP). Flow `monday:1873582848464681`, mulai `2017-07-03T18:56:38.108547+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 3, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210016:2`. pcap_cnt=`244`, tx_id=`tidak tersedia`, app_proto=`krb5`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:13 | BENIGN | 2017-07-03 11:56:38+00:00 | 2017-07-03 11:56:39.000524+00:00 | 2017-07-03 11:56:39+00:00 | 2017-07-03 11:56:38.000524+00:00 | 0.10912 | 0.891404 |
| Monday-WorkingHours.pcap_ISCX.csv:14 | BENIGN | 2017-07-03 11:56:38+00:00 | 2017-07-03 11:56:39.000006+00:00 | 2017-07-03 11:56:39+00:00 | 2017-07-03 11:56:38.000006+00:00 | 0.10912 | 0.890886 |
| Monday-WorkingHours.pcap_ISCX.csv:427020 | BENIGN | 2017-07-03 11:56:38+00:00 | 2017-07-03 11:56:39.000002+00:00 | 2017-07-03 11:56:39+00:00 | 2017-07-03 11:56:38.000002+00:00 | 0.10912 | 0.890882 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:13 | 192.168.10.9 | 1034 | 192.168.10.3 | 88 | 6 | 03/07/2017 08:56:38 | 524 | BENIGN | 13 | True |
| Monday-WorkingHours.pcap_ISCX.csv:14 | 192.168.10.3 | 88 | 192.168.10.9 | 1034 | 6 | 03/07/2017 08:56:38 | 6 | BENIGN | 14 | True |
| Monday-WorkingHours.pcap_ISCX.csv:427020 | 192.168.10.3 | 88 | 192.168.10.9 | 1034 | 6 | 03/07/2017 08:56:38 | 2 | BENIGN | 427020 | True |


**Konteks EVE**

Jumlah event pada flow: `{"krb5": 2, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 29 | krb5 | 2017-07-03T18:56:38.108978+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 30 | krb5 | 2017-07-03T18:56:38.109071+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 24935 | flow | 2017-07-03T19:14:19.919995+0700 | tidak tersedia | False | {"start": "2017-07-03T18:56:38.108547+0700", "end": "2017-07-03T18:56:38.109302+0700", "state": "closed", "pkts_toserver": 8, "pkts_toclient": 8} |


**Putusan pencocokan:** 3 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 2. monday:341 — UNRESOLVED

Alasan pemilihan: hari=monday, status=UNRESOLVED; alasan=tuple_not_in_ground_truth

Alert asal: `data/eve_json/eve_monday.json`, baris **341**. Waktu `2017-07-03T18:57:27.004205+0700` = `2017-07-03 11:57:27.004205+00:00` UTC.

Signature: **SURICATA FRAG IPv4 Fragmentation overlap**. Tuple `192.168.10.12:0 ↔ 192.168.10.3:0` (UDP). Flow `monday:341`, mulai ``.

Keputusan tersimpan **UNRESOLVED**, alasan `tuple_not_in_ground_truth`, kualitas `none`, kandidat 0, label kandidat `tidak ada`. Tuple invalid: False.

Penjelasan keputusan: Tidak ditemukan pasangan tuple yang valid di GT untuk hari ini. Tidak ada dasar menetapkan serangan atau BENIGN.

Referensi rule GID:SID:rev = `1:2200070:2`. pcap_cnt=`2765`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

Tidak tersedia/tidak ada.


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

Tidak ada baris yang dapat dirujuk untuk tuple ini.


**Konteks EVE**

Jumlah event pada flow: `{}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

Tidak ada event konteks yang tersedia.


**Putusan pencocokan:** Keputusan abstain konsisten dengan pembacaan ulang sumber; tidak ada kandidat valid untuk verifikasi interval secara terpisah. Ketiadaan pasangan bukan bukti trafik BENIGN.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 3. monday:82574 — UNRESOLVED

Alasan pemilihan: alasan=invalid_ground_truth_for_tuple

Alert asal: `data/eve_json/eve_monday.json`, baris **82574**. Waktu `2017-07-03T19:30:27.224736+0700` = `2017-07-03 12:30:27.224736+00:00` UTC.

Signature: **SURICATA STREAM CLOSEWAIT FIN out of window**. Tuple `162.208.20.178:443 ↔ 192.168.10.5:50303` (TCP). Flow `monday:842185926063276`, mulai `2017-07-03T19:30:26.851446+0700`.

Keputusan tersimpan **UNRESOLVED**, alasan `invalid_ground_truth_for_tuple`, kualitas `none`, kandidat 0, label kandidat `tidak ada`. Tuple invalid: True.

Penjelasan keputusan: Ada baris GT rusak pada tuple ini. Walaupun kandidat valid mungkin tersedia, kebijakan v2 mengarantina tuple sepanjang hari agar kandidat rusak tidak diabaikan secara sepihak.

Referensi rule GID:SID:rev = `1:2210016:2`. pcap_cnt=`2639132`, tx_id=`tidak tersedia`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:13822 | BENIGN | 2017-07-03 12:30:26+00:00 | 2017-07-03 12:30:27.286906+00:00 | 2017-07-03 12:30:27+00:00 | 2017-07-03 12:30:26.286906+00:00 | 1.224736 | 0.06217 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:13822 | 192.168.10.5 | 50303 | 162.208.20.178 | 443 | 6 | 03/07/2017 09:30:26 | 286906 | BENIGN | 13822 | True |
| Monday-WorkingHours.pcap_ISCX.csv:13825 | 192.168.10.5 | 50303 | 162.208.20.178 | 443 | 6 | 03/07/2017 09:30:27 | -1 | BENIGN | 13825 | False |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 82572 | tls | 2017-07-03T19:30:27.036355+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 115684 | flow | 2017-07-03T19:40:30.159643+0700 | tidak tersedia | False | {"start": "2017-07-03T19:30:26.851446+0700", "end": "2017-07-03T19:30:27.224737+0700", "state": "established", "pkts_toserver": 7, "pkts_toclient": 7} |


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 4. monday:46719 — UNRESOLVED

Alasan pemilihan: alasan=outside_flow_interval

Alert asal: `data/eve_json/eve_monday.json`, baris **46719**. Waktu `2017-07-03T19:21:01.781811+0700` = `2017-07-03 12:21:01.781811+00:00` UTC.

Signature: **SURICATA HTTP unable to match response to request**. Tuple `184.172.43.156:80 ↔ 192.168.10.51:33817` (TCP). Flow `monday:538603751345340`, mulai `2017-07-03T19:19:45.715227+0700`.

Keputusan tersimpan **UNRESOLVED**, alasan `outside_flow_interval`, kualitas `none`, kandidat 0, label kandidat `tidak ada`. Tuple invalid: False.

Penjelasan keputusan: Tuple ditemukan di GT, tetapi waktu alert berada di luar semua interval yang mungkin. Flow terdekat ditampilkan sebagai pembanding, bukan bukti BENIGN.

Referensi rule GID:SID:rev = `1:2221010:1`. pcap_cnt=`tidak tersedia`, tx_id=`0`, app_proto=`http`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.

HTTP yang tertanam pada alert: `{"http_port": 0, "url": "/libhtp::request_uri_not_seen", "http_content_type": "text/html", "status": 400, "length": 90}`.


**Semua kandidat cocok**

Tidak tersedia/tidak ada.


**Flow terdekat yang tidak cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:391045 | BENIGN | 2017-07-03 12:19:51+00:00 | 2017-07-03 12:19:52.000067+00:00 | 2017-07-03 12:19:52+00:00 | 2017-07-03 12:19:51.000067+00:00 | 70.781811 | -69.781744 |


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:391045 | 184.172.43.156 | 80 | 192.168.10.51 | 33817 | 6 | 03/07/2017 09:19:51 | 67 | BENIGN | 391045 | True |


**Konteks EVE**

Jumlah event pada flow: `{"fileinfo": 1, "anomaly": 1, "http": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 46723 | fileinfo | 2017-07-03T19:21:01.781811+0700 | tidak tersedia | False | {"hostname": null, "url": "/libhtp::request_uri_not_seen", "http_method": null, "status": 400} |
| 46725 | anomaly | 2017-07-03T19:21:01.781811+0700 | 0 | True | Detail ada pada JSONL sampel. |
| 46726 | http | 2017-07-03T19:21:01.781811+0700 | 0 | True | {"hostname": null, "url": "/libhtp::request_uri_not_seen", "http_method": null, "status": 400} |
| 46728 | flow | 2017-07-03T19:21:01.781811+0700 | tidak tersedia | False | {"start": "2017-07-03T19:19:45.715227+0700", "end": "2017-07-03T19:19:51.140635+0700", "state": "closed", "pkts_toserver": 4, "pkts_toclient": 2} |


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 5. monday:38362 — FP

Alasan pemilihan: signature campuran, contoh FP

Alert asal: `data/eve_json/eve_monday.json`, baris **38362**. Waktu `2017-07-03T19:18:02.210387+0700` = `2017-07-03 12:18:02.210387+00:00` UTC.

Signature: **SURICATA STREAM 3way handshake wrong seq wrong ack**. Tuple `192.168.10.3:88 ↔ 192.168.10.8:49181` (TCP). Flow `monday:621491367221133`, mulai `2017-07-03T19:18:02.210238+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210010:2`. pcap_cnt=`1160070`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:5035 | BENIGN | 2017-07-03 12:18:02+00:00 | 2017-07-03 12:18:03.000966+00:00 | 2017-07-03 12:18:03+00:00 | 2017-07-03 12:18:02.000966+00:00 | 0.210387 | 0.790579 |
| Monday-WorkingHours.pcap_ISCX.csv:357521 | BENIGN | 2017-07-03 12:18:02+00:00 | 2017-07-03 12:18:03.000035+00:00 | 2017-07-03 12:18:03+00:00 | 2017-07-03 12:18:02.000035+00:00 | 0.210387 | 0.789648 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:5035 | 192.168.10.8 | 49181 | 192.168.10.3 | 88 | 6 | 03/07/2017 09:18:02 | 966 | BENIGN | 5035 | True |
| Monday-WorkingHours.pcap_ISCX.csv:357521 | 192.168.10.8 | 49181 | 192.168.10.3 | 88 | 6 | 03/07/2017 09:18:02 | 35 | BENIGN | 357521 | True |


**Konteks EVE**

Jumlah event pada flow: `{"krb5": 2, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 38363 | krb5 | 2017-07-03T19:18:02.210435+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 38364 | krb5 | 2017-07-03T19:18:02.211202+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 41284 | flow | 2017-07-03T19:19:03.710866+0700 | tidak tersedia | False | {"start": "2017-07-03T19:18:02.210238+0700", "end": "2017-07-03T19:18:02.211240+0700", "state": "closed", "pkts_toserver": 10, "pkts_toclient": 10} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 6. monday:909122 — FP

Alasan pemilihan: signature campuran, contoh FP

Alert asal: `data/eve_json/eve_monday.json`, baris **909122**. Waktu `2017-07-04T00:07:32.890147+0700` = `2017-07-03 17:07:32.890147+00:00` UTC.

Signature: **SURICATA STREAM FIN2 FIN with wrong seq**. Tuple `38.65.9.35:443 ↔ 192.168.10.14:56507` (TCP). Flow `monday:1237443579756478`, mulai `2017-07-04T00:07:32.746866+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 3, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210035:2`. pcap_cnt=`9534007`, tx_id=`tidak tersedia`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:233151 | BENIGN | 2017-07-03 17:07:32+00:00 | 2017-07-03 17:07:33.000306+00:00 | 2017-07-03 17:07:33+00:00 | 2017-07-03 17:07:32.000306+00:00 | 0.890147 | 0.110159 |
| Monday-WorkingHours.pcap_ISCX.csv:233152 | BENIGN | 2017-07-03 17:07:32+00:00 | 2017-07-03 17:07:33.142972+00:00 | 2017-07-03 17:07:33+00:00 | 2017-07-03 17:07:32.142972+00:00 | 0.890147 | 0.252825 |
| Monday-WorkingHours.pcap_ISCX.csv:514913 | BENIGN | 2017-07-03 17:07:32+00:00 | 2017-07-03 17:07:33.032597+00:00 | 2017-07-03 17:07:33+00:00 | 2017-07-03 17:07:32.032597+00:00 | 0.890147 | 0.14245 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:233151 | 38.65.9.35 | 443 | 192.168.10.14 | 56507 | 6 | 03/07/2017 02:07:32 | 306 | BENIGN | 233151 | True |
| Monday-WorkingHours.pcap_ISCX.csv:233152 | 192.168.10.14 | 56507 | 38.65.9.35 | 443 | 6 | 03/07/2017 02:07:32 | 142972 | BENIGN | 233152 | True |
| Monday-WorkingHours.pcap_ISCX.csv:514913 | 192.168.10.14 | 56507 | 38.65.9.35 | 443 | 6 | 03/07/2017 02:07:32 | 32597 | BENIGN | 514913 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 909116 | tls | 2017-07-04T00:07:32.830073+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 913002 | flow | 2017-07-04T00:08:33.771589+0700 | tidak tersedia | False | {"start": "2017-07-04T00:07:32.746866+0700", "end": "2017-07-04T00:07:32.938201+0700", "state": "closed", "pkts_toserver": 8, "pkts_toclient": 11} |


**Putusan pencocokan:** 3 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 7. monday:28733 — FP

Alasan pemilihan: signature campuran, contoh FP

Alert asal: `data/eve_json/eve_monday.json`, baris **28733**. Waktu `2017-07-03T19:14:59.116296+0700` = `2017-07-03 12:14:59.116296+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid ack**. Tuple `192.168.10.9:1340 ↔ 192.225.158.1:443` (TCP). Flow `monday:1442267544401261`, mulai `2017-07-03T19:14:53.008124+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210045:2`. pcap_cnt=`385098`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:3231 | BENIGN | 2017-07-03 12:14:53+00:00 | 2017-07-03 12:15:00.017914+00:00 | 2017-07-03 12:14:54+00:00 | 2017-07-03 12:14:59.017914+00:00 | 6.116296 | 0.901618 |
| Monday-WorkingHours.pcap_ISCX.csv:3234 | BENIGN | 2017-07-03 12:14:59+00:00 | 2017-07-03 12:15:00.000190+00:00 | 2017-07-03 12:15:00+00:00 | 2017-07-03 12:14:59.000190+00:00 | 0.116296 | 0.883894 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:3231 | 192.168.10.9 | 1340 | 192.225.158.1 | 443 | 6 | 03/07/2017 09:14:53 | 6017914 | BENIGN | 3231 | True |
| Monday-WorkingHours.pcap_ISCX.csv:3234 | 192.225.158.1 | 443 | 192.168.10.9 | 1340 | 6 | 03/07/2017 09:14:59 | 190 | BENIGN | 3234 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 34052 | flow | 2017-07-03T19:16:00.065336+0700 | tidak tersedia | False | {"start": "2017-07-03T19:14:53.008124+0700", "end": "2017-07-03T19:14:59.116335+0700", "state": "new", "pkts_toserver": 9, "pkts_toclient": 9} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 8. monday:27088 — FP

Alasan pemilihan: signature campuran, contoh FP

Alert asal: `data/eve_json/eve_monday.json`, baris **27088**. Waktu `2017-07-03T19:14:53.097104+0700` = `2017-07-03 12:14:53.097104+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid timestamp**. Tuple `192.225.158.1:443 ↔ 192.168.10.9:1338` (TCP). Flow `monday:1432732238300683`, mulai `2017-07-03T19:14:53.005903+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210044:2`. pcap_cnt=`355757`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:3120 | BENIGN | 2017-07-03 12:14:53+00:00 | 2017-07-03 12:14:54.467909+00:00 | 2017-07-03 12:14:54+00:00 | 2017-07-03 12:14:53.467909+00:00 | 0.097104 | 1.370805 |
| Monday-WorkingHours.pcap_ISCX.csv:3121 | BENIGN | 2017-07-03 12:14:53+00:00 | 2017-07-03 12:14:54.000528+00:00 | 2017-07-03 12:14:54+00:00 | 2017-07-03 12:14:53.000528+00:00 | 0.097104 | 0.903424 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:3120 | 192.168.10.9 | 1338 | 192.225.158.1 | 443 | 6 | 03/07/2017 09:14:53 | 467909 | BENIGN | 3120 | True |
| Monday-WorkingHours.pcap_ISCX.csv:3121 | 192.168.10.9 | 1338 | 192.225.158.1 | 443 | 6 | 03/07/2017 09:14:53 | 528 | BENIGN | 3121 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 33807 | flow | 2017-07-03T19:15:55.941223+0700 | tidak tersedia | False | {"start": "2017-07-03T19:14:53.005903+0700", "end": "2017-07-03T19:14:53.571425+0700", "state": "new", "pkts_toserver": 9, "pkts_toclient": 10} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 9. monday:28734 — FP

Alasan pemilihan: signature campuran, contoh FP

Alert asal: `data/eve_json/eve_monday.json`, baris **28734**. Waktu `2017-07-03T19:14:59.116296+0700` = `2017-07-03 12:14:59.116296+00:00` UTC.

Signature: **SURICATA STREAM SHUTDOWN RST invalid ack**. Tuple `192.168.10.9:1340 ↔ 192.225.158.1:443` (TCP). Flow `monday:1442267544401261`, mulai `2017-07-03T19:14:53.008124+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210046:2`. pcap_cnt=`385098`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:3231 | BENIGN | 2017-07-03 12:14:53+00:00 | 2017-07-03 12:15:00.017914+00:00 | 2017-07-03 12:14:54+00:00 | 2017-07-03 12:14:59.017914+00:00 | 6.116296 | 0.901618 |
| Monday-WorkingHours.pcap_ISCX.csv:3234 | BENIGN | 2017-07-03 12:14:59+00:00 | 2017-07-03 12:15:00.000190+00:00 | 2017-07-03 12:15:00+00:00 | 2017-07-03 12:14:59.000190+00:00 | 0.116296 | 0.883894 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:3231 | 192.168.10.9 | 1340 | 192.225.158.1 | 443 | 6 | 03/07/2017 09:14:53 | 6017914 | BENIGN | 3231 | True |
| Monday-WorkingHours.pcap_ISCX.csv:3234 | 192.225.158.1 | 443 | 192.168.10.9 | 1340 | 6 | 03/07/2017 09:14:59 | 190 | BENIGN | 3234 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 34052 | flow | 2017-07-03T19:16:00.065336+0700 | tidak tersedia | False | {"start": "2017-07-03T19:14:53.008124+0700", "end": "2017-07-03T19:14:59.116335+0700", "state": "new", "pkts_toserver": 9, "pkts_toclient": 9} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 10. monday:4506 — FP

Alasan pemilihan: status=FP, kualitas=interval_core

Alert asal: `data/eve_json/eve_monday.json`, baris **4506**. Waktu `2017-07-03T19:03:17.592513+0700` = `2017-07-03 12:03:17.592513+00:00` UTC.

Signature: **SURICATA SMB file overlap**. Tuple `192.168.10.14:49413 ↔ 192.168.10.3:445` (TCP). Flow `monday:743867427543253`, mulai `2017-07-03T19:03:06.107659+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `interval_core`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2225006:1`. pcap_cnt=`30618`, tx_id=`40`, app_proto=`smb`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:576 | BENIGN | 2017-07-03 12:03:06+00:00 | 2017-07-03 12:04:58.467267+00:00 | 2017-07-03 12:03:07+00:00 | 2017-07-03 12:04:57.467267+00:00 | 11.592513 | 100.874754 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:576 | 192.168.10.14 | 49413 | 192.168.10.3 | 445 | 6 | 03/07/2017 09:03:06 | 111467267 | BENIGN | 576 | True |


**Konteks EVE**

Jumlah event pada flow: `{"smb": 56, "anomaly": 1, "fileinfo": 5, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 4388 | smb | 2017-07-03T19:03:06.162557+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 4409 | smb | 2017-07-03T19:03:06.382805+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 4410 | smb | 2017-07-03T19:03:06.383014+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 4507 | anomaly | 2017-07-03T19:03:17.592513+0700 | 40 | True | Detail ada pada JSONL sampel. |
| 4579 | fileinfo | 2017-07-03T19:03:27.547799+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 4582 | fileinfo | 2017-07-03T19:03:27.548026+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 4585 | fileinfo | 2017-07-03T19:03:27.548162+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 26419 | flow | 2017-07-03T19:14:35.437917+0700 | tidak tersedia | False | {"start": "2017-07-03T19:03:06.107659+0700", "end": "2017-07-03T19:13:32.881524+0700", "state": "closed", "pkts_toserver": 274, "pkts_toclient": 252} |


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 11. monday:643879 — FP

Alasan pemilihan: batas start, sesudah_atau_tepat, jarak=0.000262 detik, hari=monday

Alert asal: `data/eve_json/eve_monday.json`, baris **643879**. Waktu `2017-07-03T22:11:06.000262+0700` = `2017-07-03 15:11:06.000262+00:00` UTC.

Signature: **ET JA3 Hash - [Abuse.ch] Possible Adware**. Tuple `192.168.10.5:61989 ↔ 8.247.89.214:443` (TCP). Flow `monday:378713908636322`, mulai `2017-07-03T22:11:05.940144+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2028795:2`. pcap_cnt=`8289318`, tx_id=`0`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:162564 | BENIGN | 2017-07-03 15:11:05+00:00 | 2017-07-03 15:11:06.128832+00:00 | 2017-07-03 15:11:06+00:00 | 2017-07-03 15:11:05.128832+00:00 | 1.000262 | 0.12857 |
| Monday-WorkingHours.pcap_ISCX.csv:162561 | BENIGN | 2017-07-03 15:11:06+00:00 | 2017-07-03 15:11:07.124058+00:00 | 2017-07-03 15:11:07+00:00 | 2017-07-03 15:11:06.124058+00:00 | 0.000262 | 1.123796 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:162561 | 192.168.10.5 | 61989 | 8.247.89.214 | 443 | 6 | 03/07/2017 12:11:06 | 124058 | BENIGN | 162561 | True |
| Monday-WorkingHours.pcap_ISCX.csv:162564 | 192.168.10.5 | 61989 | 8.247.89.214 | 443 | 6 | 03/07/2017 12:11:05 | 128832 | BENIGN | 162564 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 643880 | tls | 2017-07-03T22:11:06.000262+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 645620 | flow | 2017-07-03T22:12:19.972113+0700 | tidak tersedia | False | {"start": "2017-07-03T22:11:05.940144+0700", "end": "2017-07-03T22:11:06.222597+0700", "state": "closed", "pkts_toserver": 8, "pkts_toclient": 10} |

Metadata rule yang tersedia (bukan isi rule): `{"confidence": ["Low"], "created_at": ["2019_10_14"], "signature_severity": ["Major"], "tag": ["Description_Generated_By_Proofpoint_Nexus"], "updated_at": ["2019_10_29"]}`.


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 12. monday:5476 — FP

Alasan pemilihan: batas end, sebelum, jarak=0.000114 detik, hari=monday

Alert asal: `data/eve_json/eve_monday.json`, baris **5476**. Waktu `2017-07-03T19:04:47.000636+0700` = `2017-07-03 12:04:47.000636+00:00` UTC.

Signature: **SURICATA Kerberos 5 weak encryption parameters**. Tuple `192.168.10.3:88 ↔ 192.168.10.16:60755` (UDP). Flow `monday:1761206613233559`, mulai `2017-07-03T19:04:46.999886+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2226001:1`. pcap_cnt=`38532`, tx_id=`3`, app_proto=`krb5`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:426042 | BENIGN | 2017-07-03 12:04:46+00:00 | 2017-07-03 12:04:47.000750+00:00 | 2017-07-03 12:04:47+00:00 | 2017-07-03 12:04:46.000750+00:00 | 1.000636 | 0.000114 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:426042 | 192.168.10.16 | 60755 | 192.168.10.3 | 88 | 17 | 03/07/2017 09:04:46 | 750 | BENIGN | 426042 | True |


**Konteks EVE**

Jumlah event pada flow: `{"krb5": 4, "anomaly": 2, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 5471 | krb5 | 2017-07-03T19:04:46.999886+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 5472 | krb5 | 2017-07-03T19:04:46.999890+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 5474 | anomaly | 2017-07-03T19:04:47.000632+0700 | 2 | False | Detail ada pada JSONL sampel. |
| 5475 | krb5 | 2017-07-03T19:04:47.000632+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 5477 | anomaly | 2017-07-03T19:04:47.000636+0700 | 3 | True | Detail ada pada JSONL sampel. |
| 24814 | flow | 2017-07-03T19:14:19.917339+0700 | tidak tersedia | False | {"start": "2017-07-03T19:04:46.999886+0700", "end": "2017-07-03T19:04:47.000636+0700", "state": "established", "pkts_toserver": 2, "pkts_toclient": 2} |


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 13. monday:639607 — FP

Alasan pemilihan: batas core_start, sebelum, jarak=0.000017 detik, hari=monday

Alert asal: `data/eve_json/eve_monday.json`, baris **639607**. Waktu `2017-07-03T22:09:29.999983+0700` = `2017-07-03 15:09:29.999983+00:00` UTC.

Signature: **ET JA3 Hash - [Abuse.ch] Possible Adware**. Tuple `192.168.10.5:61787 ↔ 63.251.240.12:443` (TCP). Flow `monday:321747225274065`, mulai `2017-07-03T22:09:29.861344+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2028795:2`. pcap_cnt=`8263624`, tx_id=`0`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:161199 | BENIGN | 2017-07-03 15:09:29+00:00 | 2017-07-03 15:09:31.300813+00:00 | 2017-07-03 15:09:30+00:00 | 2017-07-03 15:09:30.300813+00:00 | 0.999983 | 1.30083 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:161199 | 192.168.10.5 | 61787 | 63.251.240.12 | 443 | 6 | 03/07/2017 12:09:29 | 1300813 | BENIGN | 161199 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 639609 | tls | 2017-07-03T22:09:30.000162+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 643192 | flow | 2017-07-03T22:10:52.364562+0700 | tidak tersedia | False | {"start": "2017-07-03T22:09:29.861344+0700", "end": "2017-07-03T22:09:31.423597+0700", "state": "closed", "pkts_toserver": 10, "pkts_toclient": 11} |

Metadata rule yang tersedia (bukan isi rule): `{"confidence": ["Low"], "created_at": ["2019_10_14"], "signature_severity": ["Major"], "tag": ["Description_Generated_By_Proofpoint_Nexus"], "updated_at": ["2019_10_29"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 14. monday:224073 — FP

Alasan pemilihan: batas core_end, sesudah_atau_tepat, jarak=0.000318 detik, hari=monday

Alert asal: `data/eve_json/eve_monday.json`, baris **224073**. Waktu `2017-07-03T20:01:23.261407+0700` = `2017-07-03 13:01:23.261407+00:00` UTC.

Signature: **ET JA3 Hash - [Abuse.ch] Possible Adware**. Tuple `192.168.10.5:52537 ↔ 162.208.20.178:443` (TCP). Flow `monday:941578776301336`, mulai `2017-07-03T20:01:23.088156+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2028780:2`. pcap_cnt=`6103143`, tx_id=`0`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:40483 | BENIGN | 2017-07-03 13:01:23+00:00 | 2017-07-03 13:01:24.261089+00:00 | 2017-07-03 13:01:24+00:00 | 2017-07-03 13:01:23.261089+00:00 | 0.261407 | 0.999682 |
| Monday-WorkingHours.pcap_ISCX.csv:415992 | BENIGN | 2017-07-03 13:01:23+00:00 | 2017-07-03 13:01:24.000083+00:00 | 2017-07-03 13:01:24+00:00 | 2017-07-03 13:01:23.000083+00:00 | 0.261407 | 0.738676 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:40483 | 192.168.10.5 | 52537 | 162.208.20.178 | 443 | 6 | 03/07/2017 10:01:23 | 261089 | BENIGN | 40483 | True |
| Monday-WorkingHours.pcap_ISCX.csv:415992 | 162.208.20.178 | 443 | 192.168.10.5 | 52537 | 6 | 03/07/2017 10:01:23 | 83 | BENIGN | 415992 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 224074 | tls | 2017-07-03T20:01:23.261407+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 228354 | flow | 2017-07-03T20:02:29.613508+0700 | tidak tersedia | False | {"start": "2017-07-03T20:01:23.088156+0700", "end": "2017-07-03T20:01:23.434300+0700", "state": "closed", "pkts_toserver": 7, "pkts_toclient": 7} |

Metadata rule yang tersedia (bukan isi rule): `{"confidence": ["Low"], "created_at": ["2019_10_14"], "signature_severity": ["Major"], "tag": ["Description_Generated_By_Proofpoint_Nexus"], "updated_at": ["2019_10_29"]}`.


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 15. monday:509080 — FP

Alasan pemilihan: batas core_end, sebelum, jarak=0.000343 detik, hari=monday

Alert asal: `data/eve_json/eve_monday.json`, baris **509080**. Waktu `2017-07-03T21:25:52.052769+0700` = `2017-07-03 14:25:52.052769+00:00` UTC.

Signature: **SURICATA STREAM CLOSEWAIT FIN out of window**. Tuple `35.186.253.0:443 ↔ 192.168.10.25:60187` (TCP). Flow `monday:2072151499220221`, mulai `2017-07-03T21:25:51.679068+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 4, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210016:2`. pcap_cnt=`7534180`, tx_id=`tidak tersedia`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:118629 | BENIGN | 2017-07-03 14:25:51+00:00 | 2017-07-03 14:25:52.320179+00:00 | 2017-07-03 14:25:52+00:00 | 2017-07-03 14:25:51.320179+00:00 | 1.052769 | 0.26741 |
| Monday-WorkingHours.pcap_ISCX.csv:118635 | BENIGN | 2017-07-03 14:25:52+00:00 | 2017-07-03 14:25:53.000010+00:00 | 2017-07-03 14:25:53+00:00 | 2017-07-03 14:25:52.000010+00:00 | 0.052769 | 0.947241 |
| Monday-WorkingHours.pcap_ISCX.csv:118636 | BENIGN | 2017-07-03 14:25:52+00:00 | 2017-07-03 14:25:53.000074+00:00 | 2017-07-03 14:25:53+00:00 | 2017-07-03 14:25:52.000074+00:00 | 0.052769 | 0.947305 |
| Monday-WorkingHours.pcap_ISCX.csv:409399 | BENIGN | 2017-07-03 14:25:52+00:00 | 2017-07-03 14:25:53.053112+00:00 | 2017-07-03 14:25:53+00:00 | 2017-07-03 14:25:52.053112+00:00 | 0.052769 | 1.000343 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:118629 | 192.168.10.25 | 60187 | 35.186.253.0 | 443 | 6 | 03/07/2017 11:25:51 | 320179 | BENIGN | 118629 | True |
| Monday-WorkingHours.pcap_ISCX.csv:118635 | 192.168.10.25 | 60187 | 35.186.253.0 | 443 | 6 | 03/07/2017 11:25:52 | 10 | BENIGN | 118635 | True |
| Monday-WorkingHours.pcap_ISCX.csv:118636 | 35.186.253.0 | 443 | 192.168.10.25 | 60187 | 6 | 03/07/2017 11:25:52 | 74 | BENIGN | 118636 | True |
| Monday-WorkingHours.pcap_ISCX.csv:409399 | 35.186.253.0 | 443 | 192.168.10.25 | 60187 | 6 | 03/07/2017 11:25:52 | 53112 | BENIGN | 409399 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 509069 | tls | 2017-07-03T21:25:51.787361+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 541372 | flow | 2017-07-03T21:35:53.620292+0700 | tidak tersedia | False | {"start": "2017-07-03T21:25:51.679068+0700", "end": "2017-07-03T21:25:52.105884+0700", "state": "established", "pkts_toserver": 18, "pkts_toclient": 15} |


**Putusan pencocokan:** 4 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 16. monday:228734 — FP

Alasan pemilihan: batas start, sebelum, jarak=0.001229 detik, hari=monday

Alert asal: `data/eve_json/eve_monday.json`, baris **228734**. Waktu `2017-07-03T20:02:33.998771+0700` = `2017-07-03 13:02:33.998771+00:00` UTC.

Signature: **ET JA3 Hash - [Abuse.ch] Possible Adware**. Tuple `192.168.10.5:52775 ↔ 162.208.20.178:443` (TCP). Flow `monday:453013457494751`, mulai `2017-07-03T20:02:33.826371+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2028780:2`. pcap_cnt=`6130762`, tx_id=`0`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:42030 | BENIGN | 2017-07-03 13:02:33+00:00 | 2017-07-03 13:02:34.259726+00:00 | 2017-07-03 13:02:34+00:00 | 2017-07-03 13:02:33.259726+00:00 | 0.998771 | 0.260955 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:42030 | 192.168.10.5 | 52775 | 162.208.20.178 | 443 | 6 | 03/07/2017 10:02:33 | 259726 | BENIGN | 42030 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 228735 | tls | 2017-07-03T20:02:33.998771+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 234562 | flow | 2017-07-03T20:03:42.047815+0700 | tidak tersedia | False | {"start": "2017-07-03T20:02:33.826371+0700", "end": "2017-07-03T20:02:34.170682+0700", "state": "closed", "pkts_toserver": 7, "pkts_toclient": 7} |

Metadata rule yang tersedia (bukan isi rule): `{"confidence": ["Low"], "created_at": ["2019_10_14"], "signature_severity": ["Major"], "tag": ["Description_Generated_By_Proofpoint_Nexus"], "updated_at": ["2019_10_29"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 17. monday:509454 — FP

Alasan pemilihan: batas core_start, sesudah_atau_tepat, jarak=0.000058 detik, hari=monday

Alert asal: `data/eve_json/eve_monday.json`, baris **509454**. Waktu `2017-07-03T21:25:56.000058+0700` = `2017-07-03 14:25:56.000058+00:00` UTC.

Signature: **ET JA3 Hash - [Abuse.ch] Possible Adware**. Tuple `192.168.10.5:57164 ↔ 72.21.91.70:443` (TCP). Flow `monday:974790059558023`, mulai `2017-07-03T21:25:55.947856+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `interval_core`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2028795:2`. pcap_cnt=`7537355`, tx_id=`0`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:118869 | BENIGN | 2017-07-03 14:25:55+00:00 | 2017-07-03 14:25:59.347385+00:00 | 2017-07-03 14:25:56+00:00 | 2017-07-03 14:25:58.347385+00:00 | 1.000058 | 3.347327 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:118869 | 192.168.10.5 | 57164 | 72.21.91.70 | 443 | 6 | 03/07/2017 11:25:55 | 3347385 | BENIGN | 118869 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 509455 | tls | 2017-07-03T21:25:56.000076+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 541892 | flow | 2017-07-03T21:36:09.762483+0700 | tidak tersedia | False | {"start": "2017-07-03T21:25:55.947856+0700", "end": "2017-07-03T21:25:59.295245+0700", "state": "established", "pkts_toserver": 9, "pkts_toclient": 7} |

Metadata rule yang tersedia (bukan isi rule): `{"confidence": ["Low"], "created_at": ["2019_10_14"], "signature_severity": ["Major"], "tag": ["Description_Generated_By_Proofpoint_Nexus"], "updated_at": ["2019_10_29"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 18. monday:720257 — FP

Alasan pemilihan: batas end, sesudah_atau_tepat, jarak=0.000863 detik, hari=monday

Alert asal: `data/eve_json/eve_monday.json`, baris **720257**. Waktu `2017-07-03T22:56:06.149883+0700` = `2017-07-03 15:56:06.149883+00:00` UTC.

Signature: **SURICATA STREAM CLOSEWAIT FIN out of window**. Tuple `34.206.109.253:443 ↔ 192.168.10.14:54601` (TCP). Flow `monday:140999553950791`, mulai `2017-07-03T22:55:04.950333+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210016:2`. pcap_cnt=`8734340`, tx_id=`tidak tersedia`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:191139 | BENIGN | 2017-07-03 15:56:06+00:00 | 2017-07-03 15:56:07.000009+00:00 | 2017-07-03 15:56:07+00:00 | 2017-07-03 15:56:06.000009+00:00 | 0.149883 | 0.850126 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Monday-WorkingHours.pcap_ISCX.csv:191139 | 192.168.10.14 | 54601 | 34.206.109.253 | 443 | 6 | 03/07/2017 12:56:06 | 9 | BENIGN | 191139 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 718182 | tls | 2017-07-03T22:55:05.055877+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 734460 | flow | 2017-07-03T23:06:44.009932+0700 | tidak tersedia | False | {"start": "2017-07-03T22:55:04.950333+0700", "end": "2017-07-03T22:56:06.149883+0700", "state": "established", "pkts_toserver": 18, "pkts_toclient": 15} |


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 19. tuesday:447 — FP

Alasan pemilihan: hari=tuesday, status=FP

Alert asal: `data/eve_json/eve_tuesday.json`, baris **447**. Waktu `2017-07-04T18:56:21.718286+0700` = `2017-07-04 11:56:21.718286+00:00` UTC.

Signature: **SURICATA STREAM CLOSEWAIT FIN out of window**. Tuple `192.168.10.50:53566 ↔ 192.168.10.3:389` (TCP). Flow `tuesday:1675834911316454`, mulai `2017-07-04T18:56:21.717865+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 3, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210016:2`. pcap_cnt=`1892`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:52 | BENIGN | 2017-07-04 11:56:00+00:00 | 2017-07-04 11:57:00.000420+00:00 | 2017-07-04 11:57:00+00:00 | 2017-07-04 11:56:00.000420+00:00 | 21.718286 | 38.282134 |
| Tuesday-WorkingHours.pcap_ISCX.csv:53 | BENIGN | 2017-07-04 11:56:00+00:00 | 2017-07-04 11:57:00.000001+00:00 | 2017-07-04 11:57:00+00:00 | 2017-07-04 11:56:00.000001+00:00 | 21.718286 | 38.281715 |
| Tuesday-WorkingHours.pcap_ISCX.csv:431959 | BENIGN | 2017-07-04 11:56:00+00:00 | 2017-07-04 11:57:00.000003+00:00 | 2017-07-04 11:57:00+00:00 | 2017-07-04 11:56:00.000003+00:00 | 21.718286 | 38.281717 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:52 | 192.168.10.50 | 53566 | 192.168.10.3 | 389 | 6 | 4/7/2017 8:56 | 420 | BENIGN | 52 | True |
| Tuesday-WorkingHours.pcap_ISCX.csv:53 | 192.168.10.3 | 389 | 192.168.10.50 | 53566 | 6 | 4/7/2017 8:56 | 1 | BENIGN | 53 | True |
| Tuesday-WorkingHours.pcap_ISCX.csv:431959 | 192.168.10.3 | 389 | 192.168.10.50 | 53566 | 6 | 4/7/2017 8:56 | 3 | BENIGN | 431959 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 19998 | flow | 2017-07-04T19:08:07.365227+0700 | tidak tersedia | False | {"start": "2017-07-04T18:56:21.717865+0700", "end": "2017-07-04T18:56:21.718336+0700", "state": "closed", "pkts_toserver": 12, "pkts_toclient": 8} |


**Putusan pencocokan:** 3 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 20. tuesday:1 — UNRESOLVED

Alasan pemilihan: hari=tuesday, status=UNRESOLVED

Alert asal: `data/eve_json/eve_tuesday.json`, baris **1**. Waktu `2017-07-04T18:53:43.076809+0700` = `2017-07-04 11:53:43.076809+00:00` UTC.

Signature: **SURICATA UDPv6 invalid checksum**. Tuple `fe80:0000:0000:0000:266e:96ff:fe4a:377a:8612 ↔ ff02:0000:0000:0000:0000:0000:0000:0001:8612` (UDP). Flow `tuesday:2018743316036529`, mulai `2017-07-04T18:53:43.076809+0700`.

Keputusan tersimpan **UNRESOLVED**, alasan `tuple_not_in_ground_truth`, kualitas `none`, kandidat 0, label kandidat `tidak ada`. Tuple invalid: False.

Penjelasan keputusan: Tidak ditemukan pasangan tuple yang valid di GT untuk hari ini. Tidak ada dasar menetapkan serangan atau BENIGN.

Referensi rule GID:SID:rev = `1:2200078:2`. pcap_cnt=`47`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

Tidak tersedia/tidak ada.


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

Tidak ada baris yang dapat dirujuk untuk tuple ini.


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 21728 | flow | 2017-07-04T19:08:11.814647+0700 | tidak tersedia | False | {"start": "2017-07-04T18:53:43.076809+0700", "end": "2017-07-04T18:53:43.086967+0700", "state": "new", "pkts_toserver": 2, "pkts_toclient": 0} |


**Putusan pencocokan:** Keputusan abstain konsisten dengan pembacaan ulang sumber; tidak ada kandidat valid untuk verifikasi interval secara terpisah. Ketiadaan pasangan bukan bukti trafik BENIGN.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 21. tuesday:75715 — UNRESOLVED

Alasan pemilihan: alasan=conflicting_benign_attack

Alert asal: `data/eve_json/eve_tuesday.json`, baris **75715**. Waktu `2017-07-04T19:20:00.410674+0700` = `2017-07-04 12:20:00.410674+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid timestamp**. Tuple `192.168.10.50:21 ↔ 172.16.0.1:52184` (TCP). Flow `tuesday:477347343877738`, mulai `2017-07-04T19:19:53.176677+0700`.

Keputusan tersimpan **UNRESOLVED**, alasan `conflicting_benign_attack`, kualitas `none`, kandidat 2, label kandidat `BENIGN | FTP-Patator`. Tuple invalid: False.

Penjelasan keputusan: Ada kandidat BENIGN dan kandidat serangan pada waktu yang sama. Bukti tidak cukup untuk memilih salah satunya, sehingga keputusan ditahan sebagai UNRESOLVED.

Referensi rule GID:SID:rev = `1:2210044:2`. pcap_cnt=`689164`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:11678 | BENIGN | 2017-07-04 12:19:00+00:00 | 2017-07-04 12:20:10.208705+00:00 | 2017-07-04 12:20:00+00:00 | 2017-07-04 12:19:10.208705+00:00 | 60.410674 | 9.798031 |
| Tuesday-WorkingHours.pcap_ISCX.csv:66062 | FTP-Patator | 2017-07-04 12:20:00+00:00 | 2017-07-04 12:21:00.000169+00:00 | 2017-07-04 12:21:00+00:00 | 2017-07-04 12:20:00.000169+00:00 | 0.410674 | 59.589495 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:11678 | 192.168.10.50 | 21 | 172.16.0.1 | 52184 | 6 | 4/7/2017 9:19 | 10208705 | BENIGN | 11678 | True |
| Tuesday-WorkingHours.pcap_ISCX.csv:66062 | 172.16.0.1 | 52184 | 192.168.10.50 | 21 | 6 | 4/7/2017 9:20 | 169 | FTP-Patator | 66062 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 86294 | flow | 2017-07-04T19:21:10.755698+0700 | tidak tersedia | False | {"start": "2017-07-04T19:19:53.176677+0700", "end": "2017-07-04T19:20:03.386285+0700", "state": "new", "pkts_toserver": 11, "pkts_toclient": 16} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 22. tuesday:1122559 — FP

Alasan pemilihan: batas start, sesudah_atau_tepat, jarak=0.008229 detik, hari=tuesday; batas core_end, sesudah_atau_tepat, jarak=0.008226 detik, hari=tuesday; batas core_start, sesudah_atau_tepat, jarak=0.008229 detik, hari=tuesday

Alert asal: `data/eve_json/eve_tuesday.json`, baris **1122559**. Waktu `2017-07-05T02:29:00.008229+0700` = `2017-07-04 19:29:00.008229+00:00` UTC.

Signature: **SURICATA STREAM CLOSEWAIT FIN out of window**. Tuple `199.187.193.130:443 ↔ 192.168.10.9:12249` (TCP). Flow `tuesday:959147579141248`, mulai `2017-07-05T02:28:51.813142+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210016:2`. pcap_cnt=`11087944`, tx_id=`tidak tersedia`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:255578 | BENIGN | 2017-07-04 19:28:00+00:00 | 2017-07-04 19:29:08.135093+00:00 | 2017-07-04 19:29:00+00:00 | 2017-07-04 19:28:08.135093+00:00 | 60.008229 | 8.126864 |
| Tuesday-WorkingHours.pcap_ISCX.csv:255588 | BENIGN | 2017-07-04 19:29:00+00:00 | 2017-07-04 19:30:00.000003+00:00 | 2017-07-04 19:30:00+00:00 | 2017-07-04 19:29:00.000003+00:00 | 0.008229 | 59.991774 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:255578 | 192.168.10.9 | 12249 | 199.187.193.130 | 443 | 6 | 4/7/2017 4:28 | 8135093 | BENIGN | 255578 | True |
| Tuesday-WorkingHours.pcap_ISCX.csv:255588 | 199.187.193.130 | 443 | 192.168.10.9 | 12249 | 6 | 4/7/2017 4:29 | 3 | BENIGN | 255588 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 1156022 | tls | 2017-07-05T02:39:09.189887+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 1156023 | flow | 2017-07-05T02:39:09.189887+0700 | tidak tersedia | False | {"start": "2017-07-05T02:28:51.813142+0700", "end": "2017-07-05T02:29:00.008274+0700", "state": "established", "pkts_toserver": 9, "pkts_toclient": 9} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 23. tuesday:1095258 — FP

Alasan pemilihan: batas end, sebelum, jarak=0.018267 detik, hari=tuesday

Alert asal: `data/eve_json/eve_tuesday.json`, baris **1095258**. Waktu `2017-07-05T02:25:00.911727+0700` = `2017-07-04 19:25:00.911727+00:00` UTC.

Signature: **SURICATA STREAM FIN out of window**. Tuple `202.78.199.195:443 ↔ 192.168.10.9:9116` (TCP). Flow `tuesday:1120289379302187`, mulai `2017-07-05T02:24:59.981733+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210038:2`. pcap_cnt=`10935194`, tx_id=`tidak tersedia`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:246041 | BENIGN | 2017-07-04 19:24:00+00:00 | 2017-07-04 19:25:00.929994+00:00 | 2017-07-04 19:25:00+00:00 | 2017-07-04 19:24:00.929994+00:00 | 60.911727 | 0.018267 |
| Tuesday-WorkingHours.pcap_ISCX.csv:304770 | BENIGN | 2017-07-04 19:25:00+00:00 | 2017-07-04 19:26:00.281503+00:00 | 2017-07-04 19:26:00+00:00 | 2017-07-04 19:25:00.281503+00:00 | 0.911727 | 59.369776 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:246041 | 192.168.10.9 | 9116 | 202.78.199.195 | 443 | 6 | 4/7/2017 4:24 | 929994 | BENIGN | 246041 | True |
| Tuesday-WorkingHours.pcap_ISCX.csv:304770 | 192.168.10.9 | 9116 | 202.78.199.195 | 443 | 6 | 4/7/2017 4:25 | 281503 | BENIGN | 304770 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 1095199 | tls | 2017-07-05T02:25:00.544329+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 1143312 | flow | 2017-07-05T02:35:13.891140+0700 | tidak tersedia | False | {"start": "2017-07-05T02:24:59.981733+0700", "end": "2017-07-05T02:25:01.246810+0700", "state": "established", "pkts_toserver": 9, "pkts_toclient": 11} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 24. tuesday:764066 — FP

Alasan pemilihan: batas core_start, sebelum, jarak=0.001300 detik, hari=tuesday

Alert asal: `data/eve_json/eve_tuesday.json`, baris **764066**. Waktu `2017-07-05T00:11:59.998700+0700` = `2017-07-04 17:11:59.998700+00:00` UTC.

Signature: **SURICATA STREAM CLOSEWAIT FIN out of window**. Tuple `52.212.242.226:443 ↔ 192.168.10.8:53932` (TCP). Flow `tuesday:221996012973010`, mulai `2017-07-05T00:10:56.510439+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210016:2`. pcap_cnt=`9214641`, tx_id=`tidak tersedia`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:163136 | BENIGN | 2017-07-04 17:10:00+00:00 | 2017-07-04 17:12:02.791717+00:00 | 2017-07-04 17:11:00+00:00 | 2017-07-04 17:11:02.791717+00:00 | 119.9987 | 2.793017 |
| Tuesday-WorkingHours.pcap_ISCX.csv:163142 | BENIGN | 2017-07-04 17:11:00+00:00 | 2017-07-04 17:12:00.398571+00:00 | 2017-07-04 17:12:00+00:00 | 2017-07-04 17:11:00.398571+00:00 | 59.9987 | 0.399871 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:163136 | 192.168.10.8 | 53932 | 52.212.242.226 | 443 | 6 | 4/7/2017 2:10 | 62791717 | BENIGN | 163136 | True |
| Tuesday-WorkingHours.pcap_ISCX.csv:163142 | 192.168.10.8 | 53932 | 52.212.242.226 | 443 | 6 | 4/7/2017 2:11 | 398571 | BENIGN | 163142 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 762069 | tls | 2017-07-05T00:10:56.758688+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 798284 | flow | 2017-07-05T00:22:10.319462+0700 | tidak tersedia | False | {"start": "2017-07-05T00:10:56.510439+0700", "end": "2017-07-05T00:11:59.998700+0700", "state": "established", "pkts_toserver": 26, "pkts_toclient": 26} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 25. tuesday:1176626 — FP

Alasan pemilihan: batas core_end, sebelum, jarak=0.004498 detik, hari=tuesday

Alert asal: `data/eve_json/eve_tuesday.json`, baris **1176626**. Waktu `2017-07-05T02:44:08.416989+0700` = `2017-07-04 19:44:08.416989+00:00` UTC.

Signature: **SURICATA STREAM excessive retransmissions**. Tuple `192.168.10.19:49437 ↔ 200.147.68.17:80` (TCP). Flow `tuesday:1914370268878830`, mulai `2017-07-05T02:44:06.511260+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210054:1`. pcap_cnt=`11361588`, tx_id=`tidak tersedia`, app_proto=`http`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:267701 | BENIGN | 2017-07-04 19:44:00+00:00 | 2017-07-04 19:45:08.421487+00:00 | 2017-07-04 19:45:00+00:00 | 2017-07-04 19:44:08.421487+00:00 | 8.416989 | 60.004498 |
| Tuesday-WorkingHours.pcap_ISCX.csv:379583 | BENIGN | 2017-07-04 19:44:00+00:00 | 2017-07-04 19:45:00.160674+00:00 | 2017-07-04 19:45:00+00:00 | 2017-07-04 19:44:00.160674+00:00 | 8.416989 | 51.743685 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:267701 | 192.168.10.19 | 49437 | 200.147.68.17 | 80 | 6 | 4/7/2017 4:44 | 8421487 | BENIGN | 267701 | True |
| Tuesday-WorkingHours.pcap_ISCX.csv:379583 | 192.168.10.19 | 49437 | 200.147.68.17 | 80 | 6 | 4/7/2017 4:44 | 160674 | BENIGN | 379583 | True |


**Konteks EVE**

Jumlah event pada flow: `{"http": 6, "fileinfo": 6, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 1176510 | http | 2017-07-05T02:44:07.325501+0700 | 0 | False | {"hostname": "f.i.uol.com.br", "url": "/folha/poder/images/17185173.jpeg", "http_method": "GET", "status": 200} |
| 1176545 | fileinfo | 2017-07-05T02:44:07.759840+0700 | tidak tersedia | False | {"hostname": "f.i.uol.com.br", "url": "/folha/poder/images/17185173.jpeg", "http_method": "GET", "status": 200} |
| 1176591 | http | 2017-07-05T02:44:08.085025+0700 | 1 | False | {"hostname": "f.i.uol.com.br", "url": "/folha/homepage/images/1718578.jpeg", "http_method": "GET", "status": 200} |
| 1176592 | fileinfo | 2017-07-05T02:44:08.085047+0700 | tidak tersedia | False | {"hostname": "f.i.uol.com.br", "url": "/folha/homepage/images/1718578.jpeg", "http_method": "GET", "status": 200} |
| 1176622 | http | 2017-07-05T02:44:08.412812+0700 | 2 | False | {"hostname": "f.i.uol.com.br", "url": "/folha/mundo/images/17168123.jpeg", "http_method": "GET", "status": 200} |
| 1176623 | fileinfo | 2017-07-05T02:44:08.412814+0700 | tidak tersedia | False | {"hostname": "f.i.uol.com.br", "url": "/folha/mundo/images/17168123.jpeg", "http_method": "GET", "status": 200} |
| 1179775 | flow | 2017-07-05T02:45:31.464702+0700 | tidak tersedia | False | {"start": "2017-07-05T02:44:06.511260+0700", "end": "2017-07-05T02:44:15.099255+0700", "state": "closed", "pkts_toserver": 84, "pkts_toclient": 85} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 26. tuesday:101297 — FP

Alasan pemilihan: batas start, sebelum, jarak=0.007657 detik, hari=tuesday

Alert asal: `data/eve_json/eve_tuesday.json`, baris **101297**. Waktu `2017-07-04T19:24:59.992343+0700` = `2017-07-04 12:24:59.992343+00:00` UTC.

Signature: **SURICATA STREAM FIN out of window**. Tuple `50.63.243.230:80 ↔ 192.168.10.15:50181` (TCP). Flow `tuesday:1003152494743786`, mulai `2017-07-04T19:24:59.823388+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210038:2`. pcap_cnt=`2391061`, tx_id=`tidak tersedia`, app_proto=`http`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.

HTTP yang tertanam pada alert: `{"hostname": "ocsp.godaddy.com", "url": "/", "http_user_agent": "Mozilla/5.0 (Windows NT 10.0; WOW64; rv:54.0) Gecko/20100101 Firefox/54.0", "http_content_type": "application/ocsp-response", "http_method": "POST", "protocol": "HTTP/1.1", "status": 200, "length": 970}`.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:16078 | BENIGN | 2017-07-04 12:24:00+00:00 | 2017-07-04 12:25:00.168955+00:00 | 2017-07-04 12:25:00+00:00 | 2017-07-04 12:24:00.168955+00:00 | 59.992343 | 0.176612 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:16078 | 192.168.10.15 | 50181 | 50.63.243.230 | 80 | 6 | 4/7/2017 9:24 | 168955 | BENIGN | 16078 | True |


**Konteks EVE**

Jumlah event pada flow: `{"fileinfo": 2, "http": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 101296 | fileinfo | 2017-07-04T19:24:59.992253+0700 | tidak tersedia | False | {"hostname": "ocsp.godaddy.com", "url": "/", "http_method": "POST", "status": 200} |
| 101311 | http | 2017-07-04T19:25:00.060471+0700 | 0 | False | {"hostname": "ocsp.godaddy.com", "url": "/", "http_method": "POST", "status": 200} |
| 101322 | fileinfo | 2017-07-04T19:25:00.094081+0700 | tidak tersedia | False | {"hostname": "ocsp.godaddy.com", "url": "/", "http_method": "POST", "status": 200} |
| 147072 | flow | 2017-07-04T19:35:04.861651+0700 | tidak tersedia | False | {"start": "2017-07-04T19:24:59.823388+0700", "end": "2017-07-04T19:25:00.094081+0700", "state": "established", "pkts_toserver": 5, "pkts_toclient": 6} |


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 27. tuesday:37586 — FP

Alasan pemilihan: batas end, sesudah_atau_tepat, jarak=0.071602 detik, hari=tuesday

Alert asal: `data/eve_json/eve_tuesday.json`, baris **37586**. Waktu `2017-07-04T19:11:58.070784+0700` = `2017-07-04 12:11:58.070784+00:00` UTC.

Signature: **SURICATA STREAM CLOSEWAIT FIN out of window**. Tuple `216.58.219.194:80 ↔ 192.168.10.14:49810` (TCP). Flow `tuesday:795962244032737`, mulai `2017-07-04T19:09:54.971756+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210016:2`. pcap_cnt=`287383`, tx_id=`tidak tersedia`, app_proto=`http`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:4753 | BENIGN | 2017-07-04 12:11:00+00:00 | 2017-07-04 12:12:00.036479+00:00 | 2017-07-04 12:12:00+00:00 | 2017-07-04 12:11:00.036479+00:00 | 58.070784 | 1.965695 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tuesday-WorkingHours.pcap_ISCX.csv:4753 | 192.168.10.14 | 49810 | 216.58.219.194 | 80 | 6 | 4/7/2017 9:11 | 36479 | BENIGN | 4753 | True |


**Konteks EVE**

Jumlah event pada flow: `{"http": 6, "fileinfo": 6, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 27427 | http | 2017-07-04T19:09:55.095436+0700 | 0 | False | {"hostname": "pagead2.googlesyndication.com", "url": "/pagead/osd.js", "http_method": "GET", "status": 200} |
| 28181 | fileinfo | 2017-07-04T19:09:57.927545+0700 | tidak tersedia | False | {"hostname": "pagead2.googlesyndication.com", "url": "/pagead/osd.js", "http_method": "GET", "status": 200} |
| 28202 | http | 2017-07-04T19:09:57.996139+0700 | 1 | False | {"hostname": "pagead2.googlesyndication.com", "url": "/activeview?avi=BbimplIVbWb-tJseSMMaVnrAMAAAAABABOAHIAQnAAgLgAgDgBAGgBhbSCAUIgGEQAQ&cid=CAASEuRo6UPRzvweSHlnu2swUPB1iQ&id=osdim&ti=1&r=u&adk=2239038055&tt=595&bs=-12245933,-12245933&mtos=0,0,0,0,0&tos=0,0,0,0,0&p=0,0,0,728&mcvt=0&rs=3&ht=0&mc=-1&lte=-2&bas=0&bac=0&bos=1456,876&ps=-12245933,-12245933&ss=1440,900&pt=-1&deb=1-0-1-0-3--1&tvt=582&is=728,90&iframe_loc=http%3A%2F%2Ftpc.googlesyndication.com%2Fsafeframe%2F1-0-9%2Fhtml%2Fcontainer.html&avms=geo&uc=1&tgt=DIV&cl=1&cec=8&clc=0&cac=0&cd=728x95&dmsg=1", "http_method": "GET", "status": 200} |
| 28269 | fileinfo | 2017-07-04T19:09:58.476866+0700 | tidak tersedia | False | {"hostname": "pagead2.googlesyndication.com", "url": "/activeview?avi=BbimplIVbWb-tJseSMMaVnrAMAAAAABABOAHIAQnAAgLgAgDgBAGgBhbSCAUIgGEQAQ&cid=CAASEuRo6UPRzvweSHlnu2swUPB1iQ&id=osdim&ti=1&r=u&adk=2239038055&tt=595&bs=-12245933,-12245933&mtos=0,0,0,0,0&tos=0,0,0,0,0&p=0,0,0,728&mcvt=0&rs=3&ht=0&mc=-1&lte=-2&bas=0&bac=0&bos=1456,876&ps=-12245933,-12245933&ss=1440,900&pt=-1&deb=1-0-1-0-3--1&tvt=582&is=728,90&iframe_loc=http%3A%2F%2Ftpc.googlesyndication.com%2Fsafeframe%2F1-0-9%2Fhtml%2Fcontainer.html&avms=geo&uc=1&tgt=DIV&cl=1&cec=8&clc=0&cac=0&cd=728x95&dmsg=1", "http_method": "GET", "status": 200} |
| 28317 | http | 2017-07-04T19:09:58.596345+0700 | 2 | False | {"hostname": "pagead2.googlesyndication.com", "url": "/activeview?avi=B9xeIlIVbWcDMKYj7zgXDh4mYCgAAAAAQATgByAEJwAIC4AIA4AQBoAYW0ggFCIBhEAE&cid=CAASEuRoeu71FHmJi2OOqQlJPKtKyQ&id=osdim&ti=1&r=u&adk=2440969185&tt=825&bs=-12245933,-12245933&mtos=0,0,0,0,0&tos=0,0,0,0,0&p=0,0,0,300&mcvt=0&rs=3&ht=0&mc=-1&lte=-2&bas=0&bac=0&bos=1456,876&ps=-12245933,-12245933&ss=1440,900&pt=-1&deb=1-0-1-0-3--1&tvt=818&is=300,250&iframe_loc=http%3A%2F%2Ftpc.googlesyndication.com%2Fsafeframe%2F1-0-9%2Fhtml%2Fcontainer.html&avms=geo&uc=1&tgt=DIV&cl=1&cec=8&clc=0&cac=0&cd=300x255&dmsg=1", "http_method": "GET", "status": 200} |
| 29464 | fileinfo | 2017-07-04T19:10:01.769890+0700 | tidak tersedia | False | {"hostname": "pagead2.googlesyndication.com", "url": "/activeview?avi=B9xeIlIVbWcDMKYj7zgXDh4mYCgAAAAAQATgByAEJwAIC4AIA4AQBoAYW0ggFCIBhEAE&cid=CAASEuRoeu71FHmJi2OOqQlJPKtKyQ&id=osdim&ti=1&r=u&adk=2440969185&tt=825&bs=-12245933,-12245933&mtos=0,0,0,0,0&tos=0,0,0,0,0&p=0,0,0,300&mcvt=0&rs=3&ht=0&mc=-1&lte=-2&bas=0&bac=0&bos=1456,876&ps=-12245933,-12245933&ss=1440,900&pt=-1&deb=1-0-1-0-3--1&tvt=818&is=300,250&iframe_loc=http%3A%2F%2Ftpc.googlesyndication.com%2Fsafeframe%2F1-0-9%2Fhtml%2Fcontainer.html&avms=geo&uc=1&tgt=DIV&cl=1&cec=8&clc=0&cac=0&cd=300x255&dmsg=1", "http_method": "GET", "status": 200} |
| 89687 | flow | 2017-07-04T19:22:07.462928+0700 | tidak tersedia | False | {"start": "2017-07-04T19:09:54.971756+0700", "end": "2017-07-04T19:11:58.070784+0700", "state": "established", "pkts_toserver": 40, "pkts_toclient": 45} |


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 28. wednesday:34 — FP

Alasan pemilihan: hari=wednesday, status=FP

Alert asal: `data/eve_json/eve_wednesday.json`, baris **34**. Waktu `2017-07-05T18:42:48.570739+0700` = `2017-07-05 11:42:48.570739+00:00` UTC.

Signature: **SURICATA STREAM FIN out of window**. Tuple `192.168.10.17:49453 ↔ 192.168.10.3:389` (TCP). Flow `wednesday:197449638068777`, mulai `2017-07-05T18:42:48.570260+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210038:2`. pcap_cnt=`959`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:3 | BENIGN | 2017-07-05 11:42:00+00:00 | 2017-07-05 11:43:00.000479+00:00 | 2017-07-05 11:43:00+00:00 | 2017-07-05 11:42:00.000479+00:00 | 48.570739 | 11.42974 |
| Wednesday-workingHours.pcap_ISCX.csv:664703 | BENIGN | 2017-07-05 11:42:00+00:00 | 2017-07-05 11:43:00.000048+00:00 | 2017-07-05 11:43:00+00:00 | 2017-07-05 11:42:00.000048+00:00 | 48.570739 | 11.429309 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:3 | 192.168.10.17 | 49453 | 192.168.10.3 | 389 | 6 | 5/7/2017 8:42 | 479 | BENIGN | 3 | True |
| Wednesday-workingHours.pcap_ISCX.csv:664703 | 192.168.10.17 | 49453 | 192.168.10.3 | 389 | 6 | 5/7/2017 8:42 | 48 | BENIGN | 664703 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 2877 | flow | 2017-07-05T18:46:36.156398+0700 | tidak tersedia | False | {"start": "2017-07-05T18:42:48.570260+0700", "end": "2017-07-05T18:42:48.570788+0700", "state": "closed", "pkts_toserver": 12, "pkts_toclient": 8} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 29. wednesday:238965 — TP

Alasan pemilihan: hari=wednesday, status=TP; signature campuran, contoh TP; status=TP, kualitas=timestamp_tolerance

Alert asal: `data/eve_json/eve_wednesday.json`, baris **238965**. Waktu `2017-07-05T20:15:43.258970+0700` = `2017-07-05 13:15:43.258970+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid timestamp**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:34266` (TCP). Flow `wednesday:1390971574976161`, mulai `2017-07-05T20:15:40.258324+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `DoS Slowhttptest`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210044:2`. pcap_cnt=`6418814`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:69697 | DoS Slowhttptest | 2017-07-05 13:15:00+00:00 | 2017-07-05 13:17:47.680465+00:00 | 2017-07-05 13:16:00+00:00 | 2017-07-05 13:16:47.680465+00:00 | 43.25897 | 124.421495 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:69697 | 172.16.0.1 | 34266 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:15 | 107680465 | DoS Slowhttptest | 69697 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 248577 | flow | 2017-07-05T20:16:52.221685+0700 | tidak tersedia | False | {"start": "2017-07-05T20:15:40.258324+0700", "end": "2017-07-05T20:15:43.260694+0700", "state": "new", "pkts_toserver": 5, "pkts_toclient": 2} |


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 30. wednesday:1530 — UNRESOLVED

Alasan pemilihan: hari=wednesday, status=UNRESOLVED

Alert asal: `data/eve_json/eve_wednesday.json`, baris **1530**. Waktu `2017-07-05T18:44:26.509386+0700` = `2017-07-05 11:44:26.509386+00:00` UTC.

Signature: **SURICATA UDPv6 invalid checksum**. Tuple `fe80:0000:0000:0000:266e:96ff:fe4a:377a:8612 ↔ ff02:0000:0000:0000:0000:0000:0000:0001:8612` (UDP). Flow `wednesday:780423871234815`, mulai `2017-07-05T18:44:26.509386+0700`.

Keputusan tersimpan **UNRESOLVED**, alasan `tuple_not_in_ground_truth`, kualitas `none`, kandidat 0, label kandidat `tidak ada`. Tuple invalid: False.

Penjelasan keputusan: Tidak ditemukan pasangan tuple yang valid di GT untuk hari ini. Tidak ada dasar menetapkan serangan atau BENIGN.

Referensi rule GID:SID:rev = `1:2200078:2`. pcap_cnt=`26098`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

Tidak tersedia/tidak ada.


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

Tidak ada baris yang dapat dirujuk untuk tuple ini.


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 2818 | flow | 2017-07-05T18:46:34.131909+0700 | tidak tersedia | False | {"start": "2017-07-05T18:44:26.509386+0700", "end": "2017-07-05T18:44:26.519530+0700", "state": "new", "pkts_toserver": 2, "pkts_toclient": 0} |


**Putusan pencocokan:** Keputusan abstain konsisten dengan pembacaan ulang sumber; tidak ada kandidat valid untuk verifikasi interval secara terpisah. Ketiadaan pasangan bukan bukti trafik BENIGN.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 31. wednesday:424991 — TP

Alasan pemilihan: signature campuran, contoh TP

Alert asal: `data/eve_json/eve_wednesday.json`, baris **424991**. Waktu `2017-07-05T20:46:44.908554+0700` = `2017-07-05 13:46:44.908554+00:00` UTC.

Signature: **SURICATA STREAM 3way handshake SYNACK with wrong ack**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:58704` (TCP). Flow `wednesday:673009892803742`, mulai `2017-07-05T20:46:10.746521+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 3, label kandidat `DoS Hulk`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210007:2`. pcap_cnt=`7332527`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:126613 | DoS Hulk | 2017-07-05 13:46:00+00:00 | 2017-07-05 13:47:00.049788+00:00 | 2017-07-05 13:47:00+00:00 | 2017-07-05 13:46:00.049788+00:00 | 44.908554 | 15.141234 |
| Wednesday-workingHours.pcap_ISCX.csv:126721 | DoS Hulk | 2017-07-05 13:46:00+00:00 | 2017-07-05 13:47:34.260608+00:00 | 2017-07-05 13:47:00+00:00 | 2017-07-05 13:46:34.260608+00:00 | 44.908554 | 49.352054 |
| Wednesday-workingHours.pcap_ISCX.csv:136103 | DoS Hulk | 2017-07-05 13:46:00+00:00 | 2017-07-05 13:48:38.300688+00:00 | 2017-07-05 13:47:00+00:00 | 2017-07-05 13:47:38.300688+00:00 | 44.908554 | 113.392134 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:126613 | 172.16.0.1 | 58704 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:46 | 49788 | DoS Hulk | 126613 | True |
| Wednesday-workingHours.pcap_ISCX.csv:126721 | 172.16.0.1 | 58704 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:46 | 34260608 | DoS Hulk | 126721 | True |
| Wednesday-workingHours.pcap_ISCX.csv:136103 | 172.16.0.1 | 58704 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:46 | 98300688 | DoS Hulk | 136103 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 457079 | flow | 2017-07-05T20:47:47.308543+0700 | tidak tersedia | False | {"start": "2017-07-05T20:46:10.746521+0700", "end": "2017-07-05T20:46:45.080530+0700", "state": "new", "pkts_toserver": 15, "pkts_toclient": 11} |


**Putusan pencocokan:** 3 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 32. wednesday:345256 — TP

Alasan pemilihan: signature campuran, contoh TP

Alert asal: `data/eve_json/eve_wednesday.json`, baris **345256**. Waktu `2017-07-05T20:43:23.246316+0700` = `2017-07-05 13:43:23.246316+00:00` UTC.

Signature: **SURICATA STREAM 3way handshake wrong seq wrong ack**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:50930` (TCP). Flow `wednesday:1010429742762731`, mulai `2017-07-05T20:43:23.235259+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 3, label kandidat `DoS Hulk`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210010:2`. pcap_cnt=`6846270`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:74980 | DoS Hulk | 2017-07-05 13:43:00+00:00 | 2017-07-05 13:44:00.051544+00:00 | 2017-07-05 13:44:00+00:00 | 2017-07-05 13:43:00.051544+00:00 | 23.246316 | 36.805228 |
| Wednesday-workingHours.pcap_ISCX.csv:74993 | DoS Hulk | 2017-07-05 13:43:00+00:00 | 2017-07-05 13:44:00.000003+00:00 | 2017-07-05 13:44:00+00:00 | 2017-07-05 13:43:00.000003+00:00 | 23.246316 | 36.753687 |
| Wednesday-workingHours.pcap_ISCX.csv:76402 | DoS Hulk | 2017-07-05 13:43:00+00:00 | 2017-07-05 13:45:24.642134+00:00 | 2017-07-05 13:44:00+00:00 | 2017-07-05 13:44:24.642134+00:00 | 23.246316 | 121.395818 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:74980 | 172.16.0.1 | 50930 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:43 | 51544 | DoS Hulk | 74980 | True |
| Wednesday-workingHours.pcap_ISCX.csv:74993 | 172.16.0.1 | 50930 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:43 | 3 | DoS Hulk | 74993 | True |
| Wednesday-workingHours.pcap_ISCX.csv:76402 | 172.16.0.1 | 50930 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:43 | 84642134 | DoS Hulk | 76402 | True |


**Konteks EVE**

Jumlah event pada flow: `{"fileinfo": 1, "http": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 355941 | fileinfo | 2017-07-05T20:44:30.275552+0700 | tidak tersedia | False | {"hostname": "205.174.165.68", "url": "/?HTZSIRMHSV=QPHEKI", "http_method": "GET", "status": 200} |
| 355942 | http | 2017-07-05T20:44:30.275552+0700 | 0 | False | {"hostname": "205.174.165.68", "url": "/?HTZSIRMHSV=QPHEKI", "http_method": "GET", "status": 200} |
| 355943 | flow | 2017-07-05T20:44:30.275552+0700 | tidak tersedia | False | {"start": "2017-07-05T20:43:23.235259+0700", "end": "2017-07-05T20:43:23.311234+0700", "state": "closed", "pkts_toserver": 7, "pkts_toclient": 7} |


**Putusan pencocokan:** 3 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 33. wednesday:927858 — TP

Alasan pemilihan: signature campuran, contoh TP

Alert asal: `data/eve_json/eve_wednesday.json`, baris **927858**. Waktu `2017-07-05T21:17:29.958510+0700` = `2017-07-05 14:17:29.958510+00:00` UTC.

Signature: **SURICATA STREAM FIN2 FIN with wrong seq**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:39604` (TCP). Flow `wednesday:1501108347109624`, mulai `2017-07-05T21:14:13.480576+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `DoS GoldenEye`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210035:2`. pcap_cnt=`10088999`, tx_id=`tidak tersedia`, app_proto=`http`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:612660 | DoS GoldenEye | 2017-07-05 14:17:00+00:00 | 2017-07-05 14:18:05.002298+00:00 | 2017-07-05 14:18:00+00:00 | 2017-07-05 14:17:05.002298+00:00 | 29.95851 | 35.043788 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:612660 | 172.16.0.1 | 39604 | 192.168.10.50 | 80 | 6 | 5/7/2017 11:17 | 5002298 | DoS GoldenEye | 612660 | True |


**Konteks EVE**

Jumlah event pada flow: `{"http": 1, "fileinfo": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 919550 | http | 2017-07-05T21:14:20.437641+0700 | 0 | False | {"hostname": "205.174.165.68", "url": "/?DJTW=QsvsSgBC&Twi7o=YHdFwgeRJJAhUn4mMk&Sap7vMAqc=AYWjWFq15vIn3YB", "http_method": "GET", "status": 200} |
| 920358 | fileinfo | 2017-07-05T21:14:25.434472+0700 | tidak tersedia | False | {"hostname": "205.174.165.68", "url": "/?DJTW=QsvsSgBC&Twi7o=YHdFwgeRJJAhUn4mMk&Sap7vMAqc=AYWjWFq15vIn3YB", "http_method": "GET", "status": 200} |
| 959678 | flow | 2017-07-05T21:27:37.305894+0700 | tidak tersedia | False | {"start": "2017-07-05T21:14:13.480576+0700", "end": "2017-07-05T21:17:29.998386+0700", "state": "established", "pkts_toserver": 16, "pkts_toclient": 9} |


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 34. wednesday:345631 — TP

Alasan pemilihan: signature campuran, contoh TP

Alert asal: `data/eve_json/eve_wednesday.json`, baris **345631**. Waktu `2017-07-05T20:43:24.259219+0700` = `2017-07-05 13:43:24.259219+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid ack**. Tuple `172.16.0.1:53420 ↔ 192.168.10.50:80` (TCP). Flow `wednesday:1279111380574638`, mulai `2017-07-05T20:43:24.101208+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `DoS Hulk`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210045:2`. pcap_cnt=`6860318`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:77265 | DoS Hulk | 2017-07-05 13:43:00+00:00 | 2017-07-05 13:44:00.145513+00:00 | 2017-07-05 13:44:00+00:00 | 2017-07-05 13:43:00.145513+00:00 | 24.259219 | 35.886294 |
| Wednesday-workingHours.pcap_ISCX.csv:78974 | DoS Hulk | 2017-07-05 13:43:00+00:00 | 2017-07-05 13:45:40.031615+00:00 | 2017-07-05 13:44:00+00:00 | 2017-07-05 13:44:40.031615+00:00 | 24.259219 | 135.772396 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:77265 | 172.16.0.1 | 53420 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:43 | 145513 | DoS Hulk | 77265 | True |
| Wednesday-workingHours.pcap_ISCX.csv:78974 | 172.16.0.1 | 53420 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:43 | 100031615 | DoS Hulk | 78974 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 2}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 345520 | flow | 2017-07-05T20:43:24.101208+0700 | tidak tersedia | False | {"start": "2017-07-05T20:43:24.101208+0700", "end": "2017-07-05T20:43:24.101208+0700", "state": "new", "pkts_toserver": 1, "pkts_toclient": 0} |
| 351353 | flow | 2017-07-05T20:44:30.217822+0700 | tidak tersedia | False | {"start": "2017-07-05T20:43:24.101208+0700", "end": "2017-07-05T20:43:24.259219+0700", "state": "new", "pkts_toserver": 8, "pkts_toclient": 5} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 35. wednesday:345632 — TP

Alasan pemilihan: signature campuran, contoh TP

Alert asal: `data/eve_json/eve_wednesday.json`, baris **345632**. Waktu `2017-07-05T20:43:24.259219+0700` = `2017-07-05 13:43:24.259219+00:00` UTC.

Signature: **SURICATA STREAM SHUTDOWN RST invalid ack**. Tuple `172.16.0.1:53420 ↔ 192.168.10.50:80` (TCP). Flow `wednesday:1279111380574638`, mulai `2017-07-05T20:43:24.101208+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `DoS Hulk`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210046:2`. pcap_cnt=`6860318`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:77265 | DoS Hulk | 2017-07-05 13:43:00+00:00 | 2017-07-05 13:44:00.145513+00:00 | 2017-07-05 13:44:00+00:00 | 2017-07-05 13:43:00.145513+00:00 | 24.259219 | 35.886294 |
| Wednesday-workingHours.pcap_ISCX.csv:78974 | DoS Hulk | 2017-07-05 13:43:00+00:00 | 2017-07-05 13:45:40.031615+00:00 | 2017-07-05 13:44:00+00:00 | 2017-07-05 13:44:40.031615+00:00 | 24.259219 | 135.772396 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:77265 | 172.16.0.1 | 53420 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:43 | 145513 | DoS Hulk | 77265 | True |
| Wednesday-workingHours.pcap_ISCX.csv:78974 | 172.16.0.1 | 53420 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:43 | 100031615 | DoS Hulk | 78974 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 2}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 345520 | flow | 2017-07-05T20:43:24.101208+0700 | tidak tersedia | False | {"start": "2017-07-05T20:43:24.101208+0700", "end": "2017-07-05T20:43:24.101208+0700", "state": "new", "pkts_toserver": 1, "pkts_toclient": 0} |
| 351353 | flow | 2017-07-05T20:44:30.217822+0700 | tidak tersedia | False | {"start": "2017-07-05T20:43:24.101208+0700", "end": "2017-07-05T20:43:24.259219+0700", "state": "new", "pkts_toserver": 8, "pkts_toclient": 5} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 36. wednesday:390764 — TP

Alasan pemilihan: status=TP, kualitas=interval_core

Alert asal: `data/eve_json/eve_wednesday.json`, baris **390764**. Waktu `2017-07-05T20:45:37.485461+0700` = `2017-07-05 13:45:37.485461+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid timestamp**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:37754` (TCP). Flow `wednesday:344626014881827`, mulai `2017-07-05T20:45:37.473455+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `interval_core`, kandidat 2, label kandidat `DoS Hulk`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210044:2`. pcap_cnt=`7165682`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:93066 | DoS Hulk | 2017-07-05 13:44:00+00:00 | 2017-07-05 13:46:37.617958+00:00 | 2017-07-05 13:45:00+00:00 | 2017-07-05 13:45:37.617958+00:00 | 97.485461 | 60.132497 |
| Wednesday-workingHours.pcap_ISCX.csv:120273 | DoS Hulk | 2017-07-05 13:45:00+00:00 | 2017-07-05 13:47:39.328782+00:00 | 2017-07-05 13:46:00+00:00 | 2017-07-05 13:46:39.328782+00:00 | 37.485461 | 121.843321 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:93066 | 172.16.0.1 | 37754 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:44 | 97617958 | DoS Hulk | 93066 | True |
| Wednesday-workingHours.pcap_ISCX.csv:120273 | 172.16.0.1 | 37754 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:45 | 99328782 | DoS Hulk | 120273 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 417490 | flow | 2017-07-05T20:46:39.104358+0700 | tidak tersedia | False | {"start": "2017-07-05T20:45:37.473455+0700", "end": "2017-07-05T20:45:37.635446+0700", "state": "new", "pkts_toserver": 8, "pkts_toclient": 5} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 37. wednesday:1397851 — FP

Alasan pemilihan: batas start, sesudah_atau_tepat, jarak=0.003169 detik, hari=wednesday

Alert asal: `data/eve_json/eve_wednesday.json`, baris **1397851**. Waktu `2017-07-06T00:49:00.003169+0700` = `2017-07-05 17:49:00.003169+00:00` UTC.

Signature: **ET DNS Query for .to TLD**. Tuple `192.168.10.15:50769 ↔ 192.168.10.3:53` (UDP). Flow `wednesday:1139514088178982`, mulai `2017-07-06T00:49:00.003169+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2027757:5`. pcap_cnt=`12181083`, tx_id=`0`, app_proto=`dns`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:539510 | BENIGN | 2017-07-05 17:49:00+00:00 | 2017-07-05 17:50:00.060600+00:00 | 2017-07-05 17:50:00+00:00 | 2017-07-05 17:49:00.060600+00:00 | 0.003169 | 60.057431 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:539510 | 192.168.10.15 | 50769 | 192.168.10.3 | 53 | 17 | 5/7/2017 2:49 | 60600 | BENIGN | 539510 | True |


**Konteks EVE**

Jumlah event pada flow: `{"dns": 6, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 1397852 | dns | 2017-07-06T00:49:00.003169+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 1397854 | dns | 2017-07-06T00:49:00.003172+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 1397861 | dns | 2017-07-06T00:49:00.033258+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 1411624 | flow | 2017-07-06T00:54:15.654984+0700 | tidak tersedia | False | {"start": "2017-07-06T00:49:00.003169+0700", "end": "2017-07-06T00:49:00.063769+0700", "state": "established", "pkts_toserver": 4, "pkts_toclient": 2} |

Metadata rule yang tersedia (bukan isi rule): `{"affected_product": ["Any"], "attack_target": ["Client_Endpoint"], "confidence": ["High"], "created_at": ["2019_07_26"], "deployment": ["Perimeter"], "signature_severity": ["Informational"], "updated_at": ["2020_09_17"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 38. wednesday:837389 — TP

Alasan pemilihan: batas end, sebelum, jarak=0.003242 detik, hari=wednesday

Alert asal: `data/eve_json/eve_wednesday.json`, baris **837389**. Waktu `2017-07-05T21:00:24.744825+0700` = `2017-07-05 14:00:24.744825+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid timestamp**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:52884` (TCP). Flow `wednesday:202140075101065`, mulai `2017-07-05T21:00:24.571352+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 3, label kandidat `DoS Hulk`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210044:2`. pcap_cnt=`9406001`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:298032 | DoS Hulk | 2017-07-05 13:58:00+00:00 | 2017-07-05 14:00:24.748067+00:00 | 2017-07-05 13:59:00+00:00 | 2017-07-05 13:59:24.748067+00:00 | 144.744825 | 0.003242 |
| Wednesday-workingHours.pcap_ISCX.csv:326497 | DoS Hulk | 2017-07-05 14:00:00+00:00 | 2017-07-05 14:01:00.000006+00:00 | 2017-07-05 14:01:00+00:00 | 2017-07-05 14:00:00.000006+00:00 | 24.744825 | 35.255181 |
| Wednesday-workingHours.pcap_ISCX.csv:327538 | DoS Hulk | 2017-07-05 14:00:00+00:00 | 2017-07-05 14:01:00.012994+00:00 | 2017-07-05 14:01:00+00:00 | 2017-07-05 14:00:00.012994+00:00 | 24.744825 | 35.268169 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:298032 | 172.16.0.1 | 52884 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:58 | 84748067 | DoS Hulk | 298032 | True |
| Wednesday-workingHours.pcap_ISCX.csv:326497 | 172.16.0.1 | 52884 | 192.168.10.50 | 80 | 6 | 5/7/2017 11:00 | 6 | DoS Hulk | 326497 | True |
| Wednesday-workingHours.pcap_ISCX.csv:327538 | 172.16.0.1 | 52884 | 192.168.10.50 | 80 | 6 | 5/7/2017 11:00 | 12994 | DoS Hulk | 327538 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 869099 | flow | 2017-07-05T21:01:27.116659+0700 | tidak tersedia | False | {"start": "2017-07-05T21:00:24.571352+0700", "end": "2017-07-05T21:00:24.770352+0700", "state": "new", "pkts_toserver": 7, "pkts_toclient": 5} |


**Putusan pencocokan:** 3 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 39. wednesday:433835 — TP

Alasan pemilihan: batas core_start, sebelum, jarak=0.011734 detik, hari=wednesday

Alert asal: `data/eve_json/eve_wednesday.json`, baris **433835**. Waktu `2017-07-05T20:46:59.988266+0700` = `2017-07-05 13:46:59.988266+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid timestamp**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:33354` (TCP). Flow `wednesday:1109313918077080`, mulai `2017-07-05T20:46:59.979178+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 3, label kandidat `DoS Hulk`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210044:2`. pcap_cnt=`7356425`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:117217 | DoS Hulk | 2017-07-05 13:45:00+00:00 | 2017-07-05 13:47:38.360668+00:00 | 2017-07-05 13:46:00+00:00 | 2017-07-05 13:46:38.360668+00:00 | 119.988266 | 38.372402 |
| Wednesday-workingHours.pcap_ISCX.csv:137212 | DoS Hulk | 2017-07-05 13:46:00+00:00 | 2017-07-05 13:47:00.000189+00:00 | 2017-07-05 13:47:00+00:00 | 2017-07-05 13:46:00.000189+00:00 | 59.988266 | 0.011923 |
| Wednesday-workingHours.pcap_ISCX.csv:137525 | DoS Hulk | 2017-07-05 13:46:00+00:00 | 2017-07-05 13:48:25.068282+00:00 | 2017-07-05 13:47:00+00:00 | 2017-07-05 13:47:25.068282+00:00 | 59.988266 | 85.080016 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:117217 | 172.16.0.1 | 33354 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:45 | 98360668 | DoS Hulk | 117217 | True |
| Wednesday-workingHours.pcap_ISCX.csv:137212 | 172.16.0.1 | 33354 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:46 | 189 | DoS Hulk | 137212 | True |
| Wednesday-workingHours.pcap_ISCX.csv:137525 | 172.16.0.1 | 33354 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:46 | 85068282 | DoS Hulk | 137525 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 459840 | flow | 2017-07-05T20:48:06.717669+0700 | tidak tersedia | False | {"start": "2017-07-05T20:46:59.979178+0700", "end": "2017-07-05T20:46:59.992119+0700", "state": "new", "pkts_toserver": 7, "pkts_toclient": 6} |


**Putusan pencocokan:** 3 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 40. wednesday:390799 — TP

Alasan pemilihan: batas core_end, sesudah_atau_tepat, jarak=0.004030 detik, hari=wednesday

Alert asal: `data/eve_json/eve_wednesday.json`, baris **390799**. Waktu `2017-07-05T20:45:37.621988+0700` = `2017-07-05 13:45:37.621988+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid timestamp**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:37754` (TCP). Flow `wednesday:344626014881827`, mulai `2017-07-05T20:45:37.473455+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `DoS Hulk`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210044:2`. pcap_cnt=`7167718`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:93066 | DoS Hulk | 2017-07-05 13:44:00+00:00 | 2017-07-05 13:46:37.617958+00:00 | 2017-07-05 13:45:00+00:00 | 2017-07-05 13:45:37.617958+00:00 | 97.621988 | 59.99597 |
| Wednesday-workingHours.pcap_ISCX.csv:120273 | DoS Hulk | 2017-07-05 13:45:00+00:00 | 2017-07-05 13:47:39.328782+00:00 | 2017-07-05 13:46:00+00:00 | 2017-07-05 13:46:39.328782+00:00 | 37.621988 | 121.706794 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:93066 | 172.16.0.1 | 37754 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:44 | 97617958 | DoS Hulk | 93066 | True |
| Wednesday-workingHours.pcap_ISCX.csv:120273 | 172.16.0.1 | 37754 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:45 | 99328782 | DoS Hulk | 120273 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 417490 | flow | 2017-07-05T20:46:39.104358+0700 | tidak tersedia | False | {"start": "2017-07-05T20:45:37.473455+0700", "end": "2017-07-05T20:45:37.635446+0700", "state": "new", "pkts_toserver": 8, "pkts_toclient": 5} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 41. wednesday:794997 — TP

Alasan pemilihan: batas start, sebelum, jarak=0.009182 detik, hari=wednesday

Alert asal: `data/eve_json/eve_wednesday.json`, baris **794997**. Waktu `2017-07-05T20:58:59.990818+0700` = `2017-07-05 13:58:59.990818+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid timestamp**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:54548` (TCP). Flow `wednesday:1103190195510083`, mulai `2017-07-05T20:58:59.977752+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `DoS Hulk`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210044:2`. pcap_cnt=`9144130`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:279234 | DoS Hulk | 2017-07-05 13:57:00+00:00 | 2017-07-05 13:59:23.462145+00:00 | 2017-07-05 13:58:00+00:00 | 2017-07-05 13:58:23.462145+00:00 | 119.990818 | 23.471327 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:279234 | 172.16.0.1 | 54548 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:57 | 83462145 | DoS Hulk | 279234 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 826407 | flow | 2017-07-05T21:00:02.072324+0700 | tidak tersedia | False | {"start": "2017-07-05T20:58:59.977752+0700", "end": "2017-07-05T20:59:00.140733+0700", "state": "new", "pkts_toserver": 6, "pkts_toclient": 4} |


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 42. wednesday:474665 — TP

Alasan pemilihan: batas core_end, sebelum, jarak=0.009279 detik, hari=wednesday

Alert asal: `data/eve_json/eve_wednesday.json`, baris **474665**. Waktu `2017-07-05T20:48:25.053829+0700` = `2017-07-05 13:48:25.053829+00:00` UTC.

Signature: **SURICATA STREAM 3way handshake wrong seq wrong ack**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:33606` (TCP). Flow `wednesday:456295487949613`, mulai `2017-07-05T20:48:25.040703+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `interval_core`, kandidat 3, label kandidat `DoS Hulk`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210010:2`. pcap_cnt=`7571573`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:138238 | DoS Hulk | 2017-07-05 13:47:00+00:00 | 2017-07-05 13:49:25.063108+00:00 | 2017-07-05 13:48:00+00:00 | 2017-07-05 13:48:25.063108+00:00 | 85.053829 | 60.009279 |
| Wednesday-workingHours.pcap_ISCX.csv:157700 | DoS Hulk | 2017-07-05 13:48:00+00:00 | 2017-07-05 13:49:00.000003+00:00 | 2017-07-05 13:49:00+00:00 | 2017-07-05 13:48:00.000003+00:00 | 25.053829 | 34.946174 |
| Wednesday-workingHours.pcap_ISCX.csv:158156 | DoS Hulk | 2017-07-05 13:48:00+00:00 | 2017-07-05 13:50:39.150644+00:00 | 2017-07-05 13:49:00+00:00 | 2017-07-05 13:49:39.150644+00:00 | 25.053829 | 134.096815 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:138238 | 172.16.0.1 | 33606 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:47 | 85063108 | DoS Hulk | 138238 | True |
| Wednesday-workingHours.pcap_ISCX.csv:157700 | 172.16.0.1 | 33606 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:48 | 3 | DoS Hulk | 157700 | True |
| Wednesday-workingHours.pcap_ISCX.csv:158156 | 172.16.0.1 | 33606 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:48 | 99150644 | DoS Hulk | 158156 | True |


**Konteks EVE**

Jumlah event pada flow: `{"fileinfo": 1, "http": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 504607 | fileinfo | 2017-07-05T20:49:30.927638+0700 | tidak tersedia | False | {"hostname": "205.174.165.68", "url": "/?GFRT=ABSXBO", "http_method": "GET", "status": 200} |
| 504608 | http | 2017-07-05T20:49:30.927638+0700 | 0 | False | {"hostname": "205.174.165.68", "url": "/?GFRT=ABSXBO", "http_method": "GET", "status": 200} |
| 504609 | flow | 2017-07-05T20:49:30.927638+0700 | tidak tersedia | False | {"start": "2017-07-05T20:48:25.040703+0700", "end": "2017-07-05T20:48:25.212700+0700", "state": "closed", "pkts_toserver": 7, "pkts_toclient": 7} |


**Putusan pencocokan:** 3 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 43. wednesday:1370964 — FP

Alasan pemilihan: batas core_start, sesudah_atau_tepat, jarak=0.007458 detik, hari=wednesday

Alert asal: `data/eve_json/eve_wednesday.json`, baris **1370964**. Waktu `2017-07-06T00:39:00.007458+0700` = `2017-07-05 17:39:00.007458+00:00` UTC.

Signature: **SURICATA STREAM CLOSEWAIT FIN out of window**. Tuple `172.217.10.3:443 ↔ 192.168.10.8:56449` (TCP). Flow `wednesday:2038773243684494`, mulai `2017-07-06T00:30:31.015936+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210016:2`. pcap_cnt=`12065609`, tx_id=`tidak tersedia`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:427855 | BENIGN | 2017-07-05 17:38:00+00:00 | 2017-07-05 17:39:04.382702+00:00 | 2017-07-05 17:39:00+00:00 | 2017-07-05 17:38:04.382702+00:00 | 60.007458 | 4.375244 |
| Wednesday-workingHours.pcap_ISCX.csv:427849 | BENIGN | 2017-07-05 17:39:00+00:00 | 2017-07-05 17:40:00.000016+00:00 | 2017-07-05 17:40:00+00:00 | 2017-07-05 17:39:00.000016+00:00 | 0.007458 | 59.992558 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:427849 | 192.168.10.8 | 56449 | 172.217.10.3 | 443 | 6 | 5/7/2017 2:39 | 16 | BENIGN | 427849 | True |
| Wednesday-workingHours.pcap_ISCX.csv:427855 | 192.168.10.8 | 56449 | 172.217.10.3 | 443 | 6 | 5/7/2017 2:38 | 4382702 | BENIGN | 427855 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 1316557 | tls | 2017-07-06T00:30:31.090848+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 1398136 | flow | 2017-07-06T00:49:04.974359+0700 | tidak tersedia | False | {"start": "2017-07-06T00:30:31.015936+0700", "end": "2017-07-06T00:39:00.007458+0700", "state": "established", "pkts_toserver": 43, "pkts_toclient": 45} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 44. wednesday:624003 — TP

Alasan pemilihan: batas end, sesudah_atau_tepat, jarak=0.000941 detik, hari=wednesday

Alert asal: `data/eve_json/eve_wednesday.json`, baris **624003**. Waktu `2017-07-05T20:53:26.061259+0700` = `2017-07-05 13:53:26.061259+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid timestamp**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:38628` (TCP). Flow `wednesday:1417487262211672`, mulai `2017-07-05T20:53:25.854322+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `DoS Hulk`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210044:2`. pcap_cnt=`8258714`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:223592 | DoS Hulk | 2017-07-05 13:53:00+00:00 | 2017-07-05 13:54:00.000966+00:00 | 2017-07-05 13:54:00+00:00 | 2017-07-05 13:53:00.000966+00:00 | 26.061259 | 33.939707 |
| Wednesday-workingHours.pcap_ISCX.csv:224028 | DoS Hulk | 2017-07-05 13:53:00+00:00 | 2017-07-05 13:55:38.398941+00:00 | 2017-07-05 13:54:00+00:00 | 2017-07-05 13:54:38.398941+00:00 | 26.061259 | 132.337682 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Wednesday-workingHours.pcap_ISCX.csv:223592 | 172.16.0.1 | 38628 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:53 | 966 | DoS Hulk | 223592 | True |
| Wednesday-workingHours.pcap_ISCX.csv:224028 | 172.16.0.1 | 38628 | 192.168.10.50 | 80 | 6 | 5/7/2017 10:53 | 98398941 | DoS Hulk | 224028 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 655145 | flow | 2017-07-05T20:54:27.679340+0700 | tidak tersedia | False | {"start": "2017-07-05T20:53:25.854322+0700", "end": "2017-07-05T20:53:26.085281+0700", "state": "new", "pkts_toserver": 9, "pkts_toclient": 6} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 45. thursday:90 — FP

Alasan pemilihan: hari=thursday, status=FP

Alert asal: `data/eve_json/eve_thursday.json`, baris **90**. Waktu `2017-07-06T19:00:43.226976+0700` = `2017-07-06 12:00:43.226976+00:00` UTC.

Signature: **SURICATA Kerberos 5 weak encryption parameters**. Tuple `192.168.10.3:88 ↔ 192.168.10.19:35586` (UDP). Flow `thursday:914438214347181`, mulai `2017-07-06T19:00:43.212909+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2226001:1`. pcap_cnt=`932`, tx_id=`2`, app_proto=`krb5`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv:44 | BENIGN | 2017-07-06 12:00:00+00:00 | 2017-07-06 12:01:00.014114+00:00 | 2017-07-06 12:01:00+00:00 | 2017-07-06 12:00:00.014114+00:00 | 43.226976 | 16.787138 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv:44 | 192.168.10.19 | 35586 | 192.168.10.3 | 88 | 17 | 6/7/2017 9:00 | 14114 | BENIGN | 44 | True |


**Konteks EVE**

Jumlah event pada flow: `{"krb5": 4, "anomaly": 2, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 88 | krb5 | 2017-07-06T19:00:43.212909+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 89 | krb5 | 2017-07-06T19:00:43.212958+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 91 | anomaly | 2017-07-06T19:00:43.226976+0700 | 2 | True | Detail ada pada JSONL sampel. |
| 92 | krb5 | 2017-07-06T19:00:43.226976+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 94 | anomaly | 2017-07-06T19:00:43.227023+0700 | 3 | False | Detail ada pada JSONL sampel. |
| 16049 | flow | 2017-07-06T19:10:22.356670+0700 | tidak tersedia | False | {"start": "2017-07-06T19:00:43.212909+0700", "end": "2017-07-06T19:00:43.227023+0700", "state": "established", "pkts_toserver": 2, "pkts_toclient": 2} |


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 46. thursday:682418 — TP

Alasan pemilihan: hari=thursday, status=TP

Alert asal: `data/eve_json/eve_thursday.json`, baris **682418**. Waktu `2017-07-07T00:19:45.213311+0700` = `2017-07-06 17:19:45.213311+00:00` UTC.

Signature: **ET MALWARE Win32/Suspected Reverse Shell Connection**. Tuple `192.168.10.8:53966 ↔ 205.174.165.73:444` (TCP). Flow `thursday:1787300451412229`, mulai `2017-07-07T00:19:02.547210+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `Infiltration`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2034945:2`. pcap_cnt=`6669165`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:66385 | Infiltration | 2017-07-06 17:19:00+00:00 | 2017-07-06 17:20:42.664070+00:00 | 2017-07-06 17:20:00+00:00 | 2017-07-06 17:19:42.664070+00:00 | 45.213311 | 57.450759 |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:68412 | Infiltration | 2017-07-06 17:19:00+00:00 | 2017-07-06 17:20:00.002030+00:00 | 2017-07-06 17:20:00+00:00 | 2017-07-06 17:19:00.002030+00:00 | 45.213311 | 14.788719 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:66385 | 192.168.10.8 | 53966 | 205.174.165.73 | 444 | 6 | 6/7/2017 2:19 | 42664070 | Infiltration | 66385 | True |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:68412 | 192.168.10.8 | 53966 | 205.174.165.73 | 444 | 6 | 6/7/2017 2:19 | 2030 | Infiltration | 68412 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 684793 | flow | 2017-07-07T00:21:07.431988+0700 | tidak tersedia | False | {"start": "2017-07-07T00:19:02.547210+0700", "end": "2017-07-07T00:19:45.213311+0700", "state": "closed", "pkts_toserver": 7, "pkts_toclient": 6} |

Metadata rule yang tersedia (bukan isi rule): `{"attack_target": ["Client_Endpoint"], "confidence": ["Medium"], "created_at": ["2022_01_19"], "deployment": ["Perimeter"], "signature_severity": ["Major"], "tag": ["Description_Generated_By_Proofpoint_Nexus"], "updated_at": ["2023_12_26"]}`.


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 47. thursday:498 — UNRESOLVED

Alasan pemilihan: hari=thursday, status=UNRESOLVED

Alert asal: `data/eve_json/eve_thursday.json`, baris **498**. Waktu `2017-07-06T19:00:53.219323+0700` = `2017-07-06 12:00:53.219323+00:00` UTC.

Signature: **SURICATA FRAG IPv4 Fragmentation overlap**. Tuple `192.168.10.12:0 ↔ 192.168.10.3:0` (UDP). Flow `thursday:498`, mulai ``.

Keputusan tersimpan **UNRESOLVED**, alasan `tuple_not_in_ground_truth`, kualitas `none`, kandidat 0, label kandidat `tidak ada`. Tuple invalid: False.

Penjelasan keputusan: Tidak ditemukan pasangan tuple yang valid di GT untuk hari ini. Tidak ada dasar menetapkan serangan atau BENIGN.

Referensi rule GID:SID:rev = `1:2200070:2`. pcap_cnt=`1927`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

Tidak tersedia/tidak ada.


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

Tidak ada baris yang dapat dirujuk untuk tuple ini.


**Konteks EVE**

Jumlah event pada flow: `{}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

Tidak ada event konteks yang tersedia.


**Putusan pencocokan:** Keputusan abstain konsisten dengan pembacaan ulang sumber; tidak ada kandidat valid untuk verifikasi interval secara terpisah. Ketiadaan pasangan bukan bukti trafik BENIGN.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 48. thursday:723498 — UNRESOLVED

Alasan pemilihan: alasan=unsupported_or_missing_tuple

Alert asal: `data/eve_json/eve_thursday.json`, baris **723498**. Waktu `2017-07-07T00:33:43.205697+0700` = `2017-07-06 17:33:43.205697+00:00` UTC.

Signature: **SURICATA ICMPv4 unknown code**. Tuple `192.168.10.8:0 ↔ 192.168.10.5:0` (ICMP). Flow `thursday:2009363366462186`, mulai `2017-07-07T00:33:43.205697+0700`.

Keputusan tersimpan **UNRESOLVED**, alasan `unsupported_or_missing_tuple`, kualitas `none`, kandidat 0, label kandidat `tidak ada`. Tuple invalid: False.

Penjelasan keputusan: Protokol atau metadata endpoint tidak dapat dicocokkan dengan tuple TCP/UDP; tidak dipaksa menjadi FP.

Referensi rule GID:SID:rev = `1:2200025:2`. pcap_cnt=`6898719`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

Tidak tersedia/tidak ada.


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

Tidak ada baris yang dapat dirujuk untuk tuple ini.


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 728626 | flow | 2017-07-07T00:34:14.096896+0700 | tidak tersedia | False | {"start": "2017-07-07T00:33:43.205697+0700", "end": "2017-07-07T00:33:43.961138+0700", "state": "new", "pkts_toserver": 16, "pkts_toclient": 0} |


**Putusan pencocokan:** Keputusan abstain konsisten dengan pembacaan ulang sumber; tidak ada kandidat valid untuk verifikasi interval secara terpisah. Ketiadaan pasangan bukan bukti trafik BENIGN.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 49. thursday:694882 — TP

Alasan pemilihan: flow signature dominan thursday:289749408806762

Alert asal: `data/eve_json/eve_thursday.json`, baris **694882**. Waktu `2017-07-07T00:28:51.519745+0700` = `2017-07-06 17:28:51.519745+00:00` UTC.

Signature: **ET MALWARE Windows Microsoft Windows DOS prompt command Error not recognized**. Tuple `192.168.10.8:54119 ↔ 205.174.165.73:444` (TCP). Flow `thursday:289749408806762`, mulai `2017-07-07T00:28:33.132998+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `Infiltration`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2023207:1`. pcap_cnt=`6755470`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:72583 | Infiltration | 2017-07-06 17:28:00+00:00 | 2017-07-06 17:30:59.991834+00:00 | 2017-07-06 17:29:00+00:00 | 2017-07-06 17:29:59.991834+00:00 | 51.519745 | 128.472089 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:72583 | 192.168.10.8 | 54119 | 205.174.165.73 | 444 | 6 | 6/7/2017 2:28 | 119991834 | Infiltration | 72583 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 756121 | flow | 2017-07-07T00:41:46.018969+0700 | tidak tersedia | False | {"start": "2017-07-07T00:28:33.132998+0700", "end": "2017-07-07T00:40:33.631536+0700", "state": "closed", "pkts_toserver": 18284, "pkts_toclient": 18287} |

Metadata rule yang tersedia (bukan isi rule): `{"affected_product": ["Windows_XP_Vista_7_8_10_Server_32_64_Bit"], "attack_target": ["Client_and_Server"], "confidence": ["High"], "created_at": ["2016_09_15"], "deployment": ["Datacenter", "Perimeter"], "performance_impact": ["Low"], "signature_severity": ["Critical"], "updated_at": ["2019_07_26"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 50. thursday:707287 — TP

Alasan pemilihan: flow signature dominan thursday:496297975838032

Alert asal: `data/eve_json/eve_thursday.json`, baris **707287**. Waktu `2017-07-07T00:31:09.252184+0700` = `2017-07-06 17:31:09.252184+00:00` UTC.

Signature: **ET MALWARE Windows Microsoft Windows DOS prompt command Error not recognized**. Tuple `192.168.10.8:54131 ↔ 205.174.165.73:444` (TCP). Flow `thursday:496297975838032`, mulai `2017-07-07T00:30:57.050017+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `interval_core`, kandidat 1, label kandidat `Infiltration`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2023207:1`. pcap_cnt=`6811167`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:75041 | Infiltration | 2017-07-06 17:30:00+00:00 | 2017-07-06 17:32:59.974830+00:00 | 2017-07-06 17:31:00+00:00 | 2017-07-06 17:31:59.974830+00:00 | 69.252184 | 110.722646 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:75041 | 192.168.10.8 | 54131 | 205.174.165.73 | 444 | 6 | 6/7/2017 2:30 | 119974830 | Infiltration | 75041 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 755718 | flow | 2017-07-07T00:41:31.669689+0700 | tidak tersedia | False | {"start": "2017-07-07T00:30:57.050017+0700", "end": "2017-07-07T00:40:29.589526+0700", "state": "closed", "pkts_toserver": 11093, "pkts_toclient": 11094} |

Metadata rule yang tersedia (bukan isi rule): `{"affected_product": ["Windows_XP_Vista_7_8_10_Server_32_64_Bit"], "attack_target": ["Client_and_Server"], "confidence": ["High"], "created_at": ["2016_09_15"], "deployment": ["Datacenter", "Perimeter"], "performance_impact": ["Low"], "signature_severity": ["Critical"], "updated_at": ["2019_07_26"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 51. thursday:746141 — TP

Alasan pemilihan: batas start, sesudah_atau_tepat, jarak=0.001652 detik, hari=thursday

Alert asal: `data/eve_json/eve_thursday.json`, baris **746141**. Waktu `2017-07-07T00:38:00.001652+0700` = `2017-07-06 17:38:00.001652+00:00` UTC.

Signature: **ET MALWARE Windows Microsoft Windows DOS prompt command Error not recognized**. Tuple `192.168.10.8:54119 ↔ 205.174.165.73:444` (TCP). Flow `thursday:289749408806762`, mulai `2017-07-07T00:28:33.132998+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `Infiltration`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2023207:1`. pcap_cnt=`7000759`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:83698 | Infiltration | 2017-07-06 17:36:00+00:00 | 2017-07-06 17:38:59.995180+00:00 | 2017-07-06 17:37:00+00:00 | 2017-07-06 17:37:59.995180+00:00 | 120.001652 | 59.993528 |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:85566 | Infiltration | 2017-07-06 17:38:00+00:00 | 2017-07-06 17:40:56.393329+00:00 | 2017-07-06 17:39:00+00:00 | 2017-07-06 17:39:56.393329+00:00 | 0.001652 | 176.391677 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:83698 | 192.168.10.8 | 54119 | 205.174.165.73 | 444 | 6 | 6/7/2017 2:36 | 119995180 | Infiltration | 83698 | True |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:85566 | 192.168.10.8 | 54119 | 205.174.165.73 | 444 | 6 | 6/7/2017 2:38 | 116393329 | Infiltration | 85566 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 756121 | flow | 2017-07-07T00:41:46.018969+0700 | tidak tersedia | False | {"start": "2017-07-07T00:28:33.132998+0700", "end": "2017-07-07T00:40:33.631536+0700", "state": "closed", "pkts_toserver": 18284, "pkts_toclient": 18287} |

Metadata rule yang tersedia (bukan isi rule): `{"affected_product": ["Windows_XP_Vista_7_8_10_Server_32_64_Bit"], "attack_target": ["Client_and_Server"], "confidence": ["High"], "created_at": ["2016_09_15"], "deployment": ["Datacenter", "Perimeter"], "performance_impact": ["Low"], "signature_severity": ["Critical"], "updated_at": ["2019_07_26"]}`.


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 52. thursday:733945 — TP

Alasan pemilihan: batas end, sebelum, jarak=0.011106 detik, hari=thursday

Alert asal: `data/eve_json/eve_thursday.json`, baris **733945**. Waktu `2017-07-07T00:34:59.982738+0700` = `2017-07-06 17:34:59.982738+00:00` UTC.

Signature: **ET MALWARE Windows Microsoft Windows DOS prompt command Error not recognized**. Tuple `192.168.10.8:54119 ↔ 205.174.165.73:444` (TCP). Flow `thursday:289749408806762`, mulai `2017-07-07T00:28:33.132998+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `Infiltration`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2023207:1`. pcap_cnt=`6944532`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:77447 | Infiltration | 2017-07-06 17:32:00+00:00 | 2017-07-06 17:34:59.993844+00:00 | 2017-07-06 17:33:00+00:00 | 2017-07-06 17:33:59.993844+00:00 | 179.982738 | 0.011106 |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:82332 | Infiltration | 2017-07-06 17:34:00+00:00 | 2017-07-06 17:36:59.992821+00:00 | 2017-07-06 17:35:00+00:00 | 2017-07-06 17:35:59.992821+00:00 | 59.982738 | 120.010083 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:77447 | 192.168.10.8 | 54119 | 205.174.165.73 | 444 | 6 | 6/7/2017 2:32 | 119993844 | Infiltration | 77447 | True |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:82332 | 192.168.10.8 | 54119 | 205.174.165.73 | 444 | 6 | 6/7/2017 2:34 | 119992821 | Infiltration | 82332 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 756121 | flow | 2017-07-07T00:41:46.018969+0700 | tidak tersedia | False | {"start": "2017-07-07T00:28:33.132998+0700", "end": "2017-07-07T00:40:33.631536+0700", "state": "closed", "pkts_toserver": 18284, "pkts_toclient": 18287} |

Metadata rule yang tersedia (bukan isi rule): `{"affected_product": ["Windows_XP_Vista_7_8_10_Server_32_64_Bit"], "attack_target": ["Client_and_Server"], "confidence": ["High"], "created_at": ["2016_09_15"], "deployment": ["Datacenter", "Perimeter"], "performance_impact": ["Low"], "signature_severity": ["Critical"], "updated_at": ["2019_07_26"]}`.


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 53. thursday:733946 — TP

Alasan pemilihan: batas core_start, sebelum, jarak=0.001923 detik, hari=thursday

Alert asal: `data/eve_json/eve_thursday.json`, baris **733946**. Waktu `2017-07-07T00:34:59.998077+0700` = `2017-07-06 17:34:59.998077+00:00` UTC.

Signature: **ET MALWARE Windows Microsoft Windows DOS prompt command Error not recognized**. Tuple `192.168.10.8:54131 ↔ 205.174.165.73:444` (TCP). Flow `thursday:496297975838032`, mulai `2017-07-07T00:30:57.050017+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `Infiltration`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2023207:1`. pcap_cnt=`6944534`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:82487 | Infiltration | 2017-07-06 17:34:00+00:00 | 2017-07-06 17:36:59.382036+00:00 | 2017-07-06 17:35:00+00:00 | 2017-07-06 17:35:59.382036+00:00 | 59.998077 | 119.383959 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:82487 | 192.168.10.8 | 54131 | 205.174.165.73 | 444 | 6 | 6/7/2017 2:34 | 119382036 | Infiltration | 82487 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 755718 | flow | 2017-07-07T00:41:31.669689+0700 | tidak tersedia | False | {"start": "2017-07-07T00:30:57.050017+0700", "end": "2017-07-07T00:40:29.589526+0700", "state": "closed", "pkts_toserver": 11093, "pkts_toclient": 11094} |

Metadata rule yang tersedia (bukan isi rule): `{"affected_product": ["Windows_XP_Vista_7_8_10_Server_32_64_Bit"], "attack_target": ["Client_and_Server"], "confidence": ["High"], "created_at": ["2016_09_15"], "deployment": ["Datacenter", "Perimeter"], "performance_impact": ["Low"], "signature_severity": ["Critical"], "updated_at": ["2019_07_26"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 54. thursday:697618 — TP

Alasan pemilihan: batas core_end, sesudah_atau_tepat, jarak=0.000343 detik, hari=thursday

Alert asal: `data/eve_json/eve_thursday.json`, baris **697618**. Waktu `2017-07-07T00:29:59.992177+0700` = `2017-07-06 17:29:59.992177+00:00` UTC.

Signature: **ET MALWARE Windows Microsoft Windows DOS prompt command Error not recognized**. Tuple `192.168.10.8:54119 ↔ 205.174.165.73:444` (TCP). Flow `thursday:289749408806762`, mulai `2017-07-07T00:28:33.132998+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `Infiltration`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2023207:1`. pcap_cnt=`6767958`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:72583 | Infiltration | 2017-07-06 17:28:00+00:00 | 2017-07-06 17:30:59.991834+00:00 | 2017-07-06 17:29:00+00:00 | 2017-07-06 17:29:59.991834+00:00 | 119.992177 | 59.999657 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:72583 | 192.168.10.8 | 54119 | 205.174.165.73 | 444 | 6 | 6/7/2017 2:28 | 119991834 | Infiltration | 72583 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 756121 | flow | 2017-07-07T00:41:46.018969+0700 | tidak tersedia | False | {"start": "2017-07-07T00:28:33.132998+0700", "end": "2017-07-07T00:40:33.631536+0700", "state": "closed", "pkts_toserver": 18284, "pkts_toclient": 18287} |

Metadata rule yang tersedia (bukan isi rule): `{"affected_product": ["Windows_XP_Vista_7_8_10_Server_32_64_Bit"], "attack_target": ["Client_and_Server"], "confidence": ["High"], "created_at": ["2016_09_15"], "deployment": ["Datacenter", "Perimeter"], "performance_impact": ["Low"], "signature_severity": ["Critical"], "updated_at": ["2019_07_26"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 55. thursday:84197 — FP

Alasan pemilihan: batas core_end, sebelum, jarak=0.002394 detik, hari=thursday; batas start, sebelum, jarak=0.002336 detik, hari=thursday

Alert asal: `data/eve_json/eve_thursday.json`, baris **84197**. Waktu `2017-07-06T19:30:59.997664+0700` = `2017-07-06 12:30:59.997664+00:00` UTC.

Signature: **ET INFO GNU/Linux APT User-Agent Outbound likely related to package management**. Tuple `192.168.10.19:36959 ↔ 91.189.88.149:80` (TCP). Flow `thursday:1193425215395624`, mulai `2017-07-06T19:30:52.867689+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2013504:6`. pcap_cnt=`2942834`, tx_id=`39`, app_proto=`http`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.

HTTP yang tertanam pada alert: `{"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/dists/trusty/multiverse/i18n/Translation-en_CA.bz2", "http_user_agent": "Debian APT-HTTP/1.3 (1.0.1ubuntu2)", "http_method": "GET", "protocol": "HTTP/1.1", "length": 0}`.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv:28045 | BENIGN | 2017-07-06 12:30:00+00:00 | 2017-07-06 12:31:08.365495+00:00 | 2017-07-06 12:31:00+00:00 | 2017-07-06 12:30:08.365495+00:00 | 59.997664 | 8.367831 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv:28045 | 192.168.10.19 | 36959 | 91.189.88.149 | 80 | 6 | 6/7/2017 9:30 | 8365495 | BENIGN | 28045 | True |


**Konteks EVE**

Jumlah event pada flow: `{"http": 53, "fileinfo": 7, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 84196 | http | 2017-07-06T19:30:59.997498+0700 | 39 | True | {"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/dists/trusty/multiverse/i18n/Translation-en_CA.bz2", "http_method": "GET", "status": null} |
| 83945 | fileinfo | 2017-07-06T19:30:53.152508+0700 | tidak tersedia | False | {"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/dists/trusty/InRelease", "http_method": "GET", "status": 404} |
| 83973 | http | 2017-07-06T19:30:53.346088+0700 | 1 | False | {"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/dists/trusty-updates/InRelease", "http_method": "GET", "status": 200} |
| 83977 | fileinfo | 2017-07-06T19:30:53.440666+0700 | tidak tersedia | False | {"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/dists/trusty-updates/InRelease", "http_method": "GET", "status": 200} |
| 83979 | http | 2017-07-06T19:30:53.440808+0700 | 2 | False | {"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/dists/trusty-backports/InRelease", "http_method": "GET", "status": 304} |
| 84005 | fileinfo | 2017-07-06T19:30:53.727901+0700 | tidak tersedia | False | {"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/dists/trusty-updates/main/source/Sources.bz2", "http_method": "GET", "status": 200} |
| 89882 | flow | 2017-07-06T19:32:13.570994+0700 | tidak tersedia | False | {"start": "2017-07-06T19:30:52.867689+0700", "end": "2017-07-06T19:31:01.327839+0700", "state": "closed", "pkts_toserver": 1001, "pkts_toclient": 1329} |

Metadata rule yang tersedia (bukan isi rule): `{"confidence": ["High"], "created_at": ["2011_08_31"], "signature_severity": ["Informational"], "tag": ["Description_Generated_By_Proofpoint_Nexus"], "updated_at": ["2020_04_22"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 56. thursday:626464 — FP

Alasan pemilihan: batas core_start, sesudah_atau_tepat, jarak=0.007757 detik, hari=thursday

Alert asal: `data/eve_json/eve_thursday.json`, baris **626464**. Waktu `2017-07-06T23:58:00.007757+0700` = `2017-07-06 16:58:00.007757+00:00` UTC.

Signature: **ET INFO Session Traversal Utilities for NAT (STUN Binding Request)**. Tuple `192.168.10.19:36002 ↔ 52.87.201.4:3478` (UDP). Flow `thursday:1467461003721142`, mulai `2017-07-06T23:57:57.407205+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2016149:4`. pcap_cnt=`6394619`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:47123 | BENIGN | 2017-07-06 16:57:00+00:00 | 2017-07-06 16:58:02.600552+00:00 | 2017-07-06 16:58:00+00:00 | 2017-07-06 16:57:02.600552+00:00 | 60.007757 | 2.5927949999999997 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:47123 | 192.168.10.19 | 36002 | 52.87.201.4 | 3478 | 17 | 6/7/2017 1:57 | 2600552 | BENIGN | 47123 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 628744 | flow | 2017-07-06T23:58:31.766114+0700 | tidak tersedia | False | {"start": "2017-07-06T23:57:57.407205+0700", "end": "2017-07-06T23:58:00.007757+0700", "state": "new", "pkts_toserver": 5, "pkts_toclient": 0} |

Metadata rule yang tersedia (bukan isi rule): `{"confidence": ["High"], "created_at": ["2013_01_04"], "deployment": ["alert_only", "Perimeter"], "signature_severity": ["Informational"], "updated_at": ["2026_06_01"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 57. thursday:706585 — TP

Alasan pemilihan: batas end, sesudah_atau_tepat, jarak=0.000762 detik, hari=thursday

Alert asal: `data/eve_json/eve_thursday.json`, baris **706585**. Waktu `2017-07-07T00:30:59.992596+0700` = `2017-07-06 17:30:59.992596+00:00` UTC.

Signature: **ET MALWARE Windows Microsoft Windows DOS prompt command Error not recognized**. Tuple `192.168.10.8:54119 ↔ 205.174.165.73:444` (TCP). Flow `thursday:289749408806762`, mulai `2017-07-07T00:28:33.132998+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `Infiltration`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2023207:1`. pcap_cnt=`6808697`, tx_id=`tidak tersedia`, app_proto=`failed`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:73636 | Infiltration | 2017-07-06 17:30:00+00:00 | 2017-07-06 17:32:59.973135+00:00 | 2017-07-06 17:31:00+00:00 | 2017-07-06 17:31:59.973135+00:00 | 59.992596 | 119.980539 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv:73636 | 192.168.10.8 | 54119 | 205.174.165.73 | 444 | 6 | 6/7/2017 2:30 | 119973135 | Infiltration | 73636 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 756121 | flow | 2017-07-07T00:41:46.018969+0700 | tidak tersedia | False | {"start": "2017-07-07T00:28:33.132998+0700", "end": "2017-07-07T00:40:33.631536+0700", "state": "closed", "pkts_toserver": 18284, "pkts_toclient": 18287} |

Metadata rule yang tersedia (bukan isi rule): `{"affected_product": ["Windows_XP_Vista_7_8_10_Server_32_64_Bit"], "attack_target": ["Client_and_Server"], "confidence": ["High"], "created_at": ["2016_09_15"], "deployment": ["Datacenter", "Perimeter"], "performance_impact": ["Low"], "signature_severity": ["Critical"], "updated_at": ["2019_07_26"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 58. friday:26 — FP

Alasan pemilihan: hari=friday, status=FP

Alert asal: `data/eve_json/eve_friday.json`, baris **26**. Waktu `2017-07-07T19:00:35.358199+0700` = `2017-07-07 12:00:35.358199+00:00` UTC.

Signature: **SURICATA STREAM CLOSEWAIT FIN out of window**. Tuple `192.168.10.9:1031 ↔ 192.168.10.3:88` (TCP). Flow `friday:972645287157479`, mulai `2017-07-07T19:00:35.357533+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 3, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210016:2`. pcap_cnt=`299`, tx_id=`tidak tersedia`, app_proto=`krb5`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:7 | BENIGN | 2017-07-07 12:00:00+00:00 | 2017-07-07 12:01:00.000617+00:00 | 2017-07-07 12:01:00+00:00 | 2017-07-07 12:00:00.000617+00:00 | 35.358199 | 24.642418 |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:8 | BENIGN | 2017-07-07 12:00:00+00:00 | 2017-07-07 12:01:00.000008+00:00 | 2017-07-07 12:01:00+00:00 | 2017-07-07 12:00:00.000008+00:00 | 35.358199 | 24.641809 |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:27 | BENIGN | 2017-07-07 12:00:00+00:00 | 2017-07-07 12:01:00.000002+00:00 | 2017-07-07 12:01:00+00:00 | 2017-07-07 12:00:00.000002+00:00 | 35.358199 | 24.641803 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:7 | 192.168.10.9 | 1031 | 192.168.10.3 | 88 | 6 | 7/7/2017 9:00 | 617 | BENIGN | 7 | True |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:8 | 192.168.10.3 | 88 | 192.168.10.9 | 1031 | 6 | 7/7/2017 9:00 | 8 | BENIGN | 8 | True |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:27 | 192.168.10.3 | 88 | 192.168.10.9 | 1031 | 6 | 7/7/2017 9:00 | 2 | BENIGN | 27 | True |


**Konteks EVE**

Jumlah event pada flow: `{"krb5": 2, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 24 | krb5 | 2017-07-07T19:00:35.358064+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 25 | krb5 | 2017-07-07T19:00:35.358150+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 2367 | flow | 2017-07-07T19:04:02.102295+0700 | tidak tersedia | False | {"start": "2017-07-07T19:00:35.357533+0700", "end": "2017-07-07T19:00:35.358241+0700", "state": "closed", "pkts_toserver": 8, "pkts_toclient": 8} |


**Putusan pencocokan:** 3 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 59. friday:240835 — TP

Alasan pemilihan: hari=friday, status=TP; signature campuran, contoh TP

Alert asal: `data/eve_json/eve_friday.json`, baris **240835**. Waktu `2017-07-07T20:07:05.166229+0700` = `2017-07-07 13:07:05.166229+00:00` UTC.

Signature: **SURICATA STREAM CLOSEWAIT FIN out of window**. Tuple `205.174.165.73:8080 ↔ 192.168.10.15:51956` (TCP). Flow `friday:456724618869195`, mulai `2017-07-07T20:07:05.040803+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `Bot`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210016:2`. pcap_cnt=`3973888`, tx_id=`tidak tersedia`, app_proto=`http`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.

HTTP yang tertanam pada alert: `{"hostname": "205.174.165.73", "http_port": 8080, "url": "/api/pop?botid=mitacs-pc4&sysinfo=Windows%2010", "http_user_agent": "python-requests/2.14.2", "http_content_type": "text/html", "http_method": "GET", "protocol": "HTTP/1.1", "status": 200, "length": 0}`.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:61077 | Bot | 2017-07-07 13:07:00+00:00 | 2017-07-07 13:08:00.124786+00:00 | 2017-07-07 13:08:00+00:00 | 2017-07-07 13:07:00.124786+00:00 | 5.166229 | 54.958557 |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:61078 | Bot | 2017-07-07 13:07:00+00:00 | 2017-07-07 13:08:00+00:00 | 2017-07-07 13:08:00+00:00 | 2017-07-07 13:07:00+00:00 | 5.166229 | 54.833771 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:61077 | 192.168.10.15 | 51956 | 205.174.165.73 | 8080 | 6 | 7/7/2017 10:07 | 124786 | Bot | 61077 | True |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:61078 | 192.168.10.15 | 51956 | 205.174.165.73 | 8080 | 6 | 7/7/2017 10:07 | 0 | Bot | 61078 | True |


**Konteks EVE**

Jumlah event pada flow: `{"http": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 240834 | http | 2017-07-07T20:07:05.165589+0700 | 0 | False | {"hostname": "205.174.165.73", "url": "/api/pop?botid=mitacs-pc4&sysinfo=Windows%2010", "http_method": "GET", "status": 200} |
| 276184 | flow | 2017-07-07T20:17:09.419045+0700 | tidak tersedia | False | {"start": "2017-07-07T20:07:05.040803+0700", "end": "2017-07-07T20:07:05.166229+0700", "state": "established", "pkts_toserver": 5, "pkts_toclient": 4} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 60. friday:8883 — UNRESOLVED

Alasan pemilihan: hari=friday, status=UNRESOLVED

Alert asal: `data/eve_json/eve_friday.json`, baris **8883**. Waktu `2017-07-07T19:07:17.447771+0700` = `2017-07-07 12:07:17.447771+00:00` UTC.

Signature: **SURICATA FRAG IPv4 Fragmentation overlap**. Tuple `192.168.10.16:0 ↔ 192.168.10.3:0` (UDP). Flow `friday:8883`, mulai ``.

Keputusan tersimpan **UNRESOLVED**, alasan `tuple_not_in_ground_truth`, kualitas `none`, kandidat 0, label kandidat `tidak ada`. Tuple invalid: False.

Penjelasan keputusan: Tidak ditemukan pasangan tuple yang valid di GT untuk hari ini. Tidak ada dasar menetapkan serangan atau BENIGN.

Referensi rule GID:SID:rev = `1:2200070:2`. pcap_cnt=`73549`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

Tidak tersedia/tidak ada.


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

Tidak ada baris yang dapat dirujuk untuk tuple ini.


**Konteks EVE**

Jumlah event pada flow: `{}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

Tidak ada event konteks yang tersedia.


**Putusan pencocokan:** Keputusan abstain konsisten dengan pembacaan ulang sumber; tidak ada kandidat valid untuk verifikasi interval secara terpisah. Ketiadaan pasangan bukan bukti trafik BENIGN.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 61. friday:1335545 — FP

Alasan pemilihan: signature campuran, contoh FP

Alert asal: `data/eve_json/eve_friday.json`, baris **1335545**. Waktu `2017-07-08T02:04:27.480515+0700` = `2017-07-07 19:04:27.480515+00:00` UTC.

Signature: **SURICATA STREAM 3way handshake SYNACK with wrong ack**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:62125` (TCP). Flow `friday:737272540392232`, mulai `2017-07-08T02:04:18.630411+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210007:2`. pcap_cnt=`8730783`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:95145 | BENIGN | 2017-07-07 19:04:00+00:00 | 2017-07-07 19:05:09.138923+00:00 | 2017-07-07 19:05:00+00:00 | 2017-07-07 19:04:09.138923+00:00 | 27.480515 | 41.658408 |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:95338 | BENIGN | 2017-07-07 19:04:00+00:00 | 2017-07-07 19:05:01.861760+00:00 | 2017-07-07 19:05:00+00:00 | 2017-07-07 19:04:01.861760+00:00 | 27.480515 | 34.381245 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:95145 | 192.168.10.50 | 80 | 172.16.0.1 | 62125 | 6 | 7/7/2017 4:04 | 9138923 | BENIGN | 95145 | True |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:95338 | 192.168.10.50 | 80 | 172.16.0.1 | 62125 | 6 | 7/7/2017 4:04 | 1861760 | BENIGN | 95338 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 1355034 | flow | 2017-07-08T02:05:31.580510+0700 | tidak tersedia | False | {"start": "2017-07-08T02:04:18.630411+0700", "end": "2017-07-08T02:04:30.485761+0700", "state": "new", "pkts_toserver": 18, "pkts_toclient": 10} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 62. friday:795682 — FP

Alasan pemilihan: batas start, sesudah_atau_tepat, jarak=0.025661 detik, hari=friday

Alert asal: `data/eve_json/eve_friday.json`, baris **795682**. Waktu `2017-07-08T00:20:00.025661+0700` = `2017-07-07 17:20:00.025661+00:00` UTC.

Signature: **SURICATA STREAM FIN out of window**. Tuple `178.255.83.1:80 ↔ 192.168.10.9:8017` (TCP). Flow `friday:2219099959042778`, mulai `2017-07-08T00:19:59.975426+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210038:2`. pcap_cnt=`6615704`, tx_id=`tidak tersedia`, app_proto=`http`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.

HTTP yang tertanam pada alert: `{"hostname": "ocsp.comodoca.com", "url": "/", "http_user_agent": "Mozilla/5.0 (Windows NT 6.1; WOW64; rv:54.0) Gecko/20100101 Firefox/54.0", "http_method": "POST", "protocol": "HTTP/1.1", "length": 0}`.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv:59721 | BENIGN | 2017-07-07 17:19:00+00:00 | 2017-07-07 17:20:00.050235+00:00 | 2017-07-07 17:20:00+00:00 | 2017-07-07 17:19:00.050235+00:00 | 60.025661 | 0.024574 |
| Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv:59957 | BENIGN | 2017-07-07 17:20:00+00:00 | 2017-07-07 17:21:00.023075+00:00 | 2017-07-07 17:21:00+00:00 | 2017-07-07 17:20:00.023075+00:00 | 0.025661 | 59.997414 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv:59721 | 192.168.10.9 | 8017 | 178.255.83.1 | 80 | 6 | 7/7/2017 2:19 | 50235 | BENIGN | 59721 | True |
| Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv:59957 | 192.168.10.9 | 8017 | 178.255.83.1 | 80 | 6 | 7/7/2017 2:20 | 23075 | BENIGN | 59957 | True |


**Konteks EVE**

Jumlah event pada flow: `{"fileinfo": 2, "http": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 795681 | fileinfo | 2017-07-08T00:20:00.025639+0700 | tidak tersedia | False | {"hostname": "ocsp.comodoca.com", "url": "/", "http_method": "POST", "status": null} |
| 795684 | http | 2017-07-08T00:20:00.027049+0700 | 0 | False | {"hostname": "ocsp.comodoca.com", "url": "/", "http_method": "POST", "status": 200} |
| 795695 | fileinfo | 2017-07-08T00:20:00.050124+0700 | tidak tersedia | False | {"hostname": "ocsp.comodoca.com", "url": "/", "http_method": "POST", "status": 200} |
| 826545 | flow | 2017-07-08T00:30:12.560333+0700 | tidak tersedia | False | {"start": "2017-07-08T00:19:59.975426+0700", "end": "2017-07-08T00:20:00.050124+0700", "state": "established", "pkts_toserver": 5, "pkts_toclient": 5} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 63. friday:1466264 — TP

Alasan pemilihan: batas end, sebelum, jarak=0.020995 detik, hari=friday

Alert asal: `data/eve_json/eve_friday.json`, baris **1466264**. Waktu `2017-07-08T02:12:00.372357+0700` = `2017-07-07 19:12:00.372357+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid ack**. Tuple `172.16.0.1:60777 ↔ 192.168.10.50:80` (TCP). Flow `friday:1721364125878840`, mulai `2017-07-08T02:11:58.597394+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `interval_core`, kandidat 2, label kandidat `DDoS`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210045:2`. pcap_cnt=`9287425`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:151921 | DDoS | 2017-07-07 19:11:00+00:00 | 2017-07-07 19:12:00.393352+00:00 | 2017-07-07 19:12:00+00:00 | 2017-07-07 19:11:00.393352+00:00 | 60.372357 | 0.020995 |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:151922 | DDoS | 2017-07-07 19:11:00+00:00 | 2017-07-07 19:13:38.029204+00:00 | 2017-07-07 19:12:00+00:00 | 2017-07-07 19:12:38.029204+00:00 | 60.372357 | 97.656847 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:151921 | 172.16.0.1 | 60777 | 192.168.10.50 | 80 | 6 | 7/7/2017 4:11 | 393352 | DDoS | 151921 | True |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:151922 | 172.16.0.1 | 60777 | 192.168.10.50 | 80 | 6 | 7/7/2017 4:11 | 98029204 | DDoS | 151922 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 1484015 | flow | 2017-07-08T02:13:04.539404+0700 | tidak tersedia | False | {"start": "2017-07-08T02:11:58.597394+0700", "end": "2017-07-08T02:12:00.372357+0700", "state": "new", "pkts_toserver": 8, "pkts_toclient": 5} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 64. friday:1275561 — FP

Alasan pemilihan: batas core_start, sebelum, jarak=0.008801 detik, hari=friday

Alert asal: `data/eve_json/eve_friday.json`, baris **1275561**. Waktu `2017-07-08T02:00:59.991199+0700` = `2017-07-07 19:00:59.991199+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid ack**. Tuple `172.16.0.1:58616 ↔ 192.168.10.50:80` (TCP). Flow `friday:1277819490451151`, mulai `2017-07-08T02:00:52.100907+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210045:2`. pcap_cnt=`8488145`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:61332 | BENIGN | 2017-07-07 19:00:00+00:00 | 2017-07-07 19:01:00.575950+00:00 | 2017-07-07 19:01:00+00:00 | 2017-07-07 19:00:00.575950+00:00 | 59.991199 | 0.584751 |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:61335 | BENIGN | 2017-07-07 19:00:00+00:00 | 2017-07-07 19:02:18.342713+00:00 | 2017-07-07 19:01:00+00:00 | 2017-07-07 19:01:18.342713+00:00 | 59.991199 | 78.351514 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:61332 | 192.168.10.50 | 80 | 172.16.0.1 | 58616 | 6 | 7/7/2017 4:00 | 575950 | BENIGN | 61332 | True |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:61335 | 192.168.10.50 | 80 | 172.16.0.1 | 58616 | 6 | 7/7/2017 4:00 | 78342713 | BENIGN | 61335 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 1293887 | flow | 2017-07-08T02:02:00.669110+0700 | tidak tersedia | False | {"start": "2017-07-08T02:00:52.100907+0700", "end": "2017-07-08T02:00:59.991199+0700", "state": "new", "pkts_toserver": 9, "pkts_toclient": 5} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 65. friday:1625524 — FP

Alasan pemilihan: batas core_end, sesudah_atau_tepat, jarak=0.001108 detik, hari=friday

Alert asal: `data/eve_json/eve_friday.json`, baris **1625524**. Waktu `2017-07-08T02:55:01.672694+0700` = `2017-07-07 19:55:01.672694+00:00` UTC.

Signature: **SURICATA STREAM FIN out of window**. Tuple `122.225.115.196:443 ↔ 192.168.10.5:56939` (TCP). Flow `friday:1130660447179102`, mulai `2017-07-08T02:55:00.001108+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 2, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210038:2`. pcap_cnt=`9930189`, tx_id=`tidak tersedia`, app_proto=`tls`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:221386 | BENIGN | 2017-07-07 19:55:00+00:00 | 2017-07-07 19:56:01.671586+00:00 | 2017-07-07 19:56:00+00:00 | 2017-07-07 19:55:01.671586+00:00 | 1.672694 | 59.998892 |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:221396 | BENIGN | 2017-07-07 19:55:00+00:00 | 2017-07-07 19:56:00.268686+00:00 | 2017-07-07 19:56:00+00:00 | 2017-07-07 19:55:00.268686+00:00 | 1.672694 | 58.595992 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:221386 | 192.168.10.5 | 56939 | 122.225.115.196 | 443 | 6 | 7/7/2017 4:55 | 1671586 | BENIGN | 221386 | True |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:221396 | 192.168.10.5 | 56939 | 122.225.115.196 | 443 | 6 | 7/7/2017 4:55 | 268686 | BENIGN | 221396 | True |


**Konteks EVE**

Jumlah event pada flow: `{"tls": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 1625451 | tls | 2017-07-08T02:55:00.574983+0700 | tidak tersedia | False | Detail ada pada JSONL sampel. |
| 1639140 | flow | 2017-07-08T03:02:41.169108+0700 | tidak tersedia | False | {"start": "2017-07-08T02:55:00.001108+0700", "end": "2017-07-08T02:55:01.941960+0700", "state": "established", "pkts_toserver": 36, "pkts_toclient": 46} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 66. friday:1223607 — UNRESOLVED

Alasan pemilihan: batas core_end, sebelum, jarak=0.009060 detik, hari=friday

Alert asal: `data/eve_json/eve_friday.json`, baris **1223607**. Waktu `2017-07-08T01:58:11.749975+0700` = `2017-07-07 18:58:11.749975+00:00` UTC.

Signature: **SURICATA STREAM 3way handshake wrong seq wrong ack**. Tuple `192.168.10.50:80 ↔ 172.16.0.1:52195` (TCP). Flow `friday:1095297553600370`, mulai `2017-07-08T01:58:11.713770+0700`.

Keputusan tersimpan **UNRESOLVED**, alasan `conflicting_benign_attack`, kualitas `none`, kandidat 2, label kandidat `BENIGN | DDoS`. Tuple invalid: False.

Penjelasan keputusan: Ada kandidat BENIGN dan kandidat serangan pada waktu yang sama. Bukti tidak cukup untuk memilih salah satunya, sehingga keputusan ditahan sebagai UNRESOLVED.

Referensi rule GID:SID:rev = `1:2210010:2`. pcap_cnt=`8254960`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:31788 | BENIGN | 2017-07-07 18:57:00+00:00 | 2017-07-07 18:59:11.759035+00:00 | 2017-07-07 18:58:00+00:00 | 2017-07-07 18:58:11.759035+00:00 | 71.749975 | 60.00906 |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:36238 | DDoS | 2017-07-07 18:58:00+00:00 | 2017-07-07 18:59:11.566471+00:00 | 2017-07-07 18:59:00+00:00 | 2017-07-07 18:58:11.566471+00:00 | 11.749975 | 59.816496 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:31788 | 192.168.10.50 | 80 | 172.16.0.1 | 52195 | 6 | 7/7/2017 3:57 | 71759035 | BENIGN | 31788 | True |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:36238 | 172.16.0.1 | 52195 | 192.168.10.50 | 80 | 6 | 7/7/2017 3:58 | 11566471 | DDoS | 36238 | True |


**Konteks EVE**

Jumlah event pada flow: `{"http": 1, "fileinfo": 1, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 1223921 | http | 2017-07-08T01:58:12.173653+0700 | 0 | False | {"hostname": null, "url": "/", "http_method": "GET", "status": 200} |
| 1248914 | fileinfo | 2017-07-08T01:59:26.415242+0700 | tidak tersedia | False | {"hostname": null, "url": "/", "http_method": "GET", "status": 200} |
| 1248915 | flow | 2017-07-08T01:59:26.415242+0700 | tidak tersedia | False | {"start": "2017-07-08T01:58:11.713770+0700", "end": "2017-07-08T01:58:23.739508+0700", "state": "closed", "pkts_toserver": 7, "pkts_toclient": 4} |


**Putusan pencocokan:** 2 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 67. friday:10012 — FP

Alasan pemilihan: batas start, sebelum, jarak=0.036733 detik, hari=friday

Alert asal: `data/eve_json/eve_friday.json`, baris **10012**. Waktu `2017-07-07T19:07:59.963267+0700` = `2017-07-07 12:07:59.963267+00:00` UTC.

Signature: **ET INFO GNU/Linux APT User-Agent Outbound likely related to package management**. Tuple `192.168.10.16:53564 ↔ 91.189.88.162:80` (TCP). Flow `friday:1746543952812162`, mulai `2017-07-07T19:07:58.996472+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2013504:6`. pcap_cnt=`80980`, tx_id=`11`, app_proto=`http`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.

HTTP yang tertanam pada alert: `{"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/pool/main/t/thunderbird/thunderbird_52.2.1%2bbuild1-0ubuntu0.16.04.1_i386.deb", "http_user_agent": "Debian APT-HTTP/1.3 (1.2.19)", "http_method": "GET", "protocol": "HTTP/1.1", "length": 0}`.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:3945 | BENIGN | 2017-07-07 12:07:00+00:00 | 2017-07-07 12:08:11.962286+00:00 | 2017-07-07 12:08:00+00:00 | 2017-07-07 12:07:11.962286+00:00 | 59.963267 | 11.999019 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:3945 | 192.168.10.16 | 53564 | 91.189.88.162 | 80 | 6 | 7/7/2017 9:07 | 11962286 | BENIGN | 3945 | True |


**Konteks EVE**

Jumlah event pada flow: `{"fileinfo": 3, "http": 14, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 9968 | fileinfo | 2017-07-07T19:07:59.471596+0700 | tidak tersedia | False | {"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/pool/main/s/samba/samba-vfs-modules_4.3.11%2bdfsg-0ubuntu0.16.04.8_i386.deb", "http_method": "GET", "status": 200} |
| 10011 | http | 2017-07-07T19:07:59.963260+0700 | 11 | True | {"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/pool/main/t/thunderbird/thunderbird_52.2.1%2bbuild1-0ubuntu0.16.04.1_i386.deb", "http_method": "GET", "status": null} |
| 9980 | fileinfo | 2017-07-07T19:07:59.675965+0700 | tidak tersedia | False | {"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/pool/main/s/samba/samba-dsdb-modules_4.3.11%2bdfsg-0ubuntu0.16.04.8_i386.deb", "http_method": "GET", "status": 200} |
| 9993 | http | 2017-07-07T19:07:59.862409+0700 | 1 | False | {"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/pool/main/s/samba/samba-dsdb-modules_4.3.11%2bdfsg-0ubuntu0.16.04.8_i386.deb", "http_method": "GET", "status": 200} |
| 9994 | fileinfo | 2017-07-07T19:07:59.868684+0700 | tidak tersedia | False | {"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/pool/main/s/samba/python-samba_4.3.11%2bdfsg-0ubuntu0.16.04.8_i386.deb", "http_method": "GET", "status": null} |
| 10002 | http | 2017-07-07T19:07:59.958124+0700 | 2 | False | {"hostname": "ca.archive.ubuntu.com", "url": "/ubuntu/pool/main/s/samba/python-samba_4.3.11%2bdfsg-0ubuntu0.16.04.8_i386.deb", "http_method": "GET", "status": null} |
| 11832 | flow | 2017-07-07T19:09:26.209562+0700 | tidak tersedia | False | {"start": "2017-07-07T19:07:58.996472+0700", "end": "2017-07-07T19:08:11.053311+0700", "state": "closed", "pkts_toserver": 16975, "pkts_toclient": 25800} |

Metadata rule yang tersedia (bukan isi rule): `{"confidence": ["High"], "created_at": ["2011_08_31"], "signature_severity": ["Informational"], "tag": ["Description_Generated_By_Proofpoint_Nexus"], "updated_at": ["2020_04_22"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 68. friday:265855 — FP

Alasan pemilihan: batas core_start, sesudah_atau_tepat, jarak=0.022614 detik, hari=friday

Alert asal: `data/eve_json/eve_friday.json`, baris **265855**. Waktu `2017-07-07T20:14:00.022614+0700` = `2017-07-07 13:14:00.022614+00:00` UTC.

Signature: **ET USER_AGENTS Microsoft Device Metadata Retrieval Client User-Agent**. Tuple `192.168.10.14:51305 ↔ 40.112.210.171:80` (TCP). Flow `friday:2184032696832514`, mulai `2017-07-07T20:13:59.508509+0700`.

Keputusan tersimpan **FP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `BENIGN`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2027390:5`. pcap_cnt=`4149115`, tx_id=`2`, app_proto=`http`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.

HTTP yang tertanam pada alert: `{"hostname": "dmd.metaservices.microsoft.com", "url": "/dms/metadata.svc", "http_user_agent": "MICROSOFT_DEVICE_METADATA_RETRIEVAL_CLIENT", "http_content_type": "text/xml", "http_method": "POST", "protocol": "HTTP/1.1", "status": 200, "length": 1724}`.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:69036 | BENIGN | 2017-07-07 13:13:00+00:00 | 2017-07-07 13:14:00.674307+00:00 | 2017-07-07 13:14:00+00:00 | 2017-07-07 13:13:00.674307+00:00 | 60.022614 | 0.651693 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Morning.pcap_ISCX.csv:69036 | 192.168.10.14 | 51305 | 40.112.210.171 | 80 | 6 | 7/7/2017 10:13 | 674307 | BENIGN | 69036 | True |


**Konteks EVE**

Jumlah event pada flow: `{"fileinfo": 8, "http": 4, "flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 265837 | fileinfo | 2017-07-07T20:13:59.690819+0700 | tidak tersedia | False | {"hostname": "dmd.metaservices.microsoft.com", "url": "/dms/metadata.svc", "http_method": "POST", "status": 200} |
| 265838 | http | 2017-07-07T20:13:59.690819+0700 | 0 | False | {"hostname": "dmd.metaservices.microsoft.com", "url": "/dms/metadata.svc", "http_method": "POST", "status": 200} |
| 265844 | fileinfo | 2017-07-07T20:13:59.848457+0700 | tidak tersedia | False | {"hostname": "dmd.metaservices.microsoft.com", "url": "/dms/metadata.svc", "http_method": "POST", "status": 200} |
| 265846 | fileinfo | 2017-07-07T20:13:59.854077+0700 | tidak tersedia | False | {"hostname": "dmd.metaservices.microsoft.com", "url": "/dms/metadata.svc", "http_method": "POST", "status": 200} |
| 265847 | http | 2017-07-07T20:13:59.854077+0700 | 1 | False | {"hostname": "dmd.metaservices.microsoft.com", "url": "/dms/metadata.svc", "http_method": "POST", "status": 200} |
| 265857 | http | 2017-07-07T20:14:00.022614+0700 | 2 | True | {"hostname": "dmd.metaservices.microsoft.com", "url": "/dms/metadata.svc", "http_method": "POST", "status": 200} |
| 275302 | flow | 2017-07-07T20:17:05.250692+0700 | tidak tersedia | False | {"start": "2017-07-07T20:13:59.508509+0700", "end": "2017-07-07T20:16:01.974033+0700", "state": "closed", "pkts_toserver": 14, "pkts_toclient": 10} |

Metadata rule yang tersedia (bukan isi rule): `{"affected_product": ["Web_Browsers"], "attack_target": ["Client_Endpoint"], "confidence": ["High"], "created_at": ["2019_05_28"], "deployment": ["Perimeter"], "performance_impact": ["Low"], "signature_severity": ["Informational"], "tag": ["Description_Generated_By_Proofpoint_Nexus"], "updated_at": ["2024_04_13"]}`.


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.

## 69. friday:1466193 — TP

Alasan pemilihan: batas end, sesudah_atau_tepat, jarak=0.017121 detik, hari=friday

Alert asal: `data/eve_json/eve_friday.json`, baris **1466193**. Waktu `2017-07-08T02:12:00.271506+0700` = `2017-07-07 19:12:00.271506+00:00` UTC.

Signature: **SURICATA STREAM Packet with invalid ack**. Tuple `172.16.0.1:36336 ↔ 192.168.10.50:80` (TCP). Flow `friday:1908158788265482`, mulai `2017-07-08T02:11:58.313205+0700`.

Keputusan tersimpan **TP**, alasan `flow_consensus`, kualitas `timestamp_tolerance`, kandidat 1, label kandidat `DDoS`. Tuple invalid: False.

Penjelasan keputusan: Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.

Referensi rule GID:SID:rev = `1:2210045:2`. pcap_cnt=`9286069`, tx_id=`tidak tersedia`, app_proto=`tidak tersedia`. Rule mentah: tidak tersedia. Payload/paket tertanam: tidak tersedia.


**Semua kandidat cocok**

| GT reference | label | start UTC | end eksklusif UTC | core start | core end | t-start detik | end-t detik |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:154666 | DDoS | 2017-07-07 19:11:00+00:00 | 2017-07-07 19:12:01.698173+00:00 | 2017-07-07 19:12:00+00:00 | 2017-07-07 19:11:01.698173+00:00 | 60.271506 | 1.4266670000000001 |


**Flow terdekat yang tidak cocok**

Tidak tersedia/tidak ada.


**Baris ground truth asal**

| reference | Source IP | Source Port | Destination IP | Destination Port | Protocol | Timestamp | Flow Duration | Label | csv_row | valid |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv:154666 | 172.16.0.1 | 36336 | 192.168.10.50 | 80 | 6 | 7/7/2017 4:11 | 1698173 | DDoS | 154666 | True |


**Konteks EVE**

Jumlah event pada flow: `{"flow": 1}`. Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.

| baris EVE | jenis | timestamp | tx_id | tx sama | ringkasan |
| --- | --- | --- | --- | --- | --- |
| 1482986 | flow | 2017-07-08T02:13:02.102403+0700 | tidak tersedia | False | {"start": "2017-07-08T02:11:58.313205+0700", "end": "2017-07-08T02:12:00.271506+0700", "state": "new", "pkts_toserver": 7, "pkts_toclient": 3} |


**Putusan pencocokan:** 1 baris GT/interval diperiksa ulang dari field mentah dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.

**Putusan keamanan:** Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa.