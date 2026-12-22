import joblib, json
import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest
from lightgbm import LGBMRegressor
from .config import FEATURES, MODEL_PATH, ANOMALY_PATH, METADATA_PATH
from .features import engineer_features

class ForecastBundle:
    def __init__(self):
        if not MODEL_PATH.exists() or not ANOMALY_PATH.exists(): raise FileNotFoundError("Model artifacts missing. Run python scripts/train_models.py")
        self.models=joblib.load(MODEL_PATH); self.anomaly=joblib.load(ANOMALY_PATH)
        self.meta=json.loads(METADATA_PATH.read_text()) if METADATA_PATH.exists() else {}
    def predict_frame(self, frame):
        feats=engineer_features(frame)
        if feats.empty: raise ValueError("Need at least 31 chronological rows to build lag/rolling features.")
        X=feats[FEATURES]
        cpu=np.clip(self.models["cpu"].predict(X),0,100)
        req=np.maximum(0,self.models["request"].predict(X))
        anomaly=(self.anomaly.predict(X)==-1)
        return feats, cpu, req, anomaly

    def predict_latest(self, frame):
        """Predict the configured horizon from the newest observed telemetry row."""
        feats=engineer_features(frame, include_targets=False)
        if feats.empty: raise ValueError("Need at least 31 chronological rows for a live prediction.")
        X=feats[FEATURES].tail(1)
        cpu=float(np.clip(self.models["cpu"].predict(X)[0],0,100))
        req=float(max(0,self.models["request"].predict(X)[0]))
        anomaly=bool(self.anomaly.predict(X)[0] == -1)
        return cpu, req, anomaly

def train_models(frame):
    data=engineer_features(frame)
    n=len(data); a=int(n*.70); b=int(n*.85)
    train=data.iloc[:a]; cal=data.iloc[a:b]; test=data.iloc[b:]
    Xtr=train[FEATURES]
    cpu=LGBMRegressor(n_estimators=220,learning_rate=.035,max_depth=7,num_leaves=24,subsample=.85,colsample_bytree=.9,random_state=42,verbosity=-1,n_jobs=2)
    req=LGBMRegressor(n_estimators=220,learning_rate=.035,max_depth=7,num_leaves=24,subsample=.85,colsample_bytree=.9,random_state=43,verbosity=-1,n_jobs=2)
    cpu.fit(Xtr,train.target_cpu); req.fit(Xtr,train.target_request_rate)
    iso=IsolationForest(n_estimators=180,contamination=.025,random_state=42,n_jobs=2)
    iso.fit(Xtr)
    preds=np.clip(cpu.predict(cal[FEATURES]),0,100)
    residual=np.abs(cal.target_cpu.to_numpy()-preds)
    q=float(np.quantile(residual,.90)) if len(residual) else 0.0
    joblib.dump({"cpu":cpu,"request":req},MODEL_PATH); joblib.dump(iso,ANOMALY_PATH)
    meta={"feature_count":len(FEATURES),"horizon_minutes":5,"train_rows":len(train),"calibration_rows":len(cal),"test_rows":len(test),"cpu_abs_residual_q90":q,"test_start":str(test.timestamp.iloc[0]),"test_end":str(test.timestamp.iloc[-1])}
    METADATA_PATH.write_text(json.dumps(meta,indent=2))
    return meta
