from backend.app.controller import HybridController, BudgetCalibrator

def test_anomaly_alone_does_not_force_emergency():
    c=HybridController(cooldown=5)
    action,desired,_=c.decide(10,2,20,20,25,True,30)
    assert action!="EMERGENCY_SCALE"
    # The anomaly flag is only a bounded buffer, not an unconditional scale-up command.

def test_emergency_path():
    c=HybridController()
    action,desired,_=c.decide(10,1,20,20,96,False,300)
    assert action=="EMERGENCY_SCALE" and desired>=2

def test_calibrator_margin_nonnegative():
    b=BudgetCalibrator()
    for _ in range(30): b.update(4,False)
    assert b.margin()>=0
