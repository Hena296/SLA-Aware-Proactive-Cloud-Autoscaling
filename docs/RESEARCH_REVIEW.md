# Research review and defensible contribution (reviewed 22 Dec 2026)

## What the report already claims
The submitted report describes an integration-oriented prototype, not a new ML algorithm: LightGBM forecasts CPU and request rate from 37 engineered features; Isolation Forest flags unusual workload/prediction-error behaviour; an SLA-risk estimator and guarded hybrid decision engine choose SCALE_UP, SCALE_DOWN, MAINTAIN or EMERGENCY_SCALE; a virtual simulator compares the proposed policy with a reactive threshold baseline. It explicitly limits claims to synthetic workloads and simulation.

## Relevant literature found
1. Zhang et al., “Learning-driven hybrid scaling for multi-type services in cloud,” *Journal of Parallel and Distributed Computing*, 2024, DOI: 10.1016/j.jpdc.2024.104880. Combines ensemble workload prediction, DRL scaling, and anomaly correction. This means hybrid predictive/reactive scaling and anomaly correction are established directions: https://doi.org/10.1016/j.jpdc.2024.104880
2. Ba, “Future Workload and Cloud Resource Usage: Insights from an Interpretable Forecasting Model,” Big Data 2024. Uses multivariate multi-horizon Transformer forecasting and feature interpretation for proactive autoscaling: https://research.ibm.com/publications/future-workload-and-cloud-resource-usage-insights-from-an-interpretable-forecasting-model
3. Zhang et al., “AAPA: An Archetype-Aware Predictive Autoscaler with Uncertainty Quantification for Serverless Workloads on Kubernetes,” arXiv:2507.05653 (2025). Groups workloads into SPIKE, PERIODIC, RAMP and STATIONARY patterns and applies confidence-aware scaling: https://arxiv.org/abs/2507.05653
4. Liu et al., “BACC: Budget-Aware Calibration and Control for Horizontal Autoscaling,” arXiv:2606.20575 (2026). Combines online conformal forecast calibration with fixed-period SLO violation-budget pacing; evaluated on Azure Functions traces and Kubernetes replay: https://arxiv.org/abs/2606.20575
5. Zanussi et al., “Load-aware predictive auto-scaling framework for cloud environments,” *Cluster Computing* (2026), DOI: 10.1007/s10586-026-05944-x: https://doi.org/10.1007/s10586-026-05944-x
6. “ML-Based Autoscaling for Elastic Cloud Applications: Taxonomy, Frameworks, and Evaluation,” 2026 survey of 60 studies from 2015–2025. Identifies gaps including actuation delays/telemetry lag, multi-service coordination, and joint cost/SLO/energy objectives: https://www.mdpi.com/2297-8747/31/2/49

## Defensible extension implemented in this codebase
A small, inspectable **SLA-budget-paced residual calibration layer** is placed between LightGBM forecasts and the existing hybrid decision engine. It maintains a rolling buffer of forecast residuals, selects an upper residual quantile, and adjusts its tolerated quantile according to recent observed SLA-violation pace. This is paired with an explicit drift/fallback guard, anomaly severity buffer, and identical-workload simulator comparison.

Important: conformal calibration and SLO-budget pacing are already active research (notably BACC). The defensible project contribution is the concrete integration and comparative evaluation with the report's LightGBM + Isolation Forest + 37-feature pipeline and simulator, plus ablations. Do not describe it as the first or only such system. The current controller is a heuristic research prototype; it does not inherit BACC's theoretical guarantees.

## Evaluation protocol to report
- Chronological train/calibration/test split; never randomly shuffle time-series observations.
- Compare reactive threshold baseline, report-style proposed hybrid, and calibrated/budget-paced hybrid as separate ablations before making claims.
- Report SLA violation rate, mean/p95 latency, CPU, instance-minutes, estimated cost, scale-action count, forecast MAE/RMSE, anomaly precision/recall only when labels exist, and interval coverage for calibrated forecasts.
- Repeat at least 5 random seeds and workload archetypes; publish mean and standard deviation. Include startup delay and telemetry lag sensitivity.
- Use public traces with licenses/provenance for external validity. Synthetic data alone is not evidence of production benefit.

## Limits
This repository's local simulator uses simplified capacity/latency assumptions and synthetic workload. It is not Kubernetes, does not provision real VMs, and does not measure provider bills, energy, or carbon. Any estimated cost is a configurable illustrative proxy. The current run script is a starting reproducible experiment, not a validated reproduction of the report's 4,305-interval result.


## Runtime distinction and research positioning

The autonomous loop is an implementation extension that closes the gap between batch experiment execution and a continuously operating feedback controller in the local simulator. It does not establish a novel forecasting algorithm, and it does not prove production cloud actuation. Predictive scaling, feedback control, anomaly detection, and stabilization are established areas. The project's defensible contribution remains the integrated evaluation of forecast-derived demand, anomaly context, calibrated SLA-risk headroom, and guarded scale decisions in a reproducible simulator.
