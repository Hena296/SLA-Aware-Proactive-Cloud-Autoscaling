from collections import deque
import math

class BudgetCalibrator:
    """Rolling residual quantile + SLA-budget pacing; heuristic, no formal guarantee."""
    def __init__(self, target_violation=.01, window=120):
        self.target=target_violation; self.residuals=deque(maxlen=240); self.violations=deque(maxlen=window); self.alpha=.10
    def update(self, residual=None, violated=False):
        if residual is not None and math.isfinite(float(residual)): self.residuals.append(abs(float(residual)))
        self.violations.append(bool(violated))
        rate=sum(self.violations)/len(self.violations) if self.violations else 0
        # Spend less risk when observed violation pace exceeds target.
        if rate > self.target: self.alpha=max(.01,self.alpha*.80)
        else: self.alpha=min(.25,self.alpha*1.015)
        return rate
    def margin(self, default=0):
        if len(self.residuals)<20: return float(default)
        ordered=sorted(self.residuals)
        idx=min(len(ordered)-1,max(0,math.ceil((len(ordered)+1)*(1-self.alpha))-1))
        return max(float(default),float(ordered[idx]))

class HybridController:
    def __init__(self,min_instances=1,max_instances=12,capacity_per_instance=85,cooldown=5,hysteresis=0.12):
        self.minimum=min_instances; self.maximum=max_instances; self.capacity=capacity_per_instance
        self.cooldown=cooldown; self.hysteresis=hysteresis; self.last_change=-10**9; self.cal=BudgetCalibrator()
    def decide(self,t,current,cpu_pred,req_pred,actual_cpu,anomaly,latency_ms,default_margin=0):
        margin=self.cal.margin(default_margin)
        # Estimate demand from predicted CPU and requests; CPU is normalized to target 70%.
        forecast_need=max(req_pred/self.capacity, cpu_pred/70)
        if anomaly: forecast_need*=1.08  # bounded buffer; anomaly alone is not a scale command
        if margin>0: forecast_need*=1+min(.35,margin/100)
        desired=max(self.minimum,min(self.maximum,math.ceil(forecast_need)))
        emergency=actual_cpu>=92 or latency_ms>=250
        if emergency and current<self.maximum:
            action="EMERGENCY_SCALE"; desired=min(self.maximum,max(current+1,desired))
        elif desired>current and t-self.last_change>=self.cooldown and (desired>=current+1): action="SCALE_UP"
        elif desired<current and t-self.last_change>=self.cooldown and forecast_need < current*(1-self.hysteresis): action="SCALE_DOWN"
        else: action="MAINTAIN"; desired=current
        if desired!=current: self.last_change=t
        return action,desired,margin
