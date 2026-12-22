import math
import numpy as np
import pandas as pd
from .controller import HybridController

def run_simulation(workload, forecasts=None, anomalies=None, default_margin=0.0, cost_per_instance_min=.0019):
    rows=[]; policies={"reactive":1,"proposed":1}
    state={k:{"instances":1,"pending":[],"last_change":-99999,"controller":HybridController()} for k in policies}
    for i,r in workload.reset_index(drop=True).iterrows():
        for policy in policies:
            s=state[policy]
            activated=sum(x[1] for x in s["pending"] if x[0]<=i)
            s["pending"]=[x for x in s["pending"] if x[0]>i]
            ready=s["instances"]+activated
            req=float(r.request_rate); cpu=float(r.cpu_utilization); mem=float(r.memory_utilization)
            # Per-instance load and latency are simulator assumptions, not measured cloud performance.
            load=req/max(1,ready)/85
            observed_cpu=min(100,cpu/max(1,ready))
            latency=max(18,28+max(0,load-.62)*155+max(0,observed_cpu-70)*1.8)
            latency+=max(0,req-ready*85)*.12
            violated=latency>120 or observed_cpu>90
            provisioned=ready+sum(x[1] for x in s["pending"])
            if policy=="reactive":
                desired=provisioned
                if observed_cpu>75 or latency>120: desired=min(12,provisioned+1)
                elif observed_cpu<28 and provisioned>1: desired=max(1,provisioned-1)
                action="MAINTAIN" if desired==provisioned else ("SCALE_UP" if desired>provisioned else "SCALE_DOWN")
                if desired!=provisioned and i-s["last_change"]>=5:
                    s["last_change"]=i
                    if desired>provisioned: s["pending"].append((i+2,desired-provisioned))
                    else: ready=max(1,desired); s["pending"]=[]
            else:
                cpu_pred=float(forecasts[0][i]) if forecasts else cpu
                req_pred=float(forecasts[1][i]) if forecasts else req
                anomaly=bool(anomalies[i]) if anomalies is not None else False
                action,desired,margin=s["controller"].decide(i,provisioned,cpu_pred,req_pred,observed_cpu,anomaly,latency,default_margin)
                if desired>provisioned: s["pending"].append((i+2,desired-provisioned))
                elif desired<provisioned: ready=max(1,desired); s["pending"]=[]
                s["controller"].cal.update(residual=abs(cpu-cpu_pred),violated=violated)
            ready=max(1,min(12,ready)); s["instances"]=ready
            rows.append({"timestamp":r.timestamp,"policy":policy,"request_rate":req,"cpu_utilization":observed_cpu,"memory_utilization":mem,"latency_ms":latency,"sla_violation":int(violated),"instances":ready+sum(x[1] for x in s["pending"]),"action":action,"anomaly":bool(anomalies[i]) if policy=="proposed" and anomalies is not None else False})
    result=pd.DataFrame(rows)
    summaries=[]
    for name,g in result.groupby("policy"):
        summaries.append({"policy":name,"intervals":len(g),"sla_violation_rate_pct":round(g.sla_violation.mean()*100,4),"average_latency_ms":round(g.latency_ms.mean(),3),"average_cpu_pct":round(g.cpu_utilization.mean(),3),"instance_minutes":int(g.instances.sum()),"estimated_cost_usd":round(float(g.instances.sum()*cost_per_instance_min),4),"scale_actions":int(g.action.isin(["SCALE_UP","SCALE_DOWN","EMERGENCY_SCALE"]).sum())})
    return result,summaries
