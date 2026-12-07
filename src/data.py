"""Dataset Opsi 3 dari snapshot EVE dan aturan labeling v2 yang tetap."""
import json
from collections import Counter

import pandas as pd
from src import labeling
from src.config import DATA_DIR, ROOT, REFERENCE_DIR, EXPECTED_RESOLVED, EXPECTED_SIGNATURES
from src.features import COUNTERS, NUMERIC, build_features
from src.preprocessing import normalize_signature, preprocess_frame, validate_frame


def eve_path(day):
    path = ROOT / "data/eve_json" / f"eve_{day}.json"
    if day == "friday" and not path.exists():
        path = path.with_name("eve_friday_fixed.json")
    return path


def read_source(path, day):
    """Baca snapshot di dalam alert; tidak melakukan join dengan event flow akhir."""
    records, stats_rows = [], []
    types = Counter()
    invalid_json = 0
    previous = None
    inferred_run = 1
    with path.open("rb") as file:
        for line_number, line in enumerate(file, 1):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except (json.JSONDecodeError, UnicodeDecodeError):
                invalid_json += 1
                continue
            if not isinstance(event, dict):
                invalid_json += 1
                continue
            kind = event.get("event_type", "missing")
            types[kind] += 1
            if kind == "stats":
                stats = event["stats"]
                current = (stats.get("uptime", 0), stats.get("decoder", {}).get("pkts", 0))
                if previous is not None and any(a < b for a, b in zip(current, previous)):
                    inferred_run += 1
                previous = current
                engines = stats.get("detect", {}).get("engines", [])
                stats_rows.append({
                    "day": day, "source_file": path.name, "eve_line": line_number,
                    "timestamp": event.get("timestamp"), "inferred_run": inferred_run,
                    "uptime": current[0], "decoder_packets": current[1],
                    "detect_alerts": stats.get("detect", {}).get("alert"),
                    "alert_queue_overflow": stats.get("detect", {}).get("alert_queue_overflow"),
                    "rules_loaded": " | ".join(str(e.get("rules_loaded")) for e in engines),
                    "rules_failed": " | ".join(str(e.get("rules_failed")) for e in engines),
                    "last_reload": " | ".join(str(e.get("last_reload")) for e in engines),
                })
            if kind != "alert":
                continue
            alert, flow = event.get("alert") or {}, event.get("flow") or {}
            # ID Jumat diberi nama sumber baru agar tidak tertukar dengan nomor baris replay lama.
            prefix = "friday_fixed" if day == "friday" else day
            row = {"alert_id": f"{prefix}:{line_number}", "day": day,
                   "source_file": path.name, "eve_line": str(line_number)}
            for field in ["timestamp", "src_ip", "src_port", "dest_ip", "dest_port", "proto", "flow_id", "pcap_cnt", "tx_id"]:
                row[field] = str(event.get(field, ""))
            for field in ["signature", "signature_id", "category", "severity"]:
                row[field] = str(alert.get(field, ""))
            row.update(flow_start=str(flow.get("start", "")),
                       app_proto=str(event.get("app_proto", "")), direction=str(event.get("direction", "")),
                       signature_rev=str(alert.get("rev", "")), pkt_src=str(event.get("pkt_src", "")))
            row.update({field: flow.get(field) for field in COUNTERS})
            records.append(row)
    print(f"{path.name}: {len(records):,} alert, invalid JSON={invalid_json}, indikasi run={inferred_run}.", flush=True)
    if invalid_json:
        raise ValueError(f"Ada JSON tidak valid di {path}; periksa sebelum melanjutkan.")
    return pd.DataFrame(records), stats_rows, types


def validate_source(raw, stats, day):
    """Hentikan replay ganda; tidak menghapus alert untuk mencocokkan target jumlah."""
    if not stats or stats[-1]["inferred_run"] != 1:
        raise ValueError(f"{day}: bukti satu rangkaian replay tidak memadai.")
    if stats[-1]["detect_alerts"] != len(raw):
        raise ValueError(f"{day}: hitungan alert tidak sesuai stats akhir.")
    identity = ["timestamp", "pcap_cnt", "signature_id", "src_ip", "src_port", "dest_ip", "dest_port", "proto"]
    # Satu paket bisa memicu rule sama untuk beberapa transaksi HTTP yang berbeda.
    # tx_id adalah bukti identitas transaksi, tidak dipakai sebagai fitur model.
    duplicates = int(raw.duplicated(identity + ["tx_id"]).sum())
    if day == "friday" and duplicates:
        raise ValueError("Jumat masih mengandung identitas alert duplikat; periksa sumber.")
    return duplicates


def validate_resolved(df):
    validate_frame(df)
    if len(df) != EXPECTED_RESOLVED or df.signature_clean.nunique() != EXPECTED_SIGNATURES:
        raise ValueError("Versi dataset berbeda dari 68.221 resolved / 105 signature yang disepakati.")
    if df.label.value_counts().to_dict() != {"TP": 35100, "FP": 33121}:
        raise ValueError("Distribusi label berubah; periksa sumber sebelum melatih ulang.")


def compare_reference(full, reference):
    """Periksa identitas, snapshot, dan keputusan lama; tidak memakai label lama untuk menebak."""
    if full.alert_id.duplicated().any() or reference.alert_id.duplicated().any() or set(full.alert_id) != set(reference.alert_id):
        raise ValueError("Identitas alert berubah dari sumber yang telah diaudit.")
    reference = reference.set_index("alert_id").loc[full.alert_id].reset_index()
    # source_file boleh berubah dari eve_friday_fixed.json menjadi eve_friday.json.
    columns = ["day", "timestamp", "signature", "signature_id", "src_ip", "src_port", "dest_ip", "dest_port",
               "proto", "flow_id", "pcap_cnt", "flow_start", "eve_line", "label", "label_reason", "attack_type",
               "candidate_gt_labels", "gt_refs", "match_quality", "training_eligible", "strict_eligible"]
    changed = [c for c in columns if not full[c].astype(str).reset_index(drop=True).equals(reference[c].astype(str))]
    changed += [c for c in COUNTERS if not pd.to_numeric(full[c], errors="coerce").reset_index(drop=True).equals(pd.to_numeric(reference[c], errors="coerce"))]
    if changed:
        raise ValueError(f"Perubahan sumber/label perlu diperiksa sebelum diterbitkan: {changed}")


def prepare_dataset(output=DATA_DIR):
    """Baca ulang lima EVE dan GT. Semua label dihitung ulang dengan aturan v2 tetap."""
    frames, summaries, all_stats = [], [], []
    for day in labeling.DAY_FILES:
        path = eve_path(day)
        raw, stats, types = read_source(path, day)
        duplicates = validate_source(raw, stats, day)
        keys = [labeling.connection_key(*r) for r in raw[["src_ip", "src_port", "dest_ip", "dest_port", "proto"]].itertuples(index=False, name=None)]
        index, invalid = labeling.read_ground_truth(ROOT / "data/ground_truth/TrafficLabelling", day, {k for k in keys if k is not None})
        times = pd.to_datetime(raw.timestamp, utc=True, format="mixed", errors="coerce")
        times = times.where(times.dt.tz_convert("America/Halifax").dt.strftime("%Y-%m-%d").eq(labeling.DATES[day]))
        decisions = [labeling.classify_alert(t, k, index, invalid) for t, k in zip(times, keys)]
        frame = pd.concat([raw, pd.DataFrame(decisions)], axis=1)
        frame["timestamp_utc"] = times.astype(str).replace("NaT", "")
        frame["flow_group"] = day + ":" + frame.flow_id
        frame.loc[frame.flow_id.eq(""), "flow_group"] = frame.alert_id
        frame["signature_clean"] = normalize_signature(frame.signature)
        frame.loc[frame.signature_clean.eq(""), ["training_eligible", "strict_eligible"]] = False
        frames.append(frame)
        all_stats.extend(stats)
        summaries.append({"day": day, "source_file": path.name, "alerts": len(frame),
                          "inferred_runs": stats[-1]["inferred_run"], "duplicate_alert_identity": duplicates,
                          "packet_signature_repetitions": int(raw.duplicated(["timestamp", "pcap_cnt", "signature_id", "src_ip", "src_port", "dest_ip", "dest_port", "proto"]).sum()),
                          "invalid_json": 0, "last_stats_alerts": stats[-1]["detect_alerts"],
                          "flow_events_not_used_as_features": types["flow"]})
        print(day, frame.label.value_counts().to_dict(), flush=True)
    full = pd.concat(frames, ignore_index=True).fillna("")
    reference = pd.read_csv(REFERENCE_DIR / "dataset_snapshot_labeled.csv", dtype=str, keep_default_na=False)
    compare_reference(full, reference)
    resolved = full.loc[full.training_eligible.astype(str).str.lower().eq("true") & full.label.isin(["TP", "FP"])].copy()
    validate_resolved(resolved)
    output.mkdir(parents=True, exist_ok=True)
    full.to_csv(output / "dataset_snapshot_labeled.csv", index=False)
    pd.DataFrame(summaries).to_csv(output / "source_summary.csv", index=False)
    pd.DataFrame(all_stats).to_csv(output / "source_stats.csv", index=False)
    print("Sumber dan label sesuai referensi; tidak ada relabel untuk menaikkan skor.")
    return full


def prepare_training(output=DATA_DIR):
    """Seleksi resolved dan normalisasi ringan; angka turunan dapat diperiksa di notebook."""
    full = pd.read_csv(output / "dataset_snapshot_labeled.csv", dtype=str, keep_default_na=False)
    reference = pd.read_csv(REFERENCE_DIR / "dataset_snapshot_labeled.csv", dtype=str, keep_default_na=False)
    compare_reference(full, reference)
    eligible = full.training_eligible.str.lower().eq("true") & full.label.isin(["TP", "FP"])
    df = preprocess_frame(full.loc[eligible].reset_index(drop=True))
    validate_resolved(df)
    features = build_features(df)
    df[NUMERIC] = features[NUMERIC]
    df.to_csv(output / "dataset_training.csv", index=False)
    return df


def load_training(output=DATA_DIR):
    # String menjaga presisi flow ID/nomor paket; angka diubah hanya di batas fitur.
    df = pd.read_csv(output / "dataset_training.csv", dtype=str, keep_default_na=False)
    validate_resolved(df)
    reference = pd.read_csv(REFERENCE_DIR / "dataset_snapshot_labeled.csv", dtype=str, keep_default_na=False)
    reference = reference.loc[reference.training_eligible.str.lower().eq("true") & reference.label.isin(["TP", "FP"])]
    compare_reference(df, reference.reset_index(drop=True))
    return df
