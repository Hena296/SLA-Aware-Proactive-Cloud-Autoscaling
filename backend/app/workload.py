import numpy as np
import pandas as pd

def generate_workload(minutes=6000, seed=42, scenario="mixed"):
    rng=np.random.default_rng(seed)
    t=pd.date_range("2026-01-01",periods=minutes,freq="min")
    minute=np.arange(minutes)
    daily=0.5+0.25*np.sin(2*np.pi*(minute%1440)/1440-1.2)
    weekly=0.08*np.sin(2*np.pi*minute/(1440*7))
    base=0.38+daily+weekly
    if scenario in ("mixed","periodic"): base += 0.10*np.sin(2*np.pi*minute/180)
    if scenario in ("mixed","ramp"):
        ramp=np.clip((minute-minutes*.35)/(minutes*.25),0,1); base += .35*ramp
    if scenario in ("mixed","bursty"):
        for start in range(int(minutes*.18),minutes, max(180,int(minutes*.17))):
            width=min(18,minutes-start); base[start:start+width] += rng.uniform(.35,.7)
    if scenario=="stationary": base=np.full(minutes,.48)
    req=np.maximum(8, 45+base*260+rng.normal(0,12,minutes))
    if scenario in ("mixed","bursty"):
        for _ in range(max(3,minutes//500)):
            s=int(rng.integers(30,max(31,minutes-10))); req[s:s+5]*=rng.uniform(1.5,2.5)
    cpu=np.clip(10+req/3.5+rng.normal(0,4,minutes),3,98)
    mem=np.clip(25+req/8+rng.normal(0,3,minutes),10,96)
    return pd.DataFrame({"timestamp":t,"cpu_utilization":cpu,"memory_utilization":mem,"request_rate":req})
