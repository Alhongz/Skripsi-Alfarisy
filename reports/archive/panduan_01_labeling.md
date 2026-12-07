> **Catatan perpindahan 19 Oktober 2026:** dokumen ini merekam tahap terdahulu. Arsitektur aktif dan lokasi baru dijelaskan pada README serta reports/restrukturisasi_opsi3.md. Nama/path lama di dalam isi merupakan jejak historis.

# Panduan Notebook `01_labeling.ipynb`

Notebook ini mengerjakan **Tahap 1–3** skripsi. Tujuannya mengubah log mentah Suricata (`eve.json`) menjadi dataset berlabel `TP`/`FP` yang siap dipakai untuk TF-IDF + Random Forest.

## Gambaran besar alur

```mermaid
flowchart LR
    A["Cell 1-4: Eksplorasi CSV ground truth"] --> B["Cell 5: Mapping hari ke CSV"]
    B --> C["Cell 6: Bangun jendela waktu serangan"]
    D["eve_*.json (5 hari)"] --> E["Cell 7: Parse alert + beri label"]
    C --> E
    E --> F["Cell 8: Validasi"]
    F --> G["Cell 9: Simpan CSV"]
    G --> H["Cell 10: Statistik korpus"]
```

**Ide dasarnya.** Suricata tidak tahu mana alert yang benar-benar serangan. CIC-IDS2017 punya CSV ground truth yang mencatat **kapan** serangan terjadi. Jadi setiap alert dicocokkan waktunya dengan jadwal serangan.
- Alert yang muncul **di dalam** jendela serangan diberi label **TP** (True Positive).
- Alert yang muncul **di luar** jendela serangan diberi label **FP** (False Positive).

---

## Cell 1: Import library

```python
import json
import pandas as pd
from pathlib import Path
```

| Library | Kegunaan di notebook ini |
|---|---|
| `json` | Membaca `eve.json`. Format file ini adalah *JSON Lines*, yaitu satu baris berisi satu objek JSON, bukan satu JSON raksasa. |
| `pandas` | Membaca CSV ground truth, mengolah timestamp, dan membentuk DataFrame hasil. |
| `pathlib.Path` | Menyusun path file dengan operator `/`. Cara ini aman di Windows karena tidak ada masalah backslash. |

**Output:** `Library ready`, artinya ketiga library berhasil di-import.

---

## Cell 2: Melihat daftar file CSV ground truth

Cell ini bersifat **eksploratif**. Tujuannya sekadar memastikan folder `TrafficLabelling` bisa diakses dan melihat file apa saja yang ada di dalamnya.

**Output:** 10 path file CSV. Perhatikan bahwa file `DDos` dan `PortScan` **muncul dua kali**. Penyebabnya, pola `*.csv` dan `**/*.csv` sama-sama mencocokkan file di folder teratas (`**` juga mencocokkan "nol subfolder"). Duplikasi ini **tidak berbahaya** karena hasil cell ini tidak dipakai di cell lain. `import os` di cell ini juga tidak terpakai.

> Cell ini boleh dihapus atau disederhanakan menjadi `sorted(GT_PATH.glob("*.csv"))`.

---

## Cell 3: Mengintip isi satu CSV (5 baris pertama)

Cell ini membaca 5 baris pertama file DDoS Jumat untuk melihat **struktur kolom**.

**Hal penting dari output:**
1. **CSV punya 85 kolom.** Hampir semuanya fitur flow numerik, misalnya `Flow Duration`, `Fwd Packet Length Mean`, dan seterusnya. Kolom-kolom ini yang biasa dipakai penelitian IDS berbasis flow (termasuk skripsi Abdul Aziz). **Skripsi Anda tidak memakainya.** Dari CSV, Anda hanya mengambil `Timestamp` dan `Label` sebagai acuan pelabelan. Ini salah satu pembeda utama skripsi Anda.
2. **Banyak nama kolom diawali spasi**, contohnya `' Source IP'`, `' Timestamp'`, `' Label'`. Kalau tidak dibersihkan, `df['Label']` akan error `KeyError`. Inilah alasan Cell 4 dibuat.
3. **Format timestamp `7/7/2017 3:30`.** Formatnya tanpa detik dan tanpa AM/PM. Padahal serangan DDoS terjadi **sore hari** (15:30). Hal ini ditangani di Cell 6.
4. **`encoding='latin-1'`** dipakai karena CSV mengandung byte `0x96` (karakter en-dash "–" pada label Web Attack). Byte ini tidak valid di UTF-8, sehingga pembacaan dengan UTF-8 akan crash.

---

## Cell 4: Membersihkan nama kolom

```python
df_check.columns = df_check.columns.str.strip()
```

`.str.strip()` membuang spasi di awal dan akhir setiap nama kolom.

**Output:**
- Semua nama kolom sudah bersih, misalnya `'Label'` dan `'Timestamp'`.
- `Kolom Label tersedia: True`. Kolom target bisa diakses.
- `Unique labels: ['BENIGN', 'DDoS']`. File DDoS hanya berisi dua kelas. Tulisan `<ArrowStringArray>` muncul karena pandas 3.x memakai tipe string berbasis Apache Arrow. Ini normal.
- `Timestamp sample: ['7/7/2017 3:30', ...]`. Ini mengonfirmasi format jam tanpa AM/PM.

---

## Cell 5: Mapping hari ke file CSV (`DAY_CSV_MAP`)

**Masalahnya:** Suricata menghasilkan **1 eve.json per hari**, sedangkan CIC-IDS2017 memecah ground truth Kamis dan Jumat menjadi **beberapa CSV per sesi** (pagi/sore). Dictionary ini menjembatani keduanya.

| Hari | Jumlah CSV | Isi |
|---|---|---|
| Monday | 1 | Hanya trafik normal |
| Tuesday | 1 | FTP-Patator, SSH-Patator |
| Wednesday | 1 | DoS (4 jenis) + Heartbleed |
| Thursday | 2 | Web Attack (pagi), Infiltration (sore) |
| Friday | 3 | Bot (pagi), PortScan, DDoS (sore) |

**Output:** Kedelapan file diberi tanda ✓, jadi semua path benar. Sebelum diperbaiki, file Infiltration Kamis akan ditandai ✗ karena salah nama.

---

## Cell 6: Membangun jendela waktu serangan ⭐ (cell paling penting)

Cell ini berisi dua fungsi.

### A. `parse_cic_timestamp()`: mengubah timestamp CSV ke UTC

Ada empat langkah. Berikut contohnya dengan baris Heartbleed `5/7/2017 3:12`:

| Langkah | Kode | Hasil |
|---|---|---|
| 1. Baca tanggal dengan format hari/bulan | `dayfirst=True` | 5 **Juli** 2017 03:12 (bukan 7 Mei) |
| 2. Koreksi AM/PM | jam 1–7 ditambah 12 jam | 5 Juli **15:12** |
| 3. Tempelkan zona waktu asli | `tz_localize('America/Halifax')` | 15:12 **ADT** (UTC−3) |
| 4. Konversi ke UTC | `tz_convert('UTC')` | **18:12 UTC** ✓ cocok dengan output |

**Kenapa jam 1–7 ditambah 12?** Dataset direkam pada jam kerja (sekitar 08:00–17:00). Jam `3:12` tidak mungkin berarti jam 3 pagi, jadi pasti 15:12.

**Kenapa ADT?** Lab CIC berada di University of New Brunswick, Kanada, yang memakai Atlantic Daylight Time pada bulan Juli. Asumsi ini sudah diverifikasi. Alert pertama Senin tercatat `18:56 +0700`, setara `08:56 ADT`, dan cocok dengan baris pertama CSV Senin `08:55:58`.

**Kenapa harus dibandingkan dalam UTC?** `eve.json` memakai WIB (+0700) karena WSL Anda diatur ke zona waktu Indonesia. Heartbleed pukul 18:12 UTC tercatat di eve.json sebagai **`2017-07-06T01:12+0700`**. Tanggalnya bahkan sudah berganti hari. Membandingkan string jam mentah pasti salah. Dengan menyamakan keduanya ke UTC, perbandingan menjadi apel-ke-apel.

### B. `build_attack_windows()`: membentuk jendela per jenis serangan

Untuk setiap CSV, fungsi ini melakukan langkah berikut:
1. **Membaca CSV** dengan `skipinitialspace=True`, lalu membersihkan nama kolom.
2. **`dropna(subset=['Timestamp','Label'])`** untuk membuang baris kosong. Beberapa CSV CIC-IDS2017 punya ribuan baris kosong di bagian akhir file.
3. **Normalisasi label.** Karakter `\x96` diganti menjadi `-`, sehingga `Web Attack – XSS` menjadi `Web Attack - XSS`.
4. **Membuang baris `BENIGN`.** Yang tersisa hanya baris serangan.
5. **`end_pad`.** Kalau timestamp CSV tidak punya detik, batas akhir ditambah 59 detik. Contohnya, baris terakhir `10:20` sebenarnya mencakup 10:20:00 sampai 10:20:59.
6. **Segmentasi.** Inilah inti fungsi ini, dijelaskan di bawah.

#### Kenapa perlu segmentasi?

Contohnya DoS slowloris hari Rabu. Timestamp serangannya setelah diurutkan:

```
09:01 | 09:48, 09:49, ..., 10:11 | 14:24, 14:25
```

Kalau hanya memakai `min` dan `max`, jendelanya menjadi **09:01–14:25**. Jendela selebar ini akan "menelan" DoS Hulk, GoldenEye, Slowhttptest, dan berjam-jam trafik normal. Akibatnya banyak alert normal salah dilabeli TP.

Kodenya bekerja seperti ini:
```python
seg_id = (ts.diff() > gap).cumsum()
```
| ts | 09:01 | 09:48 | 09:49 | … | 10:11 | 14:24 | 14:25 |
|---|---|---|---|---|---|---|---|
| `diff()` | – | 47 mnt | 1 mnt | … | 1 mnt | 4 jam | 1 mnt |
| `> 5 mnt` | F | **T** | F | … | F | **T** | F |
| `cumsum()` (id segmen) | 0 | 1 | 1 | … | 1 | 2 | 2 |

Hasilnya 3 segmen terpisah. Segmen 09:01 dan 14:24 adalah baris "nyasar" yang pendek, sedangkan segmen utamanya 09:48–10:11.

### Interpretasi output (dikonversi ke waktu lokal ADT)

Jendela hasil notebook dibandingkan dengan jadwal resmi CIC-IDS2017 dari paper Sharafaldin et al. (2018):

| Hari | Serangan | Hasil notebook (ADT) | Jadwal resmi | Cocok? |
|---|---|---|---|---|
| Tue | FTP-Patator | 09:17–10:20 | 09:20–10:20 | ✓ |
| Tue | SSH-Patator | 14:09–15:11 | 14:00–15:00 | ✓ |
| Wed | DoS slowloris | 09:48–10:11 | 09:47–10:10 | ✓ |
| Wed | DoS Slowhttptest | 10:15–10:37 | 10:14–10:35 | ✓ |
| Wed | DoS Hulk | 10:43–11:07 | 10:43–11:00 | ✓ |
| Wed | DoS GoldenEye | 11:10–11:19 | 11:10–11:23 | ✓ |
| Wed | Heartbleed | 15:12–15:32 | 15:12–15:32 | ✓ |
| Thu | Brute Force | 09:15–10:00 | 09:20–10:00 | ✓ |
| Thu | XSS | 10:15–10:35 | 10:15–10:35 | ✓ |
| Thu | SQL Injection | 10:40–10:42 | 10:40–10:42 | ✓ |
| Thu | Infiltration | 14:19 – 15:45 (3 segmen) | 14:19–15:45 | ✓ |
| Fri | Bot | 10:04–12:59 | 10:02–11:02 | ⚠ lebih lebar, mengikuti label di CSV |
| Fri | PortScan | 13:52–15:23 (beberapa segmen) | 13:55–15:29 | ✓ |
| Fri | DDoS | 15:56–16:16 | 15:56–16:16 | ✓ |

Total jendela per hari: Senin 0, Selasa 3, Rabu 7, Kamis 6, Jumat 9, jadi **25 jendela**. Tabel ini bisa langsung dipakai di **BAB III/IV** sebagai bukti validitas proses pelabelan.

---

## Cell 7: Parsing `eve.json` dan pelabelan

### Struktur `eve.json`
Satu file eve.json berisi **semua jenis event**: `flow`, `dns`, `http`, `tls`, `stats`, `fileinfo`, dan `alert`. Ukuran filenya 680 MB–1 GB per hari, tapi alert hanya sebagian kecil. Contoh satu baris alert (sudah diringkas):

```json
{"timestamp":"2017-07-03T18:56:38.109120+0700", "event_type":"alert",
 "src_ip":"192.168.10.9", "dest_ip":"192.168.10.3", "proto":"TCP",
 "alert":{"signature":"SURICATA STREAM CLOSEWAIT FIN out of window",
          "category":"Generic Protocol Command Decode", "severity":3}}
```

### Fungsi `label_alert()`
- Senin selalu dilabeli `FP`, karena seluruh trafik Senin normal.
- Hari lain: alert dicocokkan dengan setiap jendela. Kalau `start <= ts_utc <= end`, alert dilabeli `TP` beserta jenis serangannya. Kalau tidak masuk jendela mana pun, alert dilabeli `FP`.

### Fungsi `parse_eve_and_label()`
1. Membaca file baris demi baris. File **tidak** dimuat sekaligus ke RAM karena ukurannya ~1 GB.
2. **Filter cepat.** `if '"event_type":"alert"' not in line` mengecek string mentah sebelum `json.loads`. Parsing JSON itu mahal, jadi baris non-alert (yang jumlahnya mayoritas) langsung dilewati. Langkah ini mempercepat proses beberapa kali lipat.
3. Baris alert di-parse, timestamp-nya dikonversi ke UTC, lalu diberi label.
4. Sebelas field disimpan ke list, kemudian dijadikan DataFrame.

### Interpretasi output

| Hari | TP | FP | Total | % TP |
|---|---|---|---|---|
| Monday | 0 | 12.167 | 12.167 | 0% |
| Tuesday | 2.028 | 3.923 | 5.951 | 34% |
| Wednesday | 13.520 | 4.511 | 18.031 | 75% |
| Thursday | 26.424 | 3.170 | 29.594 | 89% |
| Friday | 4.783 | 3.909 | 8.692 | 55% |
| **Total** | **46.755** | **27.680** | **74.435** | **62,8%** |

Total **74.435 sama persis** dengan hitungan `grep` saat replay di WSL. Artinya **tidak ada alert yang hilang** saat parsing.

---

## Cell 8: Validasi (sanity check)

Ada tiga pemeriksaan:
1. **Senin harus 100% FP.** ✓ 12.167 FP dan 0 TP.
2. **Harus ada TP.** ✓ 46.755. Kalau hasilnya 0, berarti konversi zona waktu salah. Itulah yang akan terjadi dengan kode versi lama (`dayfirst=False`).
3. **Distribusi TP per jenis serangan.** Ke-14 jenis serangan mendapat TP. Artinya setiap serangan memicu minimal beberapa alert Suricata.

Yang mencolok: **Infiltration menyumbang 25.269 TP**, lebih dari separuh seluruh TP. Pembahasannya ada di bagian Temuan 1 di bawah.

---

## Cell 9: Menyimpan dataset

Dataset disimpan ke `data/processed/dataset_alert_labeled.csv` (74.435 baris, 11 kolom). `mkdir(parents=True, exist_ok=True)` membuat folder `processed/` kalau belum ada.

| Kolom | Peran di tahap berikutnya |
|---|---|
| `signature` | **Fitur (X)**, yaitu teks yang diolah dengan TF-IDF |
| `label` | **Target (y)**, berisi TP/FP |
| `day`, `timestamp`, `timestamp_utc` | Analisis dan tampilan dashboard |
| `category`, `severity`, `src_ip`, `dest_ip`, `proto` | Analisis dan tampilan dashboard (bukan fitur, sesuai batasan BAB III) |
| `attack_type` | Hanya untuk analisis. ⚠ **Jangan pernah dijadikan fitur.** Kolom ini diturunkan dari label, jadi memakainya sama dengan *data leakage*. |

---

## Cell 10: Statistik final korpus (cell yang Anda tambahkan)

Cell ini merangkum dataset untuk bahan BAB IV.
- **Distribusi kategori.** TP didominasi `A Network Trojan was detected` (23.735) dan `Generic Protocol Command Decode` (20.888). FP didominasi `Generic Protocol Command Decode` (14.748) dan `Unknown Traffic` (6.088).
- **Signature unik: 108.**
- Perkiraan split 80:20 adalah ~59.548 data latih dan ~14.887 data uji.

> Catatan kecil: komentar kodenya bertuliskan "top 15", tapi kode `groupby(level=0).head(5)` menampilkan 5 kategori per label (total 10 baris).

---

# 🔍 Temuan penting dari analisis dataset

Selain membaca output, saya menganalisis langsung isi `dataset_alert_labeled.csv`. Ada tiga hal yang **perlu Anda ketahui sebelum masuk Tahap 4**, karena hampir pasti akan ditanyakan dosen penguji.

## Temuan 1: Satu signature mendominasi separuh data TP

| Signature | Jumlah | % dari seluruh TP |
|---|---|---|
| `ET MALWARE Windows Microsoft Windows DOS prompt command Error not recognized` | 23.727 | **50,7%** |

Semua alert ini berasal dari **192.168.10.8 → 205.174.165.73**. 192.168.10.8 adalah PC korban (Windows Vista), dan 205.174.165.73 adalah mesin penyerang (Kali). Ini sesuai skenario Infiltration CIC-IDS2017: korban membuka file terinfeksi, lalu penyerang mengendalikannya lewat *reverse shell*. Jadi alert ini **memang TP asli**, bukan kesalahan pelabelan.

**Dampaknya:** model bisa terlihat sangat akurat hanya karena hafal satu string ini. Hal ini perlu dibahas di BAB IV, idealnya dengan melaporkan metrik per jenis serangan atau menjalankan eksperimen tambahan tanpa signature dominan.

## Temuan 2: Signature yang sama muncul di TP **dan** FP (label noise)

- **68 dari 108** signature muncul di kedua label.
- **43.644 alert (58,6%)** punya signature yang ambigu.

Contohnya:

| Signature | FP | TP |
|---|---|---|
| SURICATA STREAM CLOSEWAIT FIN out of window | 4.781 | 1.672 |
| SURICATA STREAM FIN out of window | 3.201 | 1.165 |
| SURICATA Kerberos 5 weak encryption parameters | 2.312 | 515 |
| ET INFO GNU/Linux APT User-Agent Outbound | 1.228 | 314 |

`CLOSEWAIT FIN out of window` adalah anomali TCP generik yang terus muncul sepanjang hari. Ia dilabeli TP hanya karena **kebetulan muncul saat jam serangan**, padahal belum tentu berasal dari mesin penyerang. Ini konsekuensi pelabelan **berbasis waktu saja**.

Karena fitur model **hanya teks signature**, input yang identik bisa punya label berbeda. Akibatnya ada **batas atas akurasi teoretis sebesar 89,6%**. Tidak ada model apa pun (RF, NB, bahkan deep learning) yang bisa melampaui angka ini dengan fitur signature saja. Kalau nanti RF mendapat akurasi sekitar 88%, artinya model sudah hampir optimal.

**Solusinya:** pelabelan **waktu + IP**. CSV ground truth juga memuat `Source IP` dan `Destination IP` pada setiap baris serangan, sehingga untuk setiap jendela kita bisa mengambil daftar IP yang terlibat. Dengan begitu, alert baru dilabeli TP kalau waktunya cocok **dan** IP-nya termasuk IP penyerang/korban. Label menjadi jauh lebih bersih, dan batas akurasi kemungkinan naik signifikan.

## Temuan 3: Hanya 108 teks unik dari 74.435 alert

Artinya setiap signature rata-rata muncul ~690 kali. Saat split 80:20 secara acak, hampir semua signature di data uji **sudah pernah muncul persis sama** di data latih. Model pada dasarnya menjadi tabel pencarian (*lookup table*).

Ini bukan kesalahan, tapi penguji bisa bertanya, "Kenapa perlu ML, bukan whitelist signature saja?" Jawaban yang kuat bisa didukung dengan **eksperimen tambahan**: split berdasarkan signature (`GroupShuffleSplit`), sehingga signature di data uji **belum pernah dilihat** model. Eksperimen ini membuktikan bahwa TF-IDF bisa menggeneralisasi lewat token bersama seperti `stream`, `invalid`, `ack`, atau `malware`. Hal ini juga memperkuat justifikasi pemakaian pipeline NLP, yang merupakan pembeda utama skripsi Anda.

---

## Rekomendasi langkah berikutnya

| # | Aksi | Prioritas |
|---|---|---|
| 1 | Menambah pelabelan **waktu + IP** (Temuan 2), lalu membandingkan distribusinya dengan versi waktu saja | Tinggi |
| 2 | Merencanakan pelaporan metrik per `attack_type` dan eksperimen tanpa signature dominan (Temuan 1) | Sedang |
| 3 | Menambah skenario evaluasi *unseen signature* di Tahap 5 (Temuan 3) | Sedang |
| 4 | Merapikan Cell 2 (glob duplikat, `import os`) dan komentar "top 15" di Cell 10 | Rendah |
