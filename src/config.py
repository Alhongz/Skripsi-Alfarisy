"""Lokasi artefak dan keputusan penelitian yang sudah ditetapkan."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data/processed/opsi3"
REFERENCE_DIR = ROOT / "data/processed/eksperimen_trafik_v3/run_20261016_focus7"
MODEL_PATH = ROOT / "models/pipeline_rf_context.joblib"
VERSION = "opsi3_20261019"
RANDOM_STATE = 42
N_SPLITS = 5
EXPECTED_RESOLVED = 68_221
EXPECTED_SIGNATURES = 105

# Target ditentukan dari temuan sebelumnya, bukan dari skor model baru.
TARGET_SIGNATURES = [
    "suricata stream 3way handshake synack with wrong ack",
    "suricata stream 3way handshake wrong seq wrong ack",
    "suricata stream closewait fin out of window",
    "suricata stream fin2 fin with wrong seq",
    "suricata stream packet with invalid ack",
    "suricata stream packet with invalid timestamp",
    "suricata stream shutdown rst invalid ack",
]
