from pathlib import Path
import json
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .config import DATA, RESULTS, METADATA_PATH
from .workload import generate_workload
from .models import ForecastBundle
from .simulator import run_simulation
from .autonomous import autonomous_simulator

app=FastAPI(title="SLA-Aware Proactive Cloud Autoscaling",version="1.0.0",description="Research prototype: LightGBM + Isolation Forest + SLA-aware hybrid autoscaling simulator")
web=Path(__file__).resolve().parents[2]/"dashboard"
app.mount("/static",StaticFiles(directory=web),name="static")
class SimulationRequest(BaseModel):
    scenario:str=Field(default="mixed",pattern="^(mixed|periodic|ramp|bursty|stationary)$")
    minutes:int=Field(default=1200,ge=120,le=10000)
    seed:int=Field(default=42,ge=0,le=100000)
@app.get("/",response_class=HTMLResponse)
def home(): return (web/"index.html").read_text(encoding="utf-8")
@app.get("/api/health")
def health(): return {"status":"ok","models_trained":(METADATA_PATH.exists())}
@app.post("/api/simulate")
def simulate(req:SimulationRequest):
    try:
        bundle=ForecastBundle()
        data=generate_workload(req.minutes,req.seed,req.scenario)
        feats,cpu,rate,anom=bundle.predict_frame(data)
        # align model outputs to full series; first rows without lag history use persistence
        offset=req.minutes-len(feats)
        cp=[float(data.cpu_utilization.iloc[i]) for i in range(offset)]+cpu.tolist()
        rp=[float(data.request_rate.iloc[i]) for i in range(offset)]+rate.tolist()
        an=[False]*offset+anom.tolist()
        result,summary=run_simulation(data,(cp,rp),an,float(bundle.meta.get("cpu_abs_residual_q90",0)))
        RESULTS.mkdir(exist_ok=True); result.to_csv(RESULTS/"latest_timeseries.csv",index=False)
        payload={"scenario":req.scenario,"seed":req.seed,"minutes":req.minutes,"summary":summary,"metadata":bundle.meta,"series":result.groupby("policy").tail(240).to_dict(orient="records")}
        (RESULTS/"latest_summary.json").write_text(json.dumps(payload,indent=2,default=str))
        return payload
    except FileNotFoundError as e: raise HTTPException(409,str(e))
    except Exception as e: raise HTTPException(400,str(e))
@app.get("/api/results/latest")
def latest():
    p=RESULTS/"latest_summary.json"
    if not p.exists(): raise HTTPException(404,"Run a simulation first.")
    return json.loads(p.read_text())


class AutonomousRequest(BaseModel):
    scenario: str = Field(default="mixed", pattern="^(mixed|periodic|ramp|bursty|stationary)$")
    tick_seconds: float = Field(default=2.0, ge=0.5, le=10.0)

@app.post("/api/autonomous/start")
def start_autonomous(req: AutonomousRequest):
    try:
        return autonomous_simulator.start(req.scenario, req.tick_seconds)
    except FileNotFoundError as exc:
        raise HTTPException(409, str(exc))
    except Exception as exc:
        raise HTTPException(400, str(exc))

@app.post("/api/autonomous/stop")
def stop_autonomous():
    return autonomous_simulator.stop()

@app.get("/api/autonomous/status")
def autonomous_status():
    return autonomous_simulator.snapshot()
