"""Kontrak unggahan pada handler aplikasi, tanpa mengubah kode Streamlit.

Fungsi render_inference dikompilasi langsung dari sumber aplikasi. Tampilan dan
inferensi diganti selama uji agar pemeriksaan unggahan tidak memuat model.
"""
import ast
from io import StringIO
from pathlib import Path
from unittest.mock import MagicMock
import json

import pandas as pd
import pytest

from app.utils import parse_eve
from src.config import MODEL_PATH, ROOT, VERSION

APP_PATH = ROOT / "app/app.py"
LIMIT_BYTES = 10 * 1024 * 1024


class HandlerFinished(Exception):
    """Hentikan penilaian sebelum penyajian tabel, setelah handler selesai."""


def payload_bytes():
    return json.dumps({
        "event_type": "alert", "timestamp": "2017-07-04T12:00:02Z",
        "alert": {"signature": "Example alert"},
        "flow": {"start": "2017-07-04T12:00:00Z", "pkts_toserver": 2,
                 "pkts_toclient": 1, "bytes_toserver": 200, "bytes_toclient": 50},
    }).encode()


def run_actual_upload_handler(filename, content):
    tree = ast.parse(APP_PATH.read_text(encoding="utf-8"))
    handler = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "render_inference")
    assignment = next(n for n in tree.body if isinstance(n, ast.Assign)
                      and any(isinstance(t, ast.Name) and t.id == "MAX_UPLOAD_MB" for t in n.targets))
    upload = MagicMock(name="uploaded_data")
    upload.name, upload.size = filename, len(content)
    upload.getvalue.return_value = content
    st = MagicMock(name="streamlit_view")
    st.session_state = {}
    st.radio.return_value = "Unggah JSONL kecil"
    st.file_uploader.return_value = upload
    st.number_input.return_value = 1
    st.form_submit_button.return_value = True
    st.subheader.side_effect = HandlerFinished
    infer = MagicMock(return_value=(pd.DataFrame({"prediction": ["TP"]}), pd.DataFrame()))
    model_loader = MagicMock(return_value=object())
    namespace = {"st": st, "MAX_UPLOAD_MB": ast.literal_eval(assignment.value),
                 "StringIO": StringIO, "Path": Path, "ROOT": ROOT,
                 "MODEL_PATH": MODEL_PATH, "VERSION": VERSION, "parse_eve": parse_eve,
                 "get_model": model_loader, "infer_events": infer}
    exec(compile(ast.Module(body=[handler], type_ignores=[]), str(APP_PATH), "exec"), namespace)
    try:
        namespace["render_inference"]()
    except HandlerFinished:
        pass
    return st, upload, infer, model_loader


@pytest.mark.parametrize("extension", ["json", "jsonl", "ndjson"])
def test_allowed_extension_reaches_inference_with_valid_json_lines(extension):
    st, _, infer, model_loader = run_actual_upload_handler("sample." + extension, payload_bytes())
    assert not st.error.called
    assert infer.call_count == model_loader.call_count == 1
    assert "demo_result" in st.session_state
    events = infer.call_args.args[1]
    assert len(events) == 1 and events[0]["event_type"] == "alert"


def test_actual_widget_declares_only_supported_extensions_and_size():
    st, _, _, _ = run_actual_upload_handler("sample.jsonl", payload_bytes())
    options = st.file_uploader.call_args.kwargs
    assert options["type"] == ["json", "jsonl", "ndjson"]
    assert "exe" not in options["type"] and "txt" not in options["type"]
    assert options["max_upload_size"] == 10


@pytest.mark.parametrize("offset,accepted", [(-1, True), (0, True), (1, False)])
def test_handler_enforces_ten_mb_boundary_before_reading_content(offset, accepted):
    raw = payload_bytes()
    content = raw + b" " * (LIMIT_BYTES + offset - len(raw))
    st, upload, infer, model_loader = run_actual_upload_handler("boundary.jsonl", content)
    if accepted:
        assert not st.error.called
        assert infer.call_count == model_loader.call_count == 1
        assert "demo_result" in st.session_state
    else:
        assert st.error.called
        assert "melebihi 10 MB" in st.error.call_args.args[0]
        assert not infer.called and not model_loader.called
        assert not upload.getvalue.called
        assert "demo_result" not in st.session_state
