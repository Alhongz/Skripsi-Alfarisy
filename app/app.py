"""Dua halaman Streamlit: evaluasi OOF dan demonstrasi inferensi snapshot."""
from io import StringIO
from pathlib import Path
import sys

# Streamlit menjalankan berkas di app/; root diperlukan untuk impor package src dan app.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) in sys.path:
    sys.path.remove(str(ROOT))
sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from app.utils import (MODEL_NAMES, calculate_metrics, comparison_table, confusion_table,
                       infer_events, parse_eve, read_oof, select_scope, signature_table)
from src.config import EXPECTED_RESOLVED, EXPECTED_SIGNATURES, MODEL_PATH, VERSION

RUN_NAME = "run_20261021"
OOF_PATH = ROOT / "data/processed/ablasi_tfidf" / RUN_NAME / "oof_predictions.csv"
TOTAL_ALERTS, UNRESOLVED = 73_572, 5_351
MAX_UPLOAD_MB = 10


@st.cache_data(show_spinner=False)
def load_evaluation(path, modified_ns):
    # Waktu perubahan masuk kunci cache agar pembacaan tidak tertinggal dari berkas lokal.
    return read_oof(path)


@st.cache_resource(show_spinner=False)
def get_model(path, modified_ns):
    from src.inference import load_pipeline
    return load_pipeline(path)


def count(value):
    return f"{int(value):,}".replace(",", ".")


def percent(value, digits=2):
    return "Tidak tersedia" if pd.isna(value) else f"{100 * value:.{digits}f}%".replace(".", ",")


def display_metrics(table):
    """CSV memakai rasio 0–1; tampilan memakai persen tanpa mengubah data sumber."""
    columns = {
        "n": "Sampel", "n_TP": "TP rujukan", "n_FP": "FP rujukan",
        "accuracy": "Akurasi (%)", "balanced_accuracy": "Balanced Accuracy (%)",
        "macro_f1": "Macro-F1 (%)", "recall_TP": "Recall TP (%)", "fpr": "FPR (%)",
        "positive_removed": "Positif tersisih", "negative_retained": "Negatif tertahan",
        "negative_removed": "Negatif ke prioritas rendah",
    }
    shown = table.copy()
    for column in ["accuracy", "balanced_accuracy", "macro_f1", "recall_TP", "fpr"]:
        if column in shown:
            shown[column] = (shown[column] * 100).round(4)
    shown = shown[[c for c in ["Metode", "Signature", *columns] if c in shown]].rename(columns=columns)
    st.dataframe(shown, hide_index=True, width="stretch")


def render_evaluation():
    st.title("Evaluasi Kinerja")
    st.caption(f"Prediksi out-of-fold · {RUN_NAME} · {VERSION} · 5 fold koneksi tetap")
    try:
        df = load_evaluation(str(OOF_PATH), OOF_PATH.stat().st_mtime_ns)
        if len(df) != EXPECTED_RESOLVED or df.signature_clean.nunique() != EXPECTED_SIGNATURES:
            raise ValueError("Isi OOF tidak sesuai versi penelitian: diperlukan 68.221 alert dan 105 signature.")
    except (OSError, ValueError, pd.errors.ParserError) as error:
        st.error(f"Data evaluasi belum dapat dibaca. {error}")
        st.caption(f"Berkas yang diperlukan: {OOF_PATH}")
        return

    a, b, c, d = st.columns(4)
    a.metric("Total alert", count(TOTAL_ALERTS), border=True)
    b.metric("Resolved", count(len(df)), border=True)
    c.metric("UNRESOLVED", count(UNRESOLVED), border=True)
    d.metric("Cakupan labeling", percent(len(df) / TOTAL_ALERTS), border=True)
    st.caption("Total dan UNRESOLVED mengikuti versi dataset utama. OOF hanya berisi resolved. "
               "UNRESOLVED tidak dimasukkan ke perhitungan metrik evaluasi.")
    st.info("Label rujukan TP/FP adalah proxy asosiasi alert dengan flow ground truth. "
            "Hasil berikut merupakan evaluasi pengembangan, belum pengujian independen pada jaringan lain.")

    left, right = st.columns(2)
    scope = left.radio("Cakupan evaluasi", ["Tujuh Signature Target", "Seluruh Resolved"], horizontal=True)
    model = right.selectbox("Metode untuk kartu dan rincian", list(MODEL_NAMES), format_func=MODEL_NAMES.get)
    subset = select_scope(df, target_only=scope == "Tujuh Signature Target")
    values = calculate_metrics(subset, model)
    st.caption(f"{scope}: {count(len(subset))} alert · TP {count(values['n_TP'])} · FP {count(values['n_FP'])}")
    a, b = st.columns(2)
    a.metric("Akurasi", percent(values["accuracy"], 4), border=True)
    a.caption(f"{count(values['correct'])} benar / {count(values['n'])} alert")
    b.metric("Balanced Accuracy", percent(values["balanced_accuracy"], 4), border=True)
    b.caption(f"TP dikenali {count(values['true_positive'])}/{count(values['n_TP'])}; "
              f"FP dikenali {count(values['negative_removed'])}/{count(values['n_FP'])}")
    c, d = st.columns(2)
    c.metric("Recall TP", percent(values["recall_TP"], 4), border=True)
    c.caption(f"{count(values['true_positive'])} terdeteksi / {count(values['n_TP'])} positif")
    d.metric("Positif Tersisih (False Negative)", count(values["positive_removed"]), border=True)
    d.caption(f"Dari {count(values['n_TP'])} positif rujukan; diprediksi negatif")

    st.subheader("Perbandingan metode")
    comparison = comparison_table(subset)
    display_metrics(comparison)
    st.caption("Lookup Numerik memakai signature + rentang fitur numerik; bukan angka saja. "
               "Semua metode dibandingkan pada alert dan fold yang sama. Tidak ada model dilatih di halaman ini.")

    st.subheader("Studi ablasi: kontribusi cabang teks")
    ablation = comparison.loc[["rf_numeric_only", "rf_text_numeric"]]
    a, b = st.columns([1, 1.2])
    with a:
        numeric, combined = ablation.loc["rf_numeric_only"], ablation.loc["rf_text_numeric"]
        delta = (combined.accuracy - numeric.accuracy) * 100
        st.metric("Selisih akurasi (poin persentase)", f"{delta:+.4f}".replace(".", ","))
        st.write(f"Pada cakupan **{scope}**, positif tersisih: "
                 f"**{count(numeric.positive_removed)} → {count(combined.positive_removed)}**.")
        target = select_scope(df)
        target_n = calculate_metrics(target, "rf_numeric_only")
        target_c = calculate_metrics(target, "rf_text_numeric")
        st.info(f"Pada tujuh signature target, penambahan teks menurunkan TP tersisih "
                f"dari {target_n['positive_removed']} menjadi {target_c['positive_removed']} alert. "
                "Ini perbaikan empiris pada fold pengembangan, tanpa klaim signifikansi statistik.")
    with b:
        chart = ablation.set_index("Metode")[["positive_removed", "negative_retained"]].rename(
            columns={"positive_removed": "Positif tersisih", "negative_retained": "Negatif tertahan"})
        st.bar_chart(chart, stack=False, color=["#d97706", "#2563eb"], y_label="Jumlah alert")
    st.caption("Perbaikan tidak seragam pada semua signature. Penghapusan teks juga mengubah dimensi "
               "dan jumlah kandidat fitur max_features='sqrt'; hasil bukan bukti kausal murni makna bahasa.")

    with st.expander("Hasil tiap fold dan distribusi per hari"):
        rows = []
        for fold, part in subset.groupby("fold", sort=True):
            for name in ["rf_numeric_only", "rf_text_numeric"]:
                row = calculate_metrics(part, name)
                rows.append({"Fold": int(fold), "Metode": MODEL_NAMES[name], "Sampel": len(part),
                             "Akurasi (%)": row["accuracy"] * 100,
                             "Balanced Accuracy (%)": row["balanced_accuracy"] * 100,
                             "Positif tersisih": row["positive_removed"], "Negatif tertahan": row["negative_retained"]})
        st.dataframe(pd.DataFrame(rows).round(4), hide_index=True)
        daily = pd.crosstab(subset.day, subset.label).reindex(
            ["monday", "tuesday", "wednesday", "thursday", "friday"], fill_value=0)
        st.bar_chart(daily, stack=True, x_label="Hari", y_label="Alert resolved")
        st.caption("Distribusi ini hanya untuk resolved pada cakupan terpilih. OOF tidak memuat distribusi UNRESOLVED per hari.")

    st.subheader(f"Confusion Matrix · {MODEL_NAMES[model]}")
    st.caption("Baris = Label Rujukan; kolom = Prediksi Model. Setiap sel adalah jumlah alert.")
    st.dataframe(confusion_table(subset, model), width="stretch")
    st.write(f"Simulasi triase: **{count(values['negative_removed'])} / {count(values['n_FP'])} negatif** "
             f"masuk antrean prioritas rendah, disertai **{count(values['positive_removed'])} positif** yang ikut tersisih.")

    st.subheader(f"Rincian tujuh signature · {MODEL_NAMES[model]}")
    display_metrics(signature_table(df, model))
    st.caption("Tabel ini selalu merinci tujuh target. Perhatikan ukuran tiap kelas; beberapa signature hanya memiliki 1–4 FP.")
    with st.expander("Contoh kesalahan dan detail alert OOF"):
        errors = subset.loc[subset[model].ne(subset.label)]
        st.caption("Label Rujukan berbeda dari Prediksi Model. Daftar ini bukan sampel audit acak.")
        if errors.empty:
            st.write("Tidak ada kesalahan pada cakupan ini.")
        else:
            st.dataframe(errors[["alert_id", "day", "signature_clean", "label", model]].rename(
                columns={"label": "Label Rujukan", model: "Prediksi Model"}), hide_index=True)
            chosen = st.selectbox("ID alert untuk ditelusuri", errors.alert_id.tolist())
            row = errors.loc[errors.alert_id.eq(chosen)].iloc[0]
            fields = [c for c in ["alert_id", "day", "fold", "flow_group", "signature_clean", "label", model] if c in row.index]
            st.json(row[fields].to_dict())
        st.caption("OOF tidak menyimpan snapshot lengkap, kandidat GT, paket, atau ruleset. "
                   "Pemeriksaan makna keamanan alert tidak dilakukan oleh tampilan ini.")


def render_inference():
    st.title("Demonstrasi Inferensi")
    st.warning("Mode Demonstrasi Alur Inferensi (Bukan Pengukuran Kinerja Evaluasi)")
    st.caption(f"RF Gabungan · {VERSION} · model full-fit pada seluruh resolved. "
               "Tidak menghitung akurasi dari prediksi model final pada data latih.")
    source_mode = st.radio("Sumber masukan", ["Path berkas lokal", "Unggah JSONL kecil"], horizontal=True)
    with st.form("inference_form"):
        if source_mode == "Path berkas lokal":
            local_path = st.text_input("Path berkas EVE JSON / JSONL", placeholder="data/eve_json/eve_friday.json")
            upload = None
            st.caption("Path relatif dihitung dari root repositori. Isi berkas dibaca per baris; sumber tidak diubah.")
        else:
            upload = st.file_uploader("Berkas JSONL kecil", type=["json", "jsonl", "ndjson"], max_upload_size=MAX_UPLOAD_MB)
            local_path = ""
            st.caption(f"Maksimum {MAX_UPLOAD_MB} MB. Untuk EVE besar, gunakan path lokal.")
        limit = st.number_input("Batas alert untuk demonstrasi", min_value=1, max_value=5000, value=1000, step=100)
        st.caption("Paling banyak 200.000 baris diperiksa per proses. Hasil dari awal berkas bukan sampel acak.")
        submitted = st.form_submit_button("Jalankan inferensi", type="primary")

    if submitted:
        st.session_state.pop("demo_result", None)
        try:
            with st.spinner("Membaca event alert dan menjalankan pipeline..."):
                if source_mode == "Path berkas lokal":
                    value = local_path.strip().strip('"')
                    if not value:
                        raise ValueError("Path masukan kosong. Isi path berkas EVE terlebih dahulu.")
                    path = Path(value).expanduser()
                    path = path if path.is_absolute() else ROOT / path
                    with path.open("r", encoding="utf-8-sig") as handle:
                        events, lines, stats = parse_eve(handle, max_alerts=int(limit))
                    source = str(path)
                else:
                    if upload is None or upload.size == 0:
                        raise ValueError("Masukan kosong. Unggah berkas JSONL yang berisi event alert.")
                    if upload.size > MAX_UPLOAD_MB * 1024 * 1024:
                        raise ValueError(f"Berkas unggahan melebihi {MAX_UPLOAD_MB} MB.")
                    events, lines, stats = parse_eve(StringIO(upload.getvalue().decode("utf-8-sig")), max_alerts=int(limit))
                    source = upload.name
                model = get_model(str(MODEL_PATH), MODEL_PATH.stat().st_mtime_ns)
                result, numeric = infer_events(model, events, lines)
                st.session_state["demo_result"] = {"source": source, "result": result, "numeric": numeric,
                                                  "events": events, "stats": stats}
        except (OSError, ValueError, TypeError, KeyError) as error:
            st.error(f"Inferensi belum dapat dijalankan. {error}")
        except Exception as error:
            st.error(f"Pipeline gagal dimuat/dijalankan. Periksa model dan lingkungan Python. {error}")

    saved = st.session_state.get("demo_result")
    if saved is None:
        st.info("Hanya event alert diprediksi. Event flow akhir ditolak sebagai input fitur; "
                "event non-alert lainnya dilewati. Tidak ada ground truth yang dibuat dari prediksi.")
        return
    result, numeric, stats = saved["result"], saved["numeric"], saved["stats"]
    st.subheader("Hasil demonstrasi terakhir")
    st.caption(f"Sumber: {saved['source']} · {count(stats['lines_read'])} baris dibaca · "
               f"{count(stats['other_events'])} event non-alert lainnya dilewati")
    if stats["flow_rejected"]:
        st.warning(f"{count(stats['flow_rejected'])} event flow akhir ditolak dan tidak digunakan untuk inferensi.")
    if stats["limited"]:
        st.warning("Pembacaan mencapai batas demonstrasi. Bagian berikutnya belum diperiksa; hasil tidak mewakili seluruh berkas.")
    missing_rows = int(numeric.isna().any(axis=1).sum())
    if missing_rows:
        st.warning(f"{count(missing_rows)} alert memiliki fitur numerik missing/tidak valid. "
                   "Pipeline memakai imputasi yang dipelajari saat training; inputnya dapat diperiksa di detail snapshot.")
    a, b, c = st.columns(3)
    a.metric("Alert diprediksi", count(len(result)), border=True)
    b.metric("Antrean prioritas tinggi", count(result["Prediksi Triase"].eq("Positif").sum()), border=True)
    c.metric("Antrean prioritas rendah", count(result["Prediksi Triase"].eq("Negatif").sum()), border=True)
    st.caption("Prediksi negatif tetap tersedia dalam antrean prioritas rendah. "
               "Skor Model adalah skor kelas terpilih (0–1), belum terkalibrasi; bukan kepastian keamanan alert.")
    all_tab, high_tab, low_tab = st.tabs(["Semua prediksi", "Prioritas tinggi", "Prioritas rendah"])
    for tab, part in [(all_tab, result), (high_tab, result[result["Prediksi Triase"].eq("Positif")]),
                      (low_tab, result[result["Prediksi Triase"].eq("Negatif")])]:
        with tab:
            st.dataframe(part, hide_index=True, column_config={"Skor Model": st.column_config.NumberColumn(format="%.4f")})
    st.subheader("Detail snapshot saat alert")
    selected = st.selectbox("Pilih alert", range(len(result)), format_func=lambda i: result.iloc[i]["ID / Baris"])
    st.dataframe(numeric.iloc[[selected]], hide_index=True)
    event = saved["events"][selected]
    st.json({key: event.get(key) for key in ["timestamp", "flow_id", "pcap_cnt", "tx_id", "alert"] if key in event})
    st.caption("Sembilan fitur dihitung oleh src.features dari event alert. Missing ditampilkan sebagai kosong. "
               "Detail rule/transaksi hanya metadata yang tersedia dalam EVE; tidak memvalidasi paket, "
               "label rujukan atau makna keamanan. Tanpa ground truth, kinerja klasifikasi tidak dihitung.")


def main():
    st.set_page_config(page_title="Triase Alert Suricata", page_icon="🛡️", layout="wide")
    with st.sidebar:
        st.title("Triase Suricata")
        st.caption("Dashboard penelitian skripsi")
        page = st.radio("Navigasi", ["Evaluasi Kinerja", "Demonstrasi Inferensi"])
        st.divider()
        st.caption(f"Data: {VERSION}\n\nEvaluasi: {RUN_NAME}\n\nModel inferensi: RF Gabungan, 100 pohon")
        st.caption("Evaluasi memakai prediksi OOF. Demonstrasi memakai model tersimpan tanpa training ulang.")
    if page == "Evaluasi Kinerja":
        render_evaluation()
    else:
        render_inference()


if __name__ == "__main__":
    main()
