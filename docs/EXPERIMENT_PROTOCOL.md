# Experiment protocol

1. Generate a deterministic workload with a fixed seed.
2. Engineer features using only current and historical rows; targets are five-minute-ahead CPU and request rate.
3. Split chronologically 70% train, 15% calibration, 15% holdout test.
4. Fit two LightGBM regressors and Isolation Forest on training only. Use calibration data for CPU residual headroom.
5. Run both policies against the same timestamped workload and simulator assumptions.
6. Export interval-level CSV and summary JSON. Repeat with seeds and scenario types.
7. Do not tune on the holdout test split. Publish parameters, seeds, dependencies and limitations.

The current starter simulator is simplified; replace its latency/capacity mapping with measured service-load curves before making production claims.
