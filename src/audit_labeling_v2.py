"""Audit pencocokan v2; tidak menulis ulang label sumber."""

import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

from src import labeling
from src.preprocessing import normalize_signature


def select_samples(df):
    """Sampel purposif: untuk menelusuri keputusan, bukan estimasi error populasi."""
    reasons = defaultdict(list)

    def add(rows, reason):
        if not rows.empty:
            reasons[rows.iloc[0]["alert_id"]].append(reason)

    for (day, label), rows in df.groupby(["day", "label"], sort=True):
        add(rows, f"hari={day}, status={label}")
    for reason, rows in df.groupby("label_reason", sort=True):
        add(rows, f"alasan={reason}")
    resolved = df[df.label.isin(["TP", "FP"])]
    mixed = resolved.groupby("signature_clean").label.nunique()
    for signature in mixed[mixed.gt(1)].index:
        for label in ["TP", "FP"]:
            add(resolved[resolved.signature_clean.eq(signature) & resolved.label.eq(label)],
                f"signature campuran, contoh {label}")
    dominant = resolved[resolved.signature_clean.str.contains("dos prompt command error not recognized", regex=False)]
    for flow, rows in dominant.groupby("flow_group"):
        add(rows, f"flow signature dominan {flow}")
    for (label, quality), rows in resolved.groupby(["label", "match_quality"]):
        add(rows, f"status={label}, kualitas={quality}")
    return reasons


def audit_matching(project):
    """Hitung ulang dari EVE/CSV, periksa artefak lama, dan kumpulkan kandidat sampel."""
    data = Path(project) / "data"
    stored = pd.read_csv(data / "processed/labeling_v2/dataset_alert_labeled_v2.csv",
                         dtype=str, keep_default_na=False)
    stored["signature_clean"] = normalize_signature(stored.signature)
    if stored.empty or stored.alert_id.duplicated().any():
        raise ValueError("Dataset kosong atau alert_id duplikat.")
    selection = select_samples(stored)
    old = stored.set_index("alert_id")
    samples, checks, mismatches = {}, [], []
    decision_columns = ["label", "label_reason", "attack_type", "candidate_gt_labels",
                        "match_count", "gt_refs", "match_quality", "training_eligible", "strict_eligible"]
    origin_columns = ["timestamp", "timestamp_utc", "signature", "signature_id", "category", "severity",
                      "src_ip", "src_port", "dest_ip", "dest_port", "proto", "flow_id", "pcap_cnt", "flow_start"]

    for day in labeling.DAY_FILES:
        alerts = labeling.read_alerts(data / "eve_json" / f"eve_{day}.json", day)
        keys = {a["_key"] for a in alerts if a["_key"] is not None}
        index, invalid_keys = labeling.read_ground_truth(data / "ground_truth/TrafficLabelling", day, keys)
        nearest = {}  # Contoh terdekat pada setiap sisi batas interval.
        alert_by_id = {a["alert_id"]: a for a in alerts}
        for a in alerts:
            result = labeling.classify_alert(a["_time"], a["_key"], index, invalid_keys)
            if not str(a["signature"] or "").strip():
                result["training_eligible"] = result["strict_eligible"] = False
            if a["alert_id"] not in old.index:
                mismatches.append({"alert_id": a["alert_id"], "field": "missing_in_csv"})
                continue
            prior = old.loc[a["alert_id"]]
            for field in origin_columns + decision_columns:
                current = a[field] if field in origin_columns else result[field]
                if str(current) != prior[field]:
                    mismatches.append({"alert_id": a["alert_id"], "field": field,
                                       "stored": prior[field], "recomputed": str(current)})
            expected_group = f"{day}:{a['flow_id']}" if a["flow_id"] else a["alert_id"]
            if prior.flow_group != expected_group:
                mismatches.append({"alert_id": a["alert_id"], "field": "flow_group"})
            if a["_key"] not in invalid_keys and pd.notna(a["_time"]):
                for flow in index.get(a["_key"], []):
                    for boundary in ["start", "end", "core_start", "core_end"]:
                        delta = (a["_time"] - flow[boundary]).total_seconds()
                        side = "sebelum" if delta < 0 else "sesudah_atau_tepat"
                        group = (boundary, side)
                        if group not in nearest or abs(delta) < nearest[group][0]:
                            nearest[group] = (abs(delta), a["alert_id"])
        for (boundary, side), (distance, alert_id) in nearest.items():
            selection[alert_id].append(f"batas {boundary}, {side}, jarak={distance:.6f} detik, hari={day}")

        # Simpan semua kandidat cocok. Jika tidak cocok, simpan flow terdekat sebelum/sesudah.
        for alert_id in [x for x in selection if x.startswith(day + ":")]:
            a = alert_by_id[alert_id]
            flows = index.get(a["_key"], [])
            candidates = [f for f in flows if f["start"] <= a["_time"] < f["end"]]
            nearby = []
            if not candidates and flows and pd.notna(a["_time"]):
                before = [f for f in flows if f["end"] <= a["_time"]]
                after = [f for f in flows if f["start"] > a["_time"]]
                if before:
                    nearby.append(max(before, key=lambda f: f["end"]))
                if after:
                    nearby.append(min(after, key=lambda f: f["start"]))
            samples[alert_id] = {
                "alert_id": alert_id, "selection_reason": selection[alert_id],
                "stored": old.loc[alert_id].to_dict(), "candidate_flows": candidates,
                "nearest_nonmatching_flows": nearby, "invalid_tuple": a["_key"] in invalid_keys,
                "tuple": a["_key"], "raw_alert": None, "context_events": [],
                "ground_truth_rows": [],
            }
        checks.append({"day": day, "eve_alerts": len(alerts), "csv_alerts": int(stored.day.eq(day).sum()),
                       "relevant_gt_keys": len(index), "invalid_gt_keys": len(invalid_keys)})
        print(f"Audit {day}: {len(alerts):,} alert diperiksa; {len(mismatches)} perbedaan kumulatif.", flush=True)

    if len(stored) != sum(x["eve_alerts"] for x in checks) or mismatches:
        raise ValueError(f"Artefak berbeda dari sumber. Hentikan evaluasi: {mismatches[:10]}")
    preprocessed = pd.read_csv(data / "processed/preprocessing_v2/dataset_alert_preprocessed_v2.csv",
                               dtype=str, keep_default_na=False)
    training = pd.read_csv(data / "processed/labeling_v2/dataset_alert_training_v2.csv", dtype=str, keep_default_na=False)
    strict = pd.read_csv(data / "processed/labeling_v2/dataset_alert_training_strict_v2.csv", dtype=str, keep_default_na=False)
    expected = stored[stored.training_eligible.eq("True")].reset_index(drop=True)
    for name, frame, subset in [("training", training, expected), ("preprocessing", preprocessed, expected),
                                ("strict", strict, stored[stored.strict_eligible.eq("True")].reset_index(drop=True))]:
        if frame.shape != subset[frame.columns].shape or frame.ne(subset[frame.columns]).any().any():
            raise ValueError(f"Isi subset {name} tidak sesuai dataset sumber.")
    return stored, preprocessed, samples, pd.DataFrame(checks)


def collect_source_evidence(project, samples):
    """Salin bukti kecil beserta lokasinya; PCAP dan ruleset tidak direkonstruksi dari tebakan."""
    data = Path(project) / "data"
    event_counts, json_errors, gt_statistics = [], [], []
    for day, filenames in labeling.DAY_FILES.items():
        selected = [s for s in samples.values() if s["stored"]["day"] == day]
        by_line = {int(s["stored"]["eve_line"]): s for s in selected}
        # Baca alert terpilih dahulu: transaksi konteks bisa dicatat sebelum alert.
        with (data / "eve_json" / f"eve_{day}.json").open("rb") as file:
            for line_number, line in enumerate(file, 1):
                if line_number in by_line:
                    by_line[line_number]["raw_alert"] = json.loads(line)
                if line_number >= max(by_line):
                    break
        by_flow = defaultdict(list)
        for s in selected:
            if s["stored"]["flow_id"]:
                by_flow[s["stored"]["flow_id"]].append(s)
        context_counts = Counter()
        counts = Counter()
        errors = 0
        last_stats = None
        with (data / "eve_json" / f"eve_{day}.json").open("rb") as file:
            for line_number, line in enumerate(file, 1):
                if not line.strip():
                    continue
                try:
                    event = json.loads(line)
                except (ValueError, UnicodeDecodeError):
                    errors += 1
                    continue
                if not isinstance(event, dict):
                    continue
                kind = event.get("event_type", "unknown")
                counts[kind] += 1
                if kind == "stats":
                    last_stats = {"eve_line": line_number, "event": event}
                if line_number in by_line:
                    by_line[line_number]["raw_alert"] = event
                flow_id = str(event.get("flow_id", ""))
                if flow_id in by_flow and kind != "alert":
                    context_counts[(flow_id, kind)] += 1
                    for s in by_flow[flow_id]:
                        same_tx = (s["raw_alert"] is not None and "tx_id" in s["raw_alert"]
                                   and event.get("tx_id") == s["raw_alert"]["tx_id"])
                        saved = sum(e["event"].get("event_type") == kind for e in s["context_events"])
                        # Maksimal tiga contoh tiap jenis; transaksi yang sama diprioritaskan.
                        record = {"eve_line": line_number, "same_tx_id": same_tx, "event": event}
                        if saved < 3:
                            s["context_events"].append(record)
                        elif same_tx and not any(e["same_tx_id"] for e in s["context_events"]):
                            pos = next(i for i, e in enumerate(s["context_events"]) if e["event"].get("event_type") == kind)
                            s["context_events"][pos] = record
        for s in selected:
            if s["raw_alert"] is None:
                raise ValueError(f"Alert asal tidak ditemukan: {s['alert_id']}")
            # tx_id dicocokkan ulang karena transaksi dapat tercatat sebelum alert.
            for record in s["context_events"]:
                record["same_tx_id"] = ("tx_id" in s["raw_alert"] and record["event"].get("tx_id") == s["raw_alert"]["tx_id"])
            s["context_counts"] = {kind: count for (flow, kind), count in context_counts.items() if flow == s["stored"]["flow_id"]}
        selected[0]["last_replay_stats"] = last_stats
        event_counts.extend({"day": day, "event_type": kind, "count": count} for kind, count in counts.items())
        json_errors.append({"day": day, "invalid_json": errors})

        refs = {f["reference"] for s in selected for f in s["candidate_flows"] + s["nearest_nonmatching_flows"]}
        invalid_tuples = {tuple(s["tuple"]) for s in selected if s["invalid_tuple"]}
        raw_rows = {}
        for filename in filenames:
            offset = 0
            stat = Counter()
            labels = set()
            for df in pd.read_csv(data / "ground_truth/TrafficLabelling" / filename, encoding="latin-1", dtype=str,
                                  usecols=lambda c: c.strip() in labeling.GT_COLUMNS, chunksize=100_000):
                df.columns = df.columns.str.strip()
                df["csv_row"] = range(offset + 2, offset + 2 + len(df))
                offset += len(df)
                empty = df[labeling.GT_COLUMNS].isna().all(axis=1)
                stat["empty_rows"] += int(empty.sum())
                df = df[~empty].copy()
                labels.update(df.Label.dropna().str.replace("\x96", "-", regex=False).str.strip().unique())
                start, precision = labeling.parse_cic_timestamp(df.Timestamp, day)
                duration = pd.to_numeric(df["Flow Duration"], errors="coerce")
                valid = start.notna() & df.Label.notna() & df.Label.str.strip().ne("")
                valid &= duration.between(0, 86_400_000_000) & duration.mod(1).eq(0)
                stat["rows"] += len(df)
                stat["invalid_rows"] += int((~valid).sum())
                stat["minute_precision"] += int(precision.eq(60).sum())
                stat["second_precision"] += int(precision.eq(1).sum())
                stat["invalid_time"] += int(start.isna().sum())
                # Hanya baris yang dirujuk dan baris invalid pada tuple sampel yang disalin.
                references = filename + ":" + df.csv_row.astype(str)
                needed = references.isin(refs)
                if invalid_tuples:
                    needed |= ~valid
                for idx, row in df.loc[needed].iterrows():
                    reference = f"{filename}:{row.csv_row}"
                    if reference in refs or (not valid.loc[idx] and invalid_tuples):
                        key = labeling.connection_key(row["Source IP"], row["Source Port"], row["Destination IP"], row["Destination Port"], row.Protocol)
                        if reference in refs or key in invalid_tuples:
                            raw_rows[reference] = {"reference": reference, "raw": row.fillna("").to_dict(),
                                                   "start_utc": str(start.loc[idx]), "precision_seconds": int(precision.loc[idx]),
                                                   "valid": bool(valid.loc[idx]), "tuple": key}
            gt_statistics.append({"file": filename, **stat, "labels": " | ".join(sorted(labels))})
        for s in selected:
            wanted = {f["reference"] for f in s["candidate_flows"] + s["nearest_nonmatching_flows"]}
            s["ground_truth_rows"] = [row for ref, row in raw_rows.items() if ref in wanted or
                                      (s["invalid_tuple"] and row["tuple"] == s["tuple"] and not row["valid"])]
            s["matching_verdict"] = "Sesuai aturan operasional v2; belum membuktikan flow yang benar pada tingkat paket."
            s["security_verdict"] = "Belum dapat disimpulkan: rule pemicu dan paket/stream asli belum diperiksa."
        print(f"Bukti {day}: {len(selected)} sampel, {errors} JSON invalid.", flush=True)
    return pd.DataFrame(event_counts), pd.DataFrame(json_errors), pd.DataFrame(gt_statistics)


def save_samples(samples, output):
    """JSONL mempertahankan alert EVE dan baris CSV asal untuk audit ulang."""
    path = Path(output) / "sampel_audit.jsonl"
    with path.open("w", encoding="utf-8") as file:
        for sample in samples.values():
            file.write(json.dumps(sample, ensure_ascii=False, default=str) + "\n")
    return path


def verify_sample_sources(samples):
    """Periksa aritmetika sampel dari field mentah tanpa memanggil parser/classifier v2."""
    for sample in samples.values():
        raw = sample["raw_alert"]
        time = datetime.fromisoformat(raw["timestamp"])
        gt_rows = {row["reference"]: row["raw"] for row in sample["ground_truth_rows"]}
        checked = 0
        for kind in ["candidate_flows", "nearest_nonmatching_flows"]:
            for flow in sample[kind]:
                row = gt_rows[flow["reference"]]
                text = row["Timestamp"].strip()
                has_seconds = text.count(":") == 2
                start = datetime.strptime(text, "%d/%m/%Y %H:%M:%S" if has_seconds else "%d/%m/%Y %H:%M")
                if 1 <= start.hour <= 7:
                    start += timedelta(hours=12)
                start = start.replace(tzinfo=ZoneInfo("America/Halifax")).astimezone(timezone.utc)
                end = start + timedelta(seconds=1 if has_seconds else 60, microseconds=int(row["Flow Duration"]))
                alert_endpoints = sorted([(raw["src_ip"], int(raw["src_port"])), (raw["dest_ip"], int(raw["dest_port"]))])
                gt_endpoints = sorted([(row["Source IP"], int(row["Source Port"])), (row["Destination IP"], int(row["Destination Port"]))])
                if alert_endpoints != gt_endpoints or {"TCP": 6, "UDP": 17}[raw["proto"]] != int(row["Protocol"]):
                    raise ValueError(f"Tuple bukti tidak sesuai: {sample['alert_id']}")
                if (start <= time < end) != (kind == "candidate_flows"):
                    raise ValueError(f"Batas waktu bukti tidak sesuai: {sample['alert_id']}")
                if pd.Timestamp(start) != pd.Timestamp(flow["start"]) or pd.Timestamp(end) != pd.Timestamp(flow["end"]):
                    raise ValueError(f"Konversi waktu bukti tidak sesuai: {sample['alert_id']}")
                checked += 1
        sample["raw_candidate_rows_checked"] = checked
        if checked:
            sample["matching_verdict"] = (f"{checked} baris GT/interval diperiksa ulang dari field mentah "
                "dengan aritmetika terpisah; tuple dan relasi interval sesuai. Asumsi zona waktu/pemotongan tetap belum diverifikasi pada PCAP.")
        else:
            sample["matching_verdict"] = ("Keputusan abstain konsisten dengan pembacaan ulang sumber; "
                "tidak ada kandidat valid untuk verifikasi interval secara terpisah. Ketiadaan pasangan bukan bukti trafik BENIGN.")


def audit_replay(project, full, output):
    """Telusuri reset counter replay dan pasangan alert berulang tanpa menghapusnya."""
    rows = []
    for day in labeling.DAY_FILES:
        previous_uptime = None
        run = 1
        path = Path(project) / "data/eve_json" / f"eve_{day}.json"
        with path.open("rb") as file:
            for line_number, line in enumerate(file, 1):
                if not re.search(rb'"event_type"\s*:\s*"stats"', line):
                    continue
                event = json.loads(line)
                stats = event["stats"]
                if previous_uptime is not None and stats["uptime"] < previous_uptime:
                    run += 1
                previous_uptime = stats["uptime"]
                engines = stats.get("detect", {}).get("engines", [])
                rows.append({"day": day, "inferred_run": run, "eve_line": line_number,
                             "stats_timestamp": event["timestamp"], "uptime": stats["uptime"],
                             "decoder_packets": stats["decoder"]["pkts"],
                             "detect_alerts": stats["detect"].get("alert"),
                             "alert_queue_overflow": stats["detect"].get("alert_queue_overflow"),
                             "reassembly_gap": stats["tcp"].get("reassembly_gap"),
                             "stream_depth_reached": stats["tcp"].get("stream_depth_reached"),
                             "rules_loaded": " | ".join(str(e.get("rules_loaded")) for e in engines),
                             "rules_failed": " | ".join(str(e.get("rules_failed")) for e in engines),
                             "last_reload": " | ".join(str(e.get("last_reload")) for e in engines)})
    stats_table = pd.DataFrame(rows)
    stats_table.to_csv(Path(output) / "replay_stats.csv", index=False)
    # Identitas paket/alert yang sama bisa muncul berulang. Cumcount mencegah join many-to-many.
    identity = ["day", "timestamp", "signature_id", "signature", "src_ip", "src_port", "dest_ip", "dest_port", "proto", "pcap_cnt"]
    pairs = []
    for day, stats in stats_table.groupby("day", sort=False):
        runs = stats.inferred_run.unique()
        if len(runs) <= 1:
            continue
        alerts = full[full.day.eq(day)].copy()
        previous_end = 0
        segments = []
        for run in runs:
            end = int(stats.loc[stats.inferred_run.eq(run), "eve_line"].max())
            part = alerts[alerts.eve_line.astype(int).between(previous_end + 1, end)].copy()
            part["occurrence"] = part.groupby(identity).cumcount()
            part["inferred_run"] = run
            segments.append(part)
            previous_end = end
        for i, first in enumerate(segments):
            for later in segments[i+1:]:
                matched = first.merge(later, on=identity + ["occurrence"], suffixes=("_first", "_later"))
                pairs.append(matched[identity + ["alert_id_first", "alert_id_later", "flow_group_first", "flow_group_later",
                                                "label_first", "label_later", "inferred_run_first", "inferred_run_later"]])
    duplicates = pd.concat(pairs, ignore_index=True) if pairs else pd.DataFrame(columns=identity + ["alert_id_first", "alert_id_later"])
    duplicates.to_csv(Path(output) / "repeated_alert_pairs.csv", index=False)
    return stats_table, duplicates
