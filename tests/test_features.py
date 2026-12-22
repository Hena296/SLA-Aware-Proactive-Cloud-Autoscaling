import pandas as pd
from backend.app.workload import generate_workload
from backend.app.features import engineer_features
from backend.app.config import FEATURES

def test_exactly_37_features():
    d=engineer_features(generate_workload(200))
    assert len(FEATURES)==37
    assert list(d[FEATURES].columns)==FEATURES
    assert len(d)>0

def test_live_features_include_latest_observation():
    frame = generate_workload(80)
    live = engineer_features(frame, include_targets=False)
    assert len(live) == 80 - 29
    assert live.iloc[-1]['timestamp'] == frame.iloc[-1]['timestamp']
    assert len(live.iloc[-1][FEATURES]) == 37
