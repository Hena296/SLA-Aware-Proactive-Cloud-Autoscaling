import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.app.workload import generate_workload
from backend.app.config import DATA
p=DATA/"synthetic_workload.csv"
generate_workload(minutes=6500,seed=42,scenario="mixed").to_csv(p,index=False)
print(f"Generated {p}")
