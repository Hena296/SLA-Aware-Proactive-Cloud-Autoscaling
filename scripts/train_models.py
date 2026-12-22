import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from backend.app.config import DATA
from backend.app.models import train_models
from backend.app.features import prepare_frame
p=DATA/"synthetic_workload.csv"
if not p.exists(): raise SystemExit("Run python scripts/generate_data.py first")
meta=train_models(prepare_frame(pd.read_csv(p)))
print("Training complete:",meta)
