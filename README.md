# SLA-Aware Proactive Cloud Autoscaling

A research-oriented capstone prototype for **forecast-driven, SLA-aware cloud autoscaling**. It combines LightGBM workload forecasts, 37 engineered time-series features, Isolation Forest anomaly detection, calibrated forecast headroom, a guarded hybrid controller, and a virtual cloud simulator.

**Stack:** Python 3.11, FastAPI, pandas, NumPy, LightGBM, scikit-learn, HTML/CSS/JavaScript, pytest. No paid cloud account is required.

## What the application does

### 1. Offline policy comparison
Generate a reproducible synthetic workload and compare a reactive baseline with the proposed proactive policy on the same simulated trace. The result includes SLA violation rate, average latency, CPU utilization, instance-minutes, illustrative cost, and scaling actions.

### 2. Autonomous local simulation
Start the autonomous control loop from the dashboard. The backend generates workload observations continuously, builds the live feature window, predicts CPU and request rate five minutes ahead, checks for anomalies, estimates capacity, and chooses one of:
- `SCALE_UP`
- `SCALE_DOWN`
- `MAINTAIN`
- `EMERGENCY_SCALE`

The dashboard updates the telemetry cards, recent decision feed, and one responsive graph showing observed CPU against the five-minute AI forecast. You do not need to type CPU, memory, or request-rate values manually in autonomous mode.

### 3. Research safeguards
- Chronological train/calibration/test split.
- 37 engineered time-series features.
- LightGBM regressors for CPU utilization and request rate.
- Isolation Forest anomaly signal; an anomaly alone does not force scale-up.
- Residual-calibrated safety headroom and violation-budget pacing.
- Minimum/maximum instance bounds, cooldown, hysteresis, and emergency fallback.
- Reactive and proactive policies evaluated in the same simulator.

## Run on Windows 11 (PowerShell)

Use Python 3.11. From the project root:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

If the virtual environment already exists, activate it instead of creating it again:

```powershell
.\.venv\Scripts\Activate.ps1
```

Generate data, train models, run the experiment, and test:

```powershell
python scripts\generate_data.py
python scripts\train_models.py
python scripts\run_experiment.py
python -m pytest -v
```

Start the dashboard/API:

```powershell
uvicorn backend.app.main:app --reload
```

Open:
- Dashboard: http://127.0.0.1:8000/
- API documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/api/health

Keep the terminal running while using the dashboard. Press `Ctrl+C` to stop the server.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Check API and model metadata |
| POST | `/api/simulate` | Run finite reactive/proactive comparison |
| GET | `/api/results/latest` | Read the most recent comparison |
| POST | `/api/autonomous/start` | Start continuous local simulation |
| GET | `/api/autonomous/status` | Read latest telemetry and decision history |
| POST | `/api/autonomous/stop` | Stop the local control loop |

Example request to run a comparison:

```json
{
  "scenario": "mixed",
  "minutes": 1200,
  "seed": 42
}
```

Example request to start autonomous mode:

```json
{
  "scenario": "mixed",
  "tick_seconds": 2
}
```

`tick_seconds` is the interval between simulated observations, not a production monitoring frequency.

## Project structure

```text
SLA-Aware-Proactive-Cloud-Autoscaling/
├── backend/
│   └── app/
│       ├── autonomous.py
│       ├── config.py
│       ├── controller.py
│       ├── features.py
│       ├── main.py
│       ├── models.py
│       ├── simulator.py
│       └── workload.py
├── dashboard/
│   ├── app.js
│   ├── index.html
│   └── style.css
├── data/          # generated workload data (ignored by Git)
├── artifacts/     # trained model artifacts (ignored by Git)
├── results/       # experiment outputs (ignored by Git)
├── docs/
├── scripts/
└── tests/
```

## Research honesty and reproducibility

The submitted report's reference evaluation is not hard-coded into this project. Fresh runs can produce different metrics depending on the generated workload, seed, model fit, and simulator assumptions. Report the actual outputs produced by your run.

Predictive autoscaling is an established research and commercial area. The defensible project contribution is the integration and evaluation of workload forecasting, anomaly signals, SLA-aware capacity estimation, calibrated headroom, and guarded scaling decisions—not a claim that no one has built predictive autoscaling before.

The latency model and cost estimate are illustrative simulator assumptions. They are not measurements from a real cloud provider and do not establish production performance. For stronger research validation, evaluate multiple seeds and workload families, include ablations, and report distributions and trade-offs.

## Important deployment boundary

Autonomous mode operates on a **local virtual cloud simulator**. It changes an in-memory simulated instance count only. It does not create or terminate AWS EC2 instances, Azure VMs, GCP instances, or Kubernetes pods.

Real infrastructure integration requires a metrics adapter and a separately secured actuator, authentication, quotas, health checks, rollback, audit logging, and operator approval. Do not connect this prototype to production infrastructure without those controls.

## Git hygiene

The `.gitignore` excludes virtual environments, generated data, model binaries, experiment outputs, caches, and secrets. Review the ignore rules before pushing. Do not commit private or licensed workload traces, cloud credentials, or `.env` files.
