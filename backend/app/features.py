import numpy as np
import pandas as pd
from .config import FEATURES, HORIZON

REQUIRED = ["timestamp", "cpu_utilization", "memory_utilization", "request_rate"]

def prepare_frame(df: pd.DataFrame) -> pd.DataFrame:
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing: raise ValueError(f"Missing columns: {missing}")
    out = df.copy()
    out["timestamp"] = pd.to_datetime(out["timestamp"], errors="coerce")
    for c in REQUIRED[1:]: out[c] = pd.to_numeric(out[c], errors="coerce")
    out = out.dropna(subset=REQUIRED).sort_values("timestamp").drop_duplicates("timestamp").reset_index(drop=True)
    for c in REQUIRED[1:]: out[c] = out[c].clip(lower=0)
    out["cpu_utilization"] = out["cpu_utilization"].clip(0,100)
    out["memory_utilization"] = out["memory_utilization"].clip(0,100)
    return out

def engineer_features(df: pd.DataFrame, include_targets: bool = True) -> pd.DataFrame:
    x = prepare_frame(df)
    f = pd.DataFrame(index=x.index)
    for col,prefix in (("cpu_utilization","cpu"),("memory_utilization","mem"),("request_rate","req")):
        for lag in (1,2,3,5,10,15): f[f"{prefix}_lag_{lag}"] = x[col].shift(lag)
    for col,prefix in (("cpu_utilization","cpu"),("request_rate","req")):
        for w in (5,15,30):
            roll=x[col].rolling(w,min_periods=w)
            f[f"{prefix}_roll_{w}_mean"]=roll.mean()
            f[f"{prefix}_roll_{w}_std"]=roll.std().fillna(0)
    ts=x.timestamp
    hour=ts.dt.hour+ts.dt.minute/60
    day=ts.dt.dayofweek
    minute=ts.dt.minute
    f["hour_sin"]=np.sin(2*np.pi*hour/24); f["hour_cos"]=np.cos(2*np.pi*hour/24)
    f["day_sin"]=np.sin(2*np.pi*day/7); f["day_cos"]=np.cos(2*np.pi*day/7)
    f["minute_sin"]=np.sin(2*np.pi*minute/60); f["minute_cos"]=np.cos(2*np.pi*minute/60)
    f["cpu_mem_interaction"] = x.cpu_utilization*x.memory_utilization/100
    assert list(f.columns)==FEATURES, (len(f.columns),list(f.columns))
    f["actual_cpu"] = x.cpu_utilization
    f["actual_request_rate"] = x.request_rate
    f["memory_utilization"] = x.memory_utilization
    f["timestamp"] = x.timestamp
    if include_targets:
        f["target_cpu"] = x.cpu_utilization.shift(-HORIZON)
        f["target_request_rate"] = x.request_rate.shift(-HORIZON)
        return f.dropna(subset=FEATURES+["target_cpu", "target_request_rate"]).reset_index(drop=True)
    return f.dropna(subset=FEATURES).reset_index(drop=True)
