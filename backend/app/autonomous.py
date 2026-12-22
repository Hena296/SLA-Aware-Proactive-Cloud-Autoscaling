from collections import deque
from threading import Lock, Thread, Event
import time
import pandas as pd
from .controller import HybridController
from .models import ForecastBundle
from .workload import generate_workload


class AutonomousSimulator:
    """Continuous local workload stream with an autonomous forecast-and-scale loop.

    This changes simulated capacity only. It does not provision real cloud resources.
    """
    def __init__(self):
        self.lock = Lock()
        self.stop_event = Event()
        self.thread = None
        self.reset_state()

    def reset_state(self):
        self.running = False
        self.scenario = "mixed"
        self.tick_seconds = 2.0
        self.tick = 0
        self.instances = 2
        self.action = "WARMING_UP"
        self.history = deque(maxlen=180)
        self.telemetry = deque(maxlen=180)
        self.controller = HybridController(min_instances=1, max_instances=12, cooldown=3, hysteresis=0.15)
        self.last_error = None

    def start(self, scenario="mixed", tick_seconds=2.0):
        with self.lock:
            if self.running:
                return self.snapshot_unlocked()
            self.reset_state()
            self.scenario = scenario
            self.tick_seconds = tick_seconds
            self.stop_event.clear()
            self.bundle = ForecastBundle()
            # Preload enough history to construct the 37 live features.
            self.workload = generate_workload(minutes=10000, seed=42, scenario=scenario)
            for i in range(40):
                self.history.append(self.workload.iloc[i].to_dict())
            self.tick = 40
            self.running = True
            self.thread = Thread(target=self._run, daemon=True, name="autoscaling-control-loop")
            self.thread.start()
            return self.snapshot_unlocked()

    def stop(self):
        self.stop_event.set()
        with self.lock:
            self.running = False
            return self.snapshot_unlocked()

    def _run(self):
        try:
            while not self.stop_event.is_set():
                started = time.monotonic()
                if self.tick >= len(self.workload):
                    with self.lock:
                        self.running = False
                    self.stop_event.set()
                    break
                row = self.workload.iloc[self.tick]
                current = row.to_dict()
                self.history.append(current)
                frame = pd.DataFrame(list(self.history))
                cpu_pred, req_pred, anomaly = self.bundle.predict_latest(frame)
                actual_cpu = float(current["cpu_utilization"])
                req = float(current["request_rate"])
                mem = float(current["memory_utilization"])
                # Transparent simulator assumptions: per-instance capacity is 85 req/min.
                observed_cpu = min(100.0, actual_cpu / max(1, self.instances))
                load = req / max(1, self.instances) / 85.0
                latency = max(18.0, 28.0 + max(0.0, load - .62) * 155.0 + max(0.0, observed_cpu - 70.0) * 1.8)
                latency += max(0.0, req - self.instances * 85.0) * .12
                action, desired, margin = self.controller.decide(
                    self.tick, self.instances, cpu_pred, req_pred, observed_cpu,
                    anomaly, latency, float(self.bundle.meta.get("cpu_abs_residual_q90", 0.0))
                )
                self.instances = max(1, min(12, int(desired)))
                violated = latency > 120.0 or observed_cpu > 90.0
                self.controller.cal.update(residual=abs(actual_cpu - cpu_pred), violated=violated)
                point = {
                    "timestamp": str(current["timestamp"]), "tick": self.tick,
                    "cpu_actual_pct": round(actual_cpu, 2), "cpu_observed_pct": round(observed_cpu, 2),
                    "memory_pct": round(mem, 2), "request_rate": round(req, 2),
                    "predicted_cpu_5m_pct": round(cpu_pred, 2), "predicted_request_rate_5m": round(req_pred, 2),
                    "anomaly": anomaly, "latency_ms": round(latency, 2), "sla_violation": violated,
                    "instances": self.instances, "action": action, "calibration_margin": round(margin, 4)
                }
                with self.lock:
                    self.action = action
                    self.telemetry.append(point)
                    self.tick += 1
                delay = max(0.05, self.tick_seconds - (time.monotonic() - started))
                self.stop_event.wait(delay)
        except Exception as exc:
            with self.lock:
                self.last_error = str(exc)
                self.running = False

    def snapshot_unlocked(self):
        return {
            "running": self.running, "scenario": self.scenario, "tick_seconds": self.tick_seconds,
            "ticks_processed": max(0, self.tick - 40), "current_instances": self.instances,
            "latest": self.telemetry[-1] if self.telemetry else None,
            "history": list(self.telemetry), "last_error": self.last_error,
            "mode": "local_simulation_only"
        }

    def snapshot(self):
        with self.lock:
            return self.snapshot_unlocked()


autonomous_simulator = AutonomousSimulator()
