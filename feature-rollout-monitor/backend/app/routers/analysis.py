from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Baseline, Anomaly, ImpactScore, FeatureFlag, APIMetric
from ..services.analysis import compute_baselines, detect_anomalies, calculate_impacts, affected_apis
router = APIRouter(prefix="/api", tags=["Analysis"])

@router.get("/baselines")
def baselines(db: Session = Depends(get_db)):
    return [{"api_name": x.api_name, "metric_type": x.metric_type, "mean_value": x.mean_value, "std_dev": x.std_dev, "p95_value": x.p95_value} for x in db.query(Baseline).all()]

@router.post("/baselines/compute")
def recompute(db: Session = Depends(get_db)):
    compute_baselines(db); return {"ok": True}

@router.get("/baselines/compare")
def compare(db: Session = Depends(get_db)):
    from sqlalchemy import func
    result=[]
    for b in db.query(Baseline).all():
        current=db.query(func.avg(APIMetric.response_time)).filter(APIMetric.api_name==b.api_name, APIMetric.timestamp >= func.datetime('now','-2 minutes')).scalar() or 0
        result.append({"api_name":b.api_name,"baseline":b.mean_value,"current":round(current,2),"deviation_pct":round((current/max(b.mean_value,1)-1)*100,2)})
    return result

@router.get("/anomalies")
def anomalies(db: Session = Depends(get_db)):
    return [{"id":a.id,"api_name":a.api_name,"severity":a.severity,"detection_method":a.detection_method,"current_value":a.current_value,"baseline_value":a.baseline_value,"deviation_pct":a.deviation_pct,"is_active":a.is_active,"timestamp":a.timestamp} for a in db.query(Anomaly).order_by(Anomaly.timestamp.desc()).limit(150).all()]

@router.post("/anomalies/detect")
def run_detection(db: Session = Depends(get_db)): return {"detected_apis":detect_anomalies(db)}

@router.get("/impact")
def impact(db: Session = Depends(get_db)):
    calculate_impacts(db)
    flags=db.query(FeatureFlag).filter(FeatureFlag.is_enabled==True).all()
    output=[]
    for f in flags:
        row=db.query(ImpactScore).filter_by(feature_flag_id=f.id).order_by(ImpactScore.timestamp.desc()).first()
        if row: output.append({"flag_id":f.id,"flag_name":f.name,"score":row.score,"recommendation":row.recommendation,"time_correlation":row.time_correlation,"severity_weight":row.severity_weight,"affected_apis":row.affected_apis})
    return output

@router.post("/flags/{flag_id}/rollback")
def rollback(flag_id:int, db:Session=Depends(get_db)):
    flag=db.get(FeatureFlag,flag_id)
    if not flag: return {"error":"Flag not found"}
    flag.is_enabled=False; flag.rollout_percentage=0
    db.query(Anomaly).filter(Anomaly.api_name.in_(affected_apis(flag.name))).update({Anomaly.is_active:False}, synchronize_session=False)
    db.commit(); return {"ok":True,"message":f"{flag.name} rolled back"}
