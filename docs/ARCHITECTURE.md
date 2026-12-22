# Architecture

```text
Minute-level workload CSV
  -> validation / chronological ordering
  -> 37 lag + rolling + time features
  -> LightGBM CPU and request-rate forecasts
  -> Isolation Forest anomaly indicator
  -> residual calibration + violation-budget pacing
  -> capacity estimate + SLA risk + safeguards
  -> reactive emergency fallback / action
  -> virtual instance simulator
  -> CSV/JSON metrics -> FastAPI -> browser dashboard
```

**Trust boundaries:** the prototype reads local CSV input and writes local experiment outputs. It does not contain credentials or connect to a cloud account. Treat imported traces as potentially sensitive. The dashboard is intended for localhost, not public exposure.

**Safeguards:** min/max instance limits, cooldown, hysteresis, bounded anomaly buffer, startup delay, and emergency reactive path. A flagged anomaly is never by itself a scale command.


## Autonomous runtime mode

The local autonomous runtime uses a background control-loop thread. It appends each new workload observation to a bounded chronological history, creates the same 37 time-series features used during training, forecasts CPU and request rate at the configured five-minute horizon, detects anomalies, and invokes `HybridController`. The controller chooses `SCALE_UP`, `SCALE_DOWN`, `MAINTAIN`, or `EMERGENCY_SCALE` subject to instance bounds, cooldown, hysteresis, and calibration. The runtime exposes start/stop/status API routes and a polling dashboard. The actuator changes only the simulator's in-memory instance count.
