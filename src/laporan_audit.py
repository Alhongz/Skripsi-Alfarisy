"""Laporan Markdown sederhana dari tabel dan bukti audit."""
import json
from pathlib import Path

import pandas as pd


def table(df):
    """Tabel tanpa dependensi tambahan; tanda | pada label tidak memecah kolom."""
    df = df.copy().fillna("")
    def cell(value):
        return str(value).replace("|", " / ").replace("\n", " ").replace("\x96", r"\x96")
    lines = ["| " + " | ".join(map(cell, df.columns)) + " |", "| " + " | ".join(["---"] * len(df.columns)) + " |"]
    lines.extend("| " + " | ".join(map(cell, row)) + " |" for row in df.itertuples(index=False, name=None))
    return "\n".join(lines) + "\n"


def write_audit_report(project, full, resolved, samples, checks, events, gt_statistics, path):
    day = pd.crosstab(full.day, full.label).reindex(columns=["TP", "FP", "UNRESOLVED"], fill_value=0)
    day["coverage_pct"] = (100 * (day.TP + day.FP) / day.sum(axis=1)).round(3)
    signatures = pd.crosstab(full.signature_clean, full.label).reindex(columns=["TP", "FP", "UNRESOLVED"], fill_value=0)
    signatures["total"] = signatures.sum(axis=1)
    mixed = signatures[signatures.TP.gt(0) & signatures.FP.gt(0)]
    dominant = resolved[resolved.signature_clean.str.contains("dos prompt command error not recognized", regex=False)]
    quality = pd.crosstab(full.label, full.match_quality)
    reason = full.groupby(["label", "label_reason"]).size().reset_index(name="n")
    conflict = full[full.label_reason.eq("conflicting_benign_attack")].candidate_gt_labels.value_counts().rename_axis("kandidat").reset_index(name="n")
    legacy = []
    for scenario in ["signature", "random"]:
        folder = Path(project) / "data/processed/tfidf_v2" / scenario
        train = pd.read_csv(folder / "train.csv", dtype=str, keep_default_na=False)
        test = pd.read_csv(folder / "test.csv", dtype=str, keep_default_na=False)
        legacy.append({"split_lama": scenario, "train": len(train), "test": len(test),
                       "flow_overlap": len(set(train.flow_group) & set(test.flow_group)),
                       "signature_overlap": len(set(train.signature_clean) & set(test.signature_clean))})
    lines = ["# Audit labeling v2 dan rancangan evaluasi", "",
        "Tanggal 12 Oktober 2026. Repositori utama: `D:/NGODING/SEMESTER7/Github/Skripsi-Alfarisy`. "
        "Sumber EVE, ground truth, dataset, label, notebook lama, dan model lama dipertahankan.",
        "\n## 1. Apa arti label?\n",
        "**Positif (`TP`)**: pada tuple dua arah, protokol, hari, dan interval waktu yang sesuai, semua kandidat CSV mempunyai label selain BENIGN. "
        "**Negatif (`FP`)**: semua kandidat yang sesuai berlabel BENIGN. "
        "**UNRESOLVED**: bukti tidak cukup, tidak dapat dicocokkan, rusak, atau kandidat BENIGN dan serangan bertentangan. "
        "Tidak menemukan pasangan tidak dianggap FP. Konflik beberapa jenis serangan tetap TP dengan attack_type ambigu; kasus ini tidak muncul pada artefak aktual.",
        "\nTP/FP di sini adalah **asosiasi alert dengan kelas flow**, bukan keputusan pakar mengenai ketepatan rule. "
        "Alert anomali TCP pada flow BENIGN bisa benar mendeteksi anomali; alert pada flow serangan belum tentu mendeteksi serangan itu. "
        "Karena itu istilah false positive keamanan dan pengurangan false alarm belum dapat diklaim hanya dari label ini.",
        "\n## 2. Pemeriksaan implementasi dan artefak\n",
        table(checks),
        f"Seluruh {len(full):,} alert cocok kembali pada identitas sumber, label, alasan, kandidat, referensi, kualitas, eligibility, dan flow_group. "
        "Subset training, strict, dan preprocessing juga dibandingkan seluruh kolomnya dengan subset yang seharusnya. "
        "Tidak ditemukan perbedaan; tidak ada relabeling. Ini **uji reproduksi dengan implementasi yang sama**, sehingga tidak membuktikan parser/ground truth bebas kesalahan sistematis. "
        "Penelusuran sampel menambah pemeriksaan aritmetika dari field mentah dengan parser terpisah, tetapi bukan pengganti validasi paket oleh pakar.",
        "\nKode sesuai definisi operasional di atas. Pemeriksaan kandidat dilakukan sebelum konsensus; key dengan GT invalid dikarantina untuk satu hari. "
        "Catatan kode: setiap string label nonkosong selain BENIGN dianggap serangan; untuk dataset ini perlu memeriksa daftar label CSV, bukan menganggap parser mengenali label baru secara umum. "
        "Kolom signature tidak dipakai menentukan label. Pencocokan tuple mempertahankan pasangan IP–port dan membedakan TCP/UDP.",
        "\n## 3. Kualitas dan cakupan\n", table(day.reset_index()),
        f"Cakupan resolved: **{len(resolved):,}/{len(full):,} = {100*len(resolved)/len(full):.3f}%**. "
        "Cakupan ini berlaku pada alert yang dihasilkan replay, bukan seluruh trafik atau seluruh serangan PCAP. "
        "UNRESOLVED tidak masuk training/evaluasi biner dan harus tetap diperiksa manual dalam simulasi triase.",
        "\nAlasan status:\n", table(reason), "\nKandidat BENIGN–serangan yang bertentangan:\n", table(conflict),
        "\nKualitas waktu:\n", table(quality.reset_index()),
        f"Jumlah kandidat GT maksimum {full.match_count.astype(int).max()}. Kandidat yang setuju kelas belum tentu merupakan satu flow yang berhasil diidentifikasi secara unik. "
        "Timestamp tolerance tidak berarti label pasti salah; interval core juga tidak memastikan GT benar.",
        "\n## 4. Asumsi waktu dan risiko labeling\n",
        "1. CSV dibaca hari/bulan/tahun; tanggal harus cocok hari rekaman. Waktu lokal diasumsikan America/Halifax (UTC−3 pada Juli 2017), EVE mempunyai offset eksplisit dan dikonversi ke UTC.\n"
        "2. Jam 1–7 pada CSV tanpa AM/PM ditambah 12 jam, lalu hanya jam 08–18 diterima. Ini asumsi format dataset, bukan parser umum atau hasil sinkronisasi jam dari PCAP.\n"
        "3. Flow Duration diasumsikan mikrodetik. Nilai negatif, noninteger, lebih dari sehari, atau kosong ditolak. Label kosong dan timestamp invalid juga ditolak.\n"
        "4. Timestamp dianggap **dipotong**, bukan dibulatkan: awal sebenarnya berada di [t,t+q), q=60 detik atau 1 detik. Jika konvensi sumber ternyata berbeda, sebagian hasil tolerance dapat berubah.\n"
        "5. Interval kandidat [t,t+q+d), batas kanan tidak ikut; interval core [t+q,t+d], kosong bila d<q. Core adalah uji lebih konservatif di bawah asumsi yang sama.\n"
        "6. Satu GT invalid mengarantina tuple terkait sepanjang hari. Ini dapat mengurangi coverage. Baris GT invalid dengan tuple yang tidak dapat diparse tidak dapat ditautkan; tidak ada jaminan kelengkapan untuk kasus semacam itu.\n",
        table(gt_statistics),
        "Jadwal publik CIC dapat memberi konteks eksperimen, tetapi tidak membuktikan seluruh interval/label per flow. "
        "Perlu memeriksa proses ekspor timestamp, versi CICFlowMeter, dan paket sumber untuk menyelesaikan asumsi pembulatan, jam, serta satuan/durasi.",
        "\n## 5. Pengulangan signature dan flow\n", table(mixed.reset_index()),
        f"Terdapat {len(mixed)} signature campuran pada {int(mixed[['TP','FP']].sum().sum()):,} alert resolved. "
        "Input teks identik tidak membawa informasi konteks untuk membedakan kedua label itu. "
        f"Signature DOS prompt menyumbang {len(dominant):,} alert positif dari {dominant.flow_group.nunique()} flow. "
        "Banyak alert bukan berarti banyak insiden independen. Ketergantungan ini perlu dibahas bersama metrik berbobot sama per flow.",
        "\n## 6. Sampel audit dan pemisahan dua jenis ketepatan\n",
        f"Dipilih {len(samples)} alert secara purposif. Baca [sampel audit](sampel_audit_labeling_v2.md); "
        "data mentah tersimpan di `data/processed/audit_evaluasi_v2_20261012/sampel_audit.jsonl`. "
        "Setiap sampel menyertakan alert EVE asli, kandidat GT, interval, alasan, SID/GID/revisi, pcap_cnt/tx_id jika tersedia, serta event konteks yang tersedia. "
        "Jumlah sampel tidak boleh dipakai menghitung estimasi akurasi label populasi karena desainnya bukan sampel acak representatif.",
        "\n**Ketepatan pencocokan**: apakah tuple/waktu/konsensus diterapkan benar pada berkas yang ada. "
        "**Makna keamanan**: apakah kondisi rule benar terpenuhi dan apakah alert relevan terhadap serangan. "
        "Seluruh putusan keamanan sampel masih belum final tanpa pemeriksaan rule dan paket/stream. ID rule atau nomor paket hanya penunjuk bukti, bukan isinya.",
        "\nJenis event dalam EVE:\n", table(events),
        "\n## 7. Kebocoran data dan rancangan yang ditetapkan sebelum skor baru\n", table(pd.DataFrame(legacy)),
        "Split lama memisahkan signature atau baris, tetapi masih berbagi flow. Angka lama tetap disimpan sebagai hasil pilot dan tidak diklaim mengukur generalisasi ke flow baru. "
        "Normalisasi teks tidak mempelajari statistik corpus. TF-IDF dan lookup lama memang hanya fit train, tetapi itu tidak menghilangkan dependensi flow pada split tersebut.",
        "\nEvaluasi baru menggunakan **StratifiedGroupKFold 5 fold, shuffle=True, random_state=42**, "
        "dengan kelompok hari + tuple dua arah. Kelompok ini lebih konservatif daripada flow_id: beberapa sesi Suricata dengan tuple sama pada hari sama tetap bersama, "
        "agar kandidat CSV yang sama juga tidak menyeberangi train/test. Setiap fold diuji untuk nol overlap flow, tuple, dan gt_refs. "
        "Signature boleh sama; pertanyaannya adalah klasifikasi koneksi lain pada korpus yang sama, bukan signature baru, hari baru, atau jaringan baru.",
        "\nTF-IDF di-fit ulang hanya pada train setiap fold; unigram, token_pattern `(?u)\\b\\w+(?:[.-]\\w+)*\\b`, lowercase=False, min_df=1, max_df=1.0, smooth_idf=True, norm=l2. "
        "Lookup mayoritas signature dan fallback mayoritas global hanya dihitung dari train, seri memilih TP. Pembanding: selalu FP, selalu TP, mayoritas train, lookup. "
        "RF tetap memakai konfigurasi awal 100 pohon, gini, max_depth=None, min_samples_split=2, min_samples_leaf=1, max_features=sqrt, bootstrap=True, class_weight=None, seed=42. "
        "Tidak ada tuning, pemilihan threshold, atau pemilihan seed berdasarkan skor test. Label hanya dipakai untuk stratifikasi dan penilaian test, bukan belajar dari test.",
        "\nLaporkan setiap fold, mean±SD (deskriptif, bukan confidence interval), dan prediksi out-of-fold/OOF yang menguji setiap baris tepat sekali. "
        "Utama: balanced accuracy, macro-F1, recall positif, FPR, jumlah negatif tersisih, dan jumlah positif ikut tersisih. "
        "Tambahkan bobot total satu per flow untuk menunjukkan dampak alert berulang. Flow belum tentu insiden independen. "
        "Analisis sensitivitas tanpa signature dominan memakai aturan yang sudah ditentukan dari audit, bukan dipilih setelah skor; laporkan terpisah tanpa mengubah sumber.",
        "\nGeneralisasi signature baru tetap pertanyaan terpisah. Split signature lama tidak cukup karena flow overlap; desain berikutnya perlu memisahkan komponen keterkaitan signature–flow "
        "atau mengeluarkan flow yang melintasi sisi train/test dan melaporkan data yang terbuang. Jika kelompok terlalu besar, hasil tidak boleh dipaksa seimbang dengan membocorkan flow. "
        "Evaluasi baru ini eksploratif pada dataset yang sudah pernah diperiksa, bukan holdout eksternal yang belum pernah disentuh.",
        "\n## 8. Bukti yang belum tersedia dan tindakan berikutnya\n",
        "Pencarian berkas pada repositori saat audit tidak menemukan PCAP/PCAPNG, snapshot `.rules`, `suricata.yaml`, `suricata.log`, atau `stats.log`. "
        "Dokumen konteks menyebut Suricata 7.0.3 dan replay single/-k none; itu catatan konfigurasi, belum bukti log replay. Tidak perlu mengunggah seluruh PCAP untuk memulai verifikasi sampel.",
        "\nYang diperlukan secara spesifik:\n\n"
        "- Snapshot ruleset **yang dipakai saat replay**, termasuk stream-events/decode-events dan custom rules; cocokkan GID:SID:rev pada daftar sampel. Rule versi sekarang belum tentu sama.\n"
        "- Potongan paket beserta konteks stream dua arah untuk tuple dan waktu pada sampel. Sertakan pemetaan file PCAP asal serta nomor frame asli yang dirujuk pcap_cnt; jangan menganggap penomoran bertahan setelah ekspor potongan. Untuk alert stateful, satu paket pemicu saja dapat tidak cukup.\n"
        "- Pemetaan pasti lima EVE ke PCAP, terutama Tuesday-WorkingHours_2.pcap, perintah replay lengkap, versi/build Suricata, yaml, konfigurasi rules, suricata.log/stats.log.\n"
        "- Asal delapan CSV, versi/prosedur CICFlowMeter dan ekspor timestamp/durasi untuk memastikan pemotongan waktu, AM/PM, dan zona waktu.\n"
        "- Pemeriksaan pakar untuk kasus BENIGN+serangan, tuple rusak, signature campuran, dan signature DOS prompt; beri status belum dapat disimpulkan bila buktinya kurang.\n",
        "## 9. Jejak perubahan dan cara menjalankan\n",
        "Ditambahkan notebook 05, modul `src/audit_labeling_v2.py`, `src/evaluasi_flow.py`, `src/laporan_audit.py`, serta tes. "
        "Laporan/sampel adalah keluaran audit yang diminta, bukan manifest atau pemeriksaan hash. Dataset lama tidak ditulis ulang. "
        "Buka notebook 05 dari repo utama dan Run All untuk reproduksi; pembacaan EVE/GT besar memerlukan waktu. "
        "Keputusan perubahan label di masa depan harus memakai bukti kasus, versi keluaran baru, dan tabel perubahan, bukan target skor.",
        "\n## 10. Referensi metode\n",
        "- [EVE Suricata 7.0.3](https://docs.suricata.io/en/suricata-7.0.3/output/eve/eve-json-output.html): metadata flow/transaksi/rule/payload tergantung konfigurasi logging.\n"
        "- [CIC-IDS2017](https://www.unb.ca/cic/datasets/ids-2017.html): konteks sumber dataset; jadwal tidak menggantikan audit paket.\n"
        "- [StratifiedGroupKFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html): grup tidak boleh terpecah; stratifikasi dapat tidak seimbang bila grup besar.\n"
        "- [Data leakage](https://scikit-learn.org/stable/common_pitfalls.html#data-leakage): transformasi yang belajar dari data hanya fit train.\n",
        "## Lampiran A. Seluruh distribusi signature\n", table(signatures.sort_values("total", ascending=False).reset_index()),
    ]
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def write_sample_report(samples, path):
    explanations = {
        "flow_consensus": "Semua kandidat yang cocok menyepakati kelas flow. BENIGN menghasilkan FP; label serangan menghasilkan TP. Kesepakatan kelas tidak memastikan kandidat flow tunggal.",
        "conflicting_benign_attack": "Ada kandidat BENIGN dan kandidat serangan pada waktu yang sama. Bukti tidak cukup untuk memilih salah satunya, sehingga keputusan ditahan sebagai UNRESOLVED.",
        "invalid_ground_truth_for_tuple": "Ada baris GT rusak pada tuple ini. Walaupun kandidat valid mungkin tersedia, kebijakan v2 mengarantina tuple sepanjang hari agar kandidat rusak tidak diabaikan secara sepihak.",
        "outside_flow_interval": "Tuple ditemukan di GT, tetapi waktu alert berada di luar semua interval yang mungkin. Flow terdekat ditampilkan sebagai pembanding, bukan bukti BENIGN.",
        "tuple_not_in_ground_truth": "Tidak ditemukan pasangan tuple yang valid di GT untuk hari ini. Tidak ada dasar menetapkan serangan atau BENIGN.",
        "unsupported_or_missing_tuple": "Protokol atau metadata endpoint tidak dapat dicocokkan dengan tuple TCP/UDP; tidak dipaksa menjadi FP.",
    }
    lines = ["# Sampel audit labeling v2", "",
             "12 Oktober 2026. Sampel purposif, bukan estimasi akurasi populasi. JSON EVE lengkap dan baris CSV sumber ada di "
             "`data/processed/audit_evaluasi_v2_20261012/sampel_audit.jsonl`. Referensi CSV adalah nomor record + header; "
             "bila CSV mempunyai record multiline atau baris fisik kosong yang dilewati parser, jangan langsung menganggapnya nomor baris editor."]
    for number, sample in enumerate(samples.values(), 1):
        row, raw = sample["stored"], sample["raw_alert"]
        rule = raw.get("alert", {})
        lines += [f"\n## {number}. {sample['alert_id']} — {row['label']}\n",
            "Alasan pemilihan: " + "; ".join(sample["selection_reason"]),
            f"\nAlert asal: `data/eve_json/eve_{row['day']}.json`, baris **{row['eve_line']}**. "
            f"Waktu `{row['timestamp']}` = `{row['timestamp_utc']}` UTC.\n",
            f"Signature: **{row['signature']}**. Tuple `{row['src_ip']}:{row['src_port']} ↔ {row['dest_ip']}:{row['dest_port']}` ({row['proto']}). "
            f"Flow `{row['flow_group']}`, mulai `{row['flow_start']}`.\n",
            f"Keputusan tersimpan **{row['label']}**, alasan `{row['label_reason']}`, kualitas `{row['match_quality']}`, "
            f"kandidat {row['match_count']}, label kandidat `{row['candidate_gt_labels'] or 'tidak ada'}`. "
            f"Tuple invalid: {sample['invalid_tuple']}.\n",
            "Penjelasan keputusan: " + explanations.get(row["label_reason"], "Periksa definisi keputusan pada laporan utama.") + "\n",
            f"Referensi rule GID:SID:rev = `{rule.get('gid', 'tidak tersedia')}:{rule.get('signature_id', 'tidak tersedia')}:{rule.get('rev', 'tidak tersedia')}`. "
            f"pcap_cnt=`{raw.get('pcap_cnt', 'tidak tersedia')}`, tx_id=`{raw.get('tx_id', 'tidak tersedia')}`, app_proto=`{raw.get('app_proto', 'tidak tersedia')}`. "
            f"Rule mentah: {'tersedia di JSON sampel' if rule.get('rule') else 'tidak tersedia'}. "
            f"Payload/paket tertanam: {', '.join(k for k in ['packet','payload','payload_printable','http_body','http_body_printable'] if k in raw) or 'tidak tersedia'}.\n",
        ]
        if raw.get("http"):
            lines.append("HTTP yang tertanam pada alert: `" + json.dumps(raw["http"], ensure_ascii=False) + "`.\n")
        for kind, title in [("candidate_flows", "Semua kandidat cocok"), ("nearest_nonmatching_flows", "Flow terdekat yang tidak cocok")]:
            lines.append(f"\n**{title}**\n")
            records = []
            t = pd.Timestamp(row["timestamp_utc"]) if row["timestamp_utc"] else pd.NaT
            for flow in sample[kind]:
                records.append({"GT reference": flow["reference"], "label": flow["label"], "start UTC": flow["start"],
                                "end eksklusif UTC": flow["end"], "core start": flow["core_start"], "core end": flow["core_end"],
                                "t-start detik": (t-pd.Timestamp(flow["start"])).total_seconds(), "end-t detik": (pd.Timestamp(flow["end"])-t).total_seconds()})
            lines.append(table(pd.DataFrame(records)) if records else "Tidak tersedia/tidak ada.\n")
        lines.append("\n**Baris ground truth asal**\n")
        records = [{"reference": g["reference"], **g["raw"], "valid": g["valid"]} for g in sample["ground_truth_rows"]]
        lines.append(table(pd.DataFrame(records)) if records else "Tidak ada baris yang dapat dirujuk untuk tuple ini.\n")
        lines += ["\n**Konteks EVE**\n", f"Jumlah event pada flow: `{json.dumps(sample['context_counts'])}`. "
                  "Contoh berikut dibatasi tiga per jenis; flow sama belum berarti transaksi pemicu sama.\n"]
        contexts = []
        for item in sample["context_events"]:
            event = item["event"]
            details = {}
            if "flow" in event:
                details = {k: event["flow"].get(k) for k in ["start", "end", "state", "pkts_toserver", "pkts_toclient"]}
            elif "http" in event:
                details = {k: event["http"].get(k) for k in ["hostname", "url", "http_method", "status"]}
            contexts.append({"baris EVE": item["eve_line"], "jenis": event.get("event_type"), "timestamp": event.get("timestamp"),
                             "tx_id": event.get("tx_id", "tidak tersedia"), "tx sama": item["same_tx_id"],
                             "ringkasan": json.dumps(details, ensure_ascii=False) if details else "Detail ada pada JSONL sampel."})
        lines.append(table(pd.DataFrame(contexts)) if contexts else "Tidak ada event konteks yang tersedia.\n")
        if rule.get("metadata"):
            lines.append("Metadata rule yang tersedia (bukan isi rule): `" + json.dumps(rule["metadata"], ensure_ascii=False) + "`.\n")
        lines += ["\n**Putusan pencocokan:** " + sample["matching_verdict"],
                  "\n**Putusan keamanan:** " + sample["security_verdict"]]
    Path(path).write_text("\n".join(lines), encoding="utf-8")


def append_evaluation_report(path, folds, metrics, oof, full_count):
    pooled = metrics[metrics.fold.eq("pooled_oof")]
    per_fold = metrics[~metrics.fold.eq("pooled_oof")]
    measured = ["balanced_accuracy", "macro_f1", "recall_TP", "fpr", "negative_reduction", "positive_loss"]
    mean_sd = per_fold.groupby(["scenario", "model"])[measured].agg(["mean", "std"]).round(5)
    mean_sd.columns = ["_".join(c) for c in mean_sd.columns]
    primary = ["scenario", "model", "n", "accuracy", "balanced_accuracy", "macro_f1", "precision_TP", "recall_TP", "fpr"]
    triage = ["scenario", "model", "n_positive", "n_negative", "negative_removed", "positive_removed", "negative_reduction", "positive_loss", "total_reduction"]
    flow = ["scenario", "model", "balanced_accuracy_flow_weighted", "macro_f1_flow_weighted", "positive_flows", "positive_flows_all_removed", "positive_flows_any_removed"]
    lines = ["\n## 11. Hasil evaluasi awal konfigurasi tetap\n", table(folds.round(5)),
        "\n### Hasil gabungan OOF\n", table(pooled[primary].round(5)),
        "\n### Rata-rata dan simpangan baku antar fold\n", table(mean_sd.reset_index()),
        "\nSD di atas bukan ketidakpastian populasi atau interval kepercayaan. Komposisi fold sangat dipengaruhi grup besar. "
        "OOF menggabungkan prediksi lima model berbeda, bukan hasil satu model deploy.\n",
        "### Simulasi triase pada label operasional\n", table(pooled[triage].round(5)),
        "Negatif tersisih = aktual FP yang diprediksi FP. Pengurangan negatif = negatif tersisih / seluruh aktual FP test. "
        "Positif ikut tersisih = aktual TP yang diprediksi FP; positive_loss = jumlah itu / seluruh aktual TP test = 1−recall TP. "
        "FPR = aktual FP yang diprediksi TP / seluruh aktual FP, sehingga bukan metrik keselamatan yang cukup jika berdiri sendiri. "
        "Total reduction memakai denominator resolved test, bukan seluruh alert. Tidak ada alert benar-benar dihapus.\n",
        "### Pemeriksaan dampak pengulangan flow\n", table(pooled[flow].round(5)),
        "Bobot setiap alert = 1/jumlah alert dalam flow pada test; total bobot satu per flow. "
        "Ini pemeriksaan sensitivitas bobot, bukan bukti flow saling independen dan bukan pelatihan ulang dengan bobot. "
        "Positive_flows_all_removed berarti semua alert positif dalam flow tersebut tersisih, bukan seluruh insiden pasti tidak terdeteksi.\n",
    ]
    complete = pooled[pooled.scenario.eq("lengkap")].copy()
    complete["reduction_all_alerts_if_unresolved_retained"] = complete.total_removed / full_count
    lines += ["### Jika UNRESOLVED tetap diteruskan untuk pemeriksaan\n",
              table(complete[["model", "total_removed", "reduction_all_alerts_if_unresolved_retained"]].round(5)),
              "Denominator seluruh korpus termasuk unresolved. Ini simulasi akuntansi OOF pada dataset ini; "
              "belum merupakan kebijakan triase untuk data baru atau penghematan waktu analis yang terukur.\n"]
    for scenario in pooled.scenario.unique():
        rows = pooled[pooled.scenario.eq(scenario)].set_index("model")
        rf, lookup = rows.loc["random_forest"], rows.loc["lookup"]
        lines.append(f"**{scenario}:** RF menyisihkan {int(rf.negative_removed):,} negatif dan {int(rf.positive_removed):,} positif "
                     f"(recall TP {rf.recall_TP:.2%}); lookup menyisihkan {int(lookup.negative_removed):,} negatif dan "
                     f"{int(lookup.positive_removed):,} positif. Selisih balanced accuracy RF−lookup = "
                     f"{rf.balanced_accuracy-lookup.balanced_accuracy:+.5f}. Nilai ini harus dibaca bersama kehilangan positif, bukan akurasi saja.\n")
    main_predictions = oof[oof.scenario.eq("lengkap")]
    different = main_predictions[main_predictions.lookup.ne(main_predictions.random_forest)]
    lines += ["\n### Di mana RF dan lookup berbeda?\n",
              table(different.groupby(["signature_clean", "label", "lookup", "random_forest"]).size().reset_index(name="n")),
              "Pada skenario lengkap terdapat enam negatif tambahan yang disisihkan RF, disertai enam positif tambahan yang tersisih. "
              "Sebagian perbedaan positif terjadi pada signature Heartbleed yang jarang. Selisih accuracy agregat nol dapat menyembunyikan pertukaran jenis kesalahan ini. "
              "Pada sensitivitas tanpa signature dominan, seluruh prediksi RF dan lookup identik.\n",
              "Pada data lengkap, 175/2.747 flow positif seluruh alert positifnya tersisih oleh RF (6,37%), "
              "dibanding kehilangan 178/35.100 alert positif (0,51%). Karena itu persentase alert saja tidak cukup. "
              "Dua flow DOS prompt masih mempunyai beberapa alert signature lain; mengeluarkan signature dominan tidak berarti mengeluarkan kedua flow tersebut seluruhnya.\n",
              "Mayoritas-train mempunyai balanced accuracy 0,5 pada setiap fold, tetapi pooled OOF dapat di bawah 0,5 karena kelas fallback "
              "berubah menurut komposisi train setiap fold. Mean fold dan pooled OOF memakai pembobotan berbeda; keduanya bukan angka yang harus sama.\n"]
    lines += ["\nData sensitivitas tanpa signature dominan merupakan populasi berbeda; jangan membandingkan skor seolah memakai test yang sama. "
              "Penghapusan hanya untuk eksperimen tambahan di memori, sumber tetap utuh. "
              "Tidak ada kesimpulan keunggulan statistik RF dari selisih kecil, dan belum ada bukti cukup untuk menekan alert produksi.\n",
              "Artefak: `folds.csv`, `metrics.csv`, dan `oof_predictions.csv` di `data/processed/audit_evaluasi_v2_20261012/`. "
              "Prediksi menyimpan fold, alert_id, flow_group, kelompok koneksi, label, coverage lookup, dan hasil semua pembanding. "
              "Metrik tiap fold serta OOF dapat diperiksa kembali dari prediksi. Model lama tetap utuh; model CV tidak dijadikan model deployment.\n"]
    with Path(path).open("a", encoding="utf-8") as file:
        file.write("\n".join(lines))
    text = Path(path).read_text(encoding="utf-8")
    summary = """\n**Ringkasan untuk dibaca dahulu**

- Implementasi cocok dengan definisi **asosiasi flow** dan hasil lama dapat direproduksi. Ini belum memvalidasi makna keamanan setiap alert.
- Cakupan label biner 92,77%; 82,77% data resolved bergantung pada toleransi timestamp. Asumsi waktu tetap menjadi keterbatasan utama.
- Evaluasi baru memisahkan flow, tuple per hari, dan kandidat GT. Signature boleh berulang; hasil tidak membuktikan kemampuan menghadapi signature baru.
- RF dan lookup sama-sama memperoleh accuracy OOF sekitar 97,89%. RF menyisihkan enam negatif tambahan sekaligus enam positif tambahan. Manfaat tambahan RF belum meyakinkan.
- RF menyisihkan 178 alert positif dari 175 flow positif. Hasil ini belum cukup untuk penekanan alert otomatis.
- Tidak ada label sumber, notebook lama, model lama, atau antarmuka yang diubah. Tidak ada tuning.

Baca bagian 1 untuk arti label, bagian 3–6 untuk kualitas/bukti, dan bagian 11 untuk hasil. Lampiran A memuat seluruh signature. Bukti setiap contoh ada di `sampel_audit_labeling_v2.md`.
"""
    text = text.replace("# Audit labeling v2 dan rancangan evaluasi\n", "# Audit labeling v2 dan rancangan evaluasi\n" + summary, 1)
    Path(path).write_text(text, encoding="utf-8")


def append_replay_report(path, stats, duplicates, samples, full, oof):
    """Temuan asal data harus mendahului interpretasi skor yang sudah dihitung."""
    final_stats = stats.groupby(["day", "inferred_run"], sort=False).tail(1)
    final_stats = final_stats[["day", "inferred_run", "eve_line", "stats_timestamp", "uptime", "decoder_packets",
                               "detect_alerts", "alert_queue_overflow", "reassembly_gap", "stream_depth_reached", "rules_loaded", "rules_failed", "last_reload"]]
    available = pd.DataFrame([
        {"bukti": name, "sampel_memiliki": sum(field in s["raw_alert"] for s in samples.values())}
        for name, field in [("pcap_cnt", "pcap_cnt"), ("tx_id", "tx_id"), ("HTTP tertanam", "http"), ("packet", "packet"), ("payload", "payload")]
    ])
    count_rows = sum(s.get("raw_candidate_rows_checked", 0) for s in samples.values())
    no_rows = sum(s.get("raw_candidate_rows_checked", 0) == 0 for s in samples.values())
    by_model = oof[oof.scenario.eq("lengkap")].set_index("alert_id")
    eligible_pairs = duplicates[duplicates.alert_id_first.isin(by_model.index) & duplicates.alert_id_later.isin(by_model.index)]
    crossing = sum(by_model.loc[row.alert_id_first, "fold"] != by_model.loc[row.alert_id_later, "fold"] for row in eligible_pairs.itertuples())
    lines = ["\n## 12. Temuan tambahan: asal replay Jumat perlu dibenahi sebelum kesimpulan akhir\n",
        "Pemeriksaan statistik EVE menemukan **dua rangkaian replay Jumat**. Uptime dan counter paket kembali turun, "
        "waktu `last_reload` berubah, dan timestamp paket yang sama muncul kembali. "
        "Counter akhir pertama 863 alert (3.192.065 paket); kedua 7.829 alert (9.997.874 paket). Jumlahnya tepat 8.692 alert CSV Jumat. "
        "Batas rangkaian yang diinferensikan berada setelah baris EVE Jumat 71.996; asal perintah dan file PCAP masih perlu dikonfirmasi dari log replay.\n",
        table(final_stats),
        f"Ditemukan **{len(duplicates):,} pasangan satu-ke-satu** yang sama pada timestamp, SID, teks signature, tuple/protokol, dan pcap_cnt "
        "antara kedua rangkaian Jumat, tetapi flow_id berbeda. Penjodohan memakai nomor kemunculan agar alert berulang dengan identitas sama tidak menghasilkan perkalian pasangan. "
        "Ini bukti pengulangan metadata alert, belum perbandingan bytes paket. Sebanyak 835 pasangan berlabel FP dan 22 pasangan UNRESOLVED; label pasangan sama.\n",
        table(duplicates[["alert_id_first", "alert_id_later", "signature", "label_first", "flow_group_first", "flow_group_later"]].head(8)),
        "**Dampak:** day:flow_id saja tidak cukup melindungi dari pengulangan lintas replay dengan ID flow berbeda. "
        f"Kelompok hari+tuple yang dipakai evaluasi ini menempatkan seluruh {len(eligible_pairs)} pasangan resolved pada fold sama: "
        f"**{crossing} pasangan melintasi fold**. Jadi pengulangan yang teridentifikasi tidak bocor pada split baru, "
        "tetapi tetap membobot ulang distribusi alert negatif dan jumlah flow. Nilai per-alert maupun per-flow karenanya masih bersifat sementara pada korpus yang tercampur.\n",
        "Counter akhir menunjukkan rules_loaded sama (52.468) dan rules_failed/alert_queue_overflow nol pada snapshot itu. "
        "Kesamaan jumlah rule tidak membuktikan snapshot rule sama. Reassembly_gap dan stream_depth_reached juga tidak nol; "
        "jangan menganggap seluruh payload pasti diperiksa lengkap. Counter yang nol bukan jaminan tidak ada kehilangan di PCAP asal. "
        "Timestamp stats adalah waktu replay tahun 2026; timestamp alert adalah waktu paket tahun 2017. Keduanya tidak boleh dicampur untuk labeling.\n",
        "**Tindakan berikutnya yang spesifik:** konfirmasi apakah output replay pertama ditambahkan ke file Jumat yang sama. "
        "Sediakan log kedua replay, perintahnya, snapshot rule/config, dan identitas PCAP. Jika confirmed, buat keluaran replay baru dalam direktori kosong "
        "atau turunkan dataset versi baru yang memilih sesi tervalidasi, dengan tabel baris yang dikeluarkan dan alasannya. "
        "Jangan menghapus 857 pasangan atau 863 alert awal secara otomatis: ada enam alert awal tanpa pasangan dan pencatatan berulang dalam sesi yang juga perlu dipahami. "
        "Audit ini menyimpan semua label dan hasil pilot, tanpa memilih pembersihan berdasarkan skor.\n",
        "### Bukti sampel yang benar-benar tersedia\n", table(available),
        f"Ada {len(samples)} sampel (35 FP, 24 TP, 10 UNRESOLVED). Sebanyak {count_rows} referensi kandidat/flow terdekat "
        "diperiksa ulang dari field mentah dengan datetime standar, terpisah dari parser/classifier v2; semua relasi tuple/interval yang diperiksa sesuai. "
        f"Pada {no_rows} sampel tidak ada kandidat valid untuk uji interval terpisah. Ini belum memvalidasi konvensi timestamp dengan PCAP. "
        "Tidak ada rule mentah atau packet/payload bytes pada sampel. Tujuh sampel memiliki event konteks dengan tx_id sama; "
        "informasi HTTP/flow membantu penelusuran tetapi bukan pembuktian keamanan final. Seluruh 69 putusan keamanan tetap belum dapat disimpulkan.\n",
        "### Keterwakilan serangan\n",
        table(full[full.label.eq("TP")].groupby(["day", "attack_type"]).size().reset_index(name="alert_positif")),
        "Tidak ada TP Selasa pada hasil v2, walaupun CSV memuat FTP/SSH-Patator. Tidak ada TP Web Attack atau DoS slowloris pada subset ini. "
        "Hal tersebut tidak membuktikan Suricata gagal mendeteksi seluruh serangan itu; bisa dipengaruhi rule, kecocokan sumber replay, dan keputusan unresolved. "
        "Evaluasi ini tidak mengukur recall serangan pada seluruh PCAP.\n",
        "### Cara membaca kode tanpa menganggap audit sebagai metode ML\n",
        "- `audit_matching`: baca ulang sumber, bandingkan keputusan dan isi subset.\n"
        "- `select_samples` dan `collect_source_evidence`: pilih kasus penting dan salin bukti asal.\n"
        "- `verify_sample_sources`: hitung ulang relasi tuple/waktu sampel dengan parser terpisah.\n"
        "- `audit_replay`: baca counter stats, deteksi reset, dan cari pengulangan metadata lintas replay.\n"
        "- `connection_groups`: satukan sesi dengan tuple/hari sama untuk split.\n"
        "- `evaluate_flow_cv`: fit TF-IDF, lookup, dan RF hanya di train per fold.\n"
        "- `triage_metrics`: hitung manfaat dan kehilangan positif secara bersamaan.\n"
        "- `laporan_audit.py`: hanya format tabel dan narasi; bukan algoritma penelitian.\n",
        "Artefak tambahan `replay_stats.csv` dan `repeated_alert_pairs.csv` adalah bukti temuan ini, bukan manifest. "
        "Penghitungan ulang label lulus; **validasi asal korpus Jumat dan validasi keamanan belum selesai**. "
        "Hasil evaluasi yang sudah diperoleh dipertahankan sebagai hasil awal, bukan evaluasi final untuk klaim pengurangan false positive keamanan.\n"]
    text = Path(path).read_text(encoding="utf-8")
    text = text.replace("**Ringkasan untuk dibaca dahulu**", "**Ringkasan untuk dibaca dahulu**\n\n"
        "**Temuan prioritas: EVE Jumat berisi dua rangkaian replay dan 857 pasangan alert bermetadata sama. "
        "Skor bagian 11 adalah hasil sementara pada korpus saat ini; asal replay perlu diselesaikan sebelum kesimpulan akhir. Lihat bagian 12.**", 1)
    Path(path).write_text(text + "\n".join(lines), encoding="utf-8")
