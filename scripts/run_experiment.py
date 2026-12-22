import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.app.workload import generate_workload
from backend.app.models import ForecastBundle
from backend.app.simulator import run_simulation
from backend.app.config import RESULTS
w=generate_workload(4305,42,"mixed")
b=ForecastBundle(); f,cpu,req,anom=b.predict_frame(w)
o=len(w)-len(f); cp=[float(w.cpu_utilization.iloc[i]) for i in range(o)]+cpu.tolist(); rp=[float(w.request_rate.iloc[i]) for i in range(o)]+req.tolist(); an=[False]*o+anom.tolist()
df,summary=run_simulation(w,(cp,rp),an,float(b.meta.get("cpu_abs_residual_q90",0)))
RESULTS.mkdir(exist_ok=True); df.to_csv(RESULTS/"experiment_timeseries.csv",index=False)
(RESULTS/"experiment_summary.json").write_text(json.dumps({"model_metadata":b.meta,"summary":summary},indent=2))
print(json.dumps(summary,indent=2))
