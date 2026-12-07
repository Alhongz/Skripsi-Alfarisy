"""Pelabelan alert melalui pasangan koneksi dan rentang waktu flow CIC-IDS2017."""

import ipaddress
import json
from collections import defaultdict
from pathlib import Path

import pandas as pd

DAY_FILES = {
    "monday": ["Monday-WorkingHours.pcap_ISCX.csv"],
    "tuesday": ["Tuesday-WorkingHours.pcap_ISCX.csv"],
    "wednesday": ["Wednesday-workingHours.pcap_ISCX.csv"],
    "thursday": ["Thursday-WorkingHours-Morning-WebAttacks.pcap_ISCX.csv",
                 "Thursday-WorkingHours-Afternoon-Infilteration.pcap_ISCX.csv"],
    "friday": ["Friday-WorkingHours-Morning.pcap_ISCX.csv",
               "Friday-WorkingHours-Afternoon-PortScan.pcap_ISCX.csv",
               "Friday-WorkingHours-Afternoon-DDos.pcap_ISCX.csv"],
}
DATES = {day: f"2017-07-{number:02d}" for number, day in enumerate(DAY_FILES, 3)}
GT_COLUMNS = ["Source IP", "Source Port", "Destination IP", "Destination Port",
              "Protocol", "Timestamp", "Flow Duration", "Label"]


def connection_key( src_ip, src_port, dest_ip, dest_port, protocol):
    """Bentuk kunci koneksi dua arah; setiap port tetap melekat pada IP-nya."""
    try:
        protocol = {"TCP": 6, "UDP": 17}.get(str(protocol).upper(), protocol)
        protocol, src_port, dest_port = map(float, [protocol, src_port, dest_port])
        if protocol not in (6, 17):
            return None  # ICMP tidak mempunyai port TCP/UDP yang setara.
        if not all(p.is_integer() and 0 <= p <= 65535 for p in [src_port, dest_port]):
            return None
        endpoints = sorted([
            (str(ipaddress.ip_address(str(src_ip).strip())), int(src_port)),
            (str(ipaddress.ip_address(str(dest_ip).strip())), int(dest_port)),
        ])
        return (int(protocol), *endpoints[0], *endpoints[1])
    except (ValueError, TypeError, OverflowError):
        return None  # Metadata yang tidak dapat dicocokkan tidak dipaksa menjadi FP.


def parse_cic_timestamp(series, day):
    """Ubah waktu lokal CSV menjadi UTC dan catat presisinya dalam detik."""
    text = series.astype("string").str.strip()
    time = pd.to_datetime(text, dayfirst=True, format="mixed", errors="coerce")
    minutes = text.str.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}\s+\d{1,2}:\d{2}", na=False)
    seconds = text.str.fullmatch(r"\d{1,2}/\d{1,2}/\d{4}\s+\d{1,2}:\d{2}:\d{2}", na=False)

    # CSV jam kerja memakai format 12 jam tanpa AM/PM, termasuk file Senin.
    afternoon = (minutes | seconds) & time.dt.hour.between(1, 7)
    time = time.where(~afternoon, time + pd.Timedelta(hours=12))
    valid = (minutes | seconds) & time.dt.strftime("%Y-%m-%d").eq(DATES[day])
    valid &= time.dt.hour.between(8, 18)
    time = time.where(valid).dt.tz_localize("America/Halifax").dt.tz_convert("UTC")
    precision = minutes.map({True: 60, False: 1})
    return time, precision


def read_alerts(path, day):
    """Baca EVE per baris agar file besar tidak dimuat sekaligus ke memori."""
    records = []
    invalid_json = 0
    with Path(path).open("rb") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except (json.JSONDecodeError, UnicodeDecodeError):
                invalid_json += 1
                continue
            if not isinstance(event, dict) or event.get("event_type") != "alert":
                continue
            alert = event.get("alert") or {}
            flow = event.get("flow") or {}
            if not isinstance(alert, dict):
                alert = {}
            if not isinstance(flow, dict):
                flow = {}
            timestamp = event.get("timestamp", "")
            try:
                utc = pd.Timestamp(timestamp).tz_convert("UTC")
                if pd.isna(utc) or utc.tz_convert("America/Halifax").strftime("%Y-%m-%d") != DATES[day]:
                    utc = pd.NaT
            except (ValueError, TypeError, OverflowError):
                utc = pd.NaT
            records.append({
                "alert_id": f"{day}:{line_number}", "day": day, "eve_line": line_number,
                "timestamp": timestamp, "timestamp_utc": str(utc) if pd.notna(utc) else "",
                "signature": alert.get("signature", ""), "signature_id": alert.get("signature_id", ""),
                "category": alert.get("category", ""), "severity": alert.get("severity", ""),
                "src_ip": event.get("src_ip", ""), "src_port": event.get("src_port", ""),
                "dest_ip": event.get("dest_ip", ""), "dest_port": event.get("dest_port", ""),
                "proto": event.get("proto", ""), "flow_id": str(event.get("flow_id", "")),
                "pcap_cnt": event.get("pcap_cnt", ""), "flow_start": flow.get("start", ""),
                "_time": utc,
                "_key": connection_key(event.get("src_ip"), event.get("src_port"),
                                       event.get("dest_ip"), event.get("dest_port"), event.get("proto")),
            })
    print(f"{day}: {len(records):,} alert; {invalid_json} baris JSON tidak terbaca.", flush=True)
    return records


def read_ground_truth(folder, day, relevant_keys, chunk_size=100_000):
    """Indeks flow BENIGN dan serangan untuk koneksi yang muncul pada alert."""
    index = defaultdict(list)
    invalid_keys = set()
    empty_rows = invalid_rows = 0
    for filename in DAY_FILES[day]:
        row_offset = 0
        # Delapan kolom dan pembacaan bertahap cukup untuk pencocokan flow.
        chunks = pd.read_csv(Path(folder) / filename, encoding="latin-1", dtype=str,
                             usecols=lambda c: c.strip() in GT_COLUMNS, chunksize=chunk_size)
        for df in chunks:
            df.columns = df.columns.str.strip()
            df["csv_row"] = range(row_offset + 2, row_offset + 2 + len(df))
            row_offset += len(df)
            empty = df[GT_COLUMNS].isna().all(axis=1)
            empty_rows += int(empty.sum())
            df = df.loc[~empty].copy()
            if df.empty:
                continue
            df["Label"] = df["Label"].str.replace("\x96", "-", regex=False).str.replace("–", "-", regex=False).str.strip()
            df["start"], df["precision"] = parse_cic_timestamp(df["Timestamp"], day)
            df["duration"] = pd.to_numeric(df["Flow Duration"], errors="coerce")
            valid = df["start"].notna() & df["Label"].notna() & df["Label"].ne("")
            valid &= df["duration"].between(0, 86_400_000_000) & df["duration"].mod(1).eq(0)
            df["valid"] = valid
            invalid_rows += int((~valid).sum())
            columns = ["Source IP", "Source Port", "Destination IP", "Destination Port", "Protocol",
                       "start", "precision", "duration", "Label", "csv_row", "valid"]
            for src, sport, dst, dport, proto, start, precision, duration, label, row, valid in df[columns].itertuples(index=False, name=None):
                key = connection_key(src, sport, dst, dport, proto)
                if key is None or key not in relevant_keys:
                    continue
                if not valid:
                    # Jangan mengabaikan kandidat rusak lalu menganggap kandidat lain pasti benar.
                    invalid_keys.add(key)
                    continue
                duration = pd.Timedelta(microseconds=int(duration))
                uncertainty = pd.Timedelta(seconds=int(precision))
                index[key].append({
                    "start": start, "end": start + duration + uncertainty,
                    "core_start": start + uncertainty, "core_end": start + duration,
                    "label": label, "reference": f"{filename}:{row}",
                })
    for flows in index.values():
        flows.sort(key=lambda flow: flow["start"])
    print(f"  Ground truth: {empty_rows:,} baris kosong; {invalid_rows} baris tidak valid.", flush=True)
    return index, invalid_keys


def classify_alert(time, key, index, invalid_keys):
    """Tetapkan label dari semua kandidat, bukan hanya kandidat pertama."""
    result = {"label": "UNRESOLVED", "attack_type": "", "candidate_gt_labels": "",
              "match_count": 0, "gt_refs": "", "match_quality": "none",
              "training_eligible": False, "strict_eligible": False}
    if pd.isna(time):
        result["label_reason"] = "invalid_alert_timestamp"
    elif key is None:
        result["label_reason"] = "unsupported_or_missing_tuple"
    elif key in invalid_keys:
        result["label_reason"] = "invalid_ground_truth_for_tuple"
    else:
        flows = index.get(key, [])
        candidates = [flow for flow in flows if flow["start"] <= time < flow["end"]]
        if not candidates:
            result["label_reason"] = "outside_flow_interval" if flows else "tuple_not_in_ground_truth"
        else:
            labels = sorted({flow["label"] for flow in candidates})
            result.update(match_count=len(candidates), candidate_gt_labels=" | ".join(labels),
                          gt_refs=" | ".join(flow["reference"] for flow in candidates))
            if "BENIGN" in labels and len(labels) > 1:
                result["label_reason"] = "conflicting_benign_attack"
            else:
                # Core cocok untuk seluruh kemungkinan waktu awal dalam presisi CSV.
                core = any(flow["core_start"] <= time <= flow["core_end"] for flow in candidates)
                result.update(
                    label="FP" if labels == ["BENIGN"] else "TP",
                    attack_type=labels[0] if len(labels) == 1 else "AMBIGUOUS_ATTACK_TYPE",
                    training_eligible=True, strict_eligible=core,
                    match_quality="interval_core" if core else "timestamp_tolerance",
                    label_reason="flow_consensus" if len(labels) == 1 else "attack_type_conflict",
                )
    return result


def label_dataset(data_root):
    """Susun dataset berlabel; penyimpanan dan tabel pembahasan ada di notebook."""
    data_root = Path(data_root)
    records = []
    for day in DAY_FILES:
        print(f"Membaca {day} ...", flush=True)
        alerts = read_alerts(data_root / "eve_json" / f"eve_{day}.json", day)
        keys = {alert["_key"] for alert in alerts if alert["_key"] is not None}
        index, invalid_keys = read_ground_truth(data_root / "ground_truth" / "TrafficLabelling", day, keys)
        for alert in alerts:
            time, key = alert.pop("_time"), alert.pop("_key")
            alert.update(classify_alert(time, key, index, invalid_keys))
            if not str(alert["signature"] or "").strip():
                alert["training_eligible"] = alert["strict_eligible"] = False
            alert["flow_group"] = f"{day}:{alert['flow_id']}" if alert["flow_id"] else alert["alert_id"]
        records.extend(alerts)
        print(pd.Series([alert["label"] for alert in alerts]).value_counts().to_dict(), flush=True)
    df = pd.DataFrame(records)
    if df.empty or df["alert_id"].nunique() != len(df):
        raise ValueError("Periksa input: dataset kosong atau ID alert berulang.")

    # Label waktu-saja dibaca dari hasil lama untuk pembanding, bukan dihitung ulang.
    old_path = data_root / "processed" / "dataset_alert_labeled.csv"
    if old_path.exists():
        old = pd.read_csv(old_path, keep_default_na=False)
        identity = ["day", "timestamp", "signature", "src_ip", "dest_ip", "proto"]
        if not df[identity].equals(old[identity]):
            raise ValueError("Urutan/identitas alert berbeda dari dataset lama; periksa sebelum membandingkan.")
        df["legacy_label"] = old["label"]
        df["legacy_attack_type"] = old["attack_type"]
    return df
