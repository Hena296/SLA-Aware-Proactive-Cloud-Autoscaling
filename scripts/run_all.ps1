$ErrorActionPreference = "Stop"
python scripts/generate_data.py
if ($LASTEXITCODE -ne 0) { throw "Workload generation failed" }
python scripts/train_models.py
if ($LASTEXITCODE -ne 0) { throw "Model training failed" }
pytest -q
if ($LASTEXITCODE -ne 0) { throw "Tests failed" }
python scripts/run_experiment.py
if ($LASTEXITCODE -ne 0) { throw "Experiment failed" }
Write-Host "Build, tests, and experiment completed." -ForegroundColor Green
