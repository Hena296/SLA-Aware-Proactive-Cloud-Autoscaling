from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
ARTIFACTS = ROOT / "artifacts"
RESULTS = ROOT / "results"
DATA.mkdir(exist_ok=True); ARTIFACTS.mkdir(exist_ok=True); RESULTS.mkdir(exist_ok=True)
FEATURES = [
    *[f"cpu_lag_{i}" for i in (1,2,3,5,10,15)],
    *[f"mem_lag_{i}" for i in (1,2,3,5,10,15)],
    *[f"req_lag_{i}" for i in (1,2,3,5,10,15)],
    *[f"cpu_roll_{w}_{s}" for w in (5,15,30) for s in ("mean","std")],
    *[f"req_roll_{w}_{s}" for w in (5,15,30) for s in ("mean","std")],
    "hour_sin","hour_cos","day_sin","day_cos","minute_sin","minute_cos"
]
assert len(FEATURES) == 36, len(FEATURES)
FEATURES.append("cpu_mem_interaction")
HORIZON = 5
MODEL_PATH = ARTIFACTS / "forecast_models.joblib"
ANOMALY_PATH = ARTIFACTS / "anomaly_model.joblib"
METADATA_PATH = ARTIFACTS / "metadata.json"
