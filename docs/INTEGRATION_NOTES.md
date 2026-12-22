# Integration notes for the consolidated project

## Inputs reviewed

This release consolidates the already-tested FastAPI + LightGBM + Isolation Forest project with the two user-supplied archives:

- `sla-autoscaler`: a separate Streamlit research implementation containing chronological split/purge-gap handling, pending-capacity-aware policy experiments, ablations, and expanded evaluation metrics.
- `ai-autoscaler-dashboard`: a FastAPI/static-dashboard integration around a separate autoscaler engine, including step/play/pause replay and multi-tab analytics.

## Consolidation decisions

The runnable source of truth in this release remains the existing FastAPI application under `backend/` and its trained-model contract. The dashboard layout and interaction ideas were used to improve the responsive single-page interface. The autonomous local control loop, forecast telemetry, decision display, and single live graph are retained.

The two uploaded archives have different package layouts, model artifacts, module names, data schemas, and runtime assumptions. The second archive's `main.py` imports a `backend.app.routers` package that is not present in that ZIP. The first archive is a separate Streamlit application and explicitly documents that its Phase 2 model training/evaluation had not been run in the build environment. Blindly copying either engine into this app would create two competing sources of truth and could invalidate the model artifacts or research results. Their engine code is therefore not silently mixed into this runtime.

## Dashboard behaviour

- The policy-comparison action remains an offline, finite simulation.
- Autonomous mode generates a local simulated telemetry stream and runs the trained models and hybrid controller at each cycle.
- The single graph shows observed CPU and predicted CPU (+5 minutes) in autonomous mode. A comparison run can show the instance-allocation comparison.
- The layout uses fluid widths, responsive grids, mobile controls, horizontal table scrolling, and a chart that redraws after viewport resizing.

## Important research and operational boundaries

- Predictive autoscaling is an established research and commercial area. The project contribution should be described as an integration and evaluation of forecasting, anomaly signals, SLA-aware headroom, calibration, and guarded control—not as the first predictive autoscaler.
- The autonomous loop changes only an in-memory simulated instance count. It does not connect to AWS, Azure, GCP, or Kubernetes.
- Generated workload, latency, instance-minute, and cost values are simulation outputs. They are not cloud-provider measurements or bills.
- A single synthetic workload seed is not sufficient to establish generalization or statistical significance. For a research submission, run multiple seeds/scenarios and report the full distribution, including trade-offs.
- The alternative Streamlit archive's pending-capacity handling and ablation suite are useful next research tasks, but are not claimed as active runtime features in this consolidated FastAPI build.

## Verification

The six existing tests cover API health, controller anomaly/emergency/calibration behavior, 37-feature engineering, and live feature inclusion. Run `python -m pytest -v` from the project root.
