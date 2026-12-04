from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import APIMetric, Baseline
from ..services.analysis import API_NAMES, compute_baselines

router = APIRouter(prefix="/api/baselines", tags=["Baselines"])

@router.get("/")
def list_baselines(db: Session = Depends(get_db)):
    rows = db.query(Baseline).order_by(Baseline.api_name, Baseline.metric_type).all()
    return [{"id": r.id, "api_name": r.api_name, "metric_type": r.metric_type,
             "mean_value": r.mean_value, "std_dev": r.std_dev, "p95_value": r.p95_value}
            for r in rows]

@router.post("/compute")
def recompute_baselines(db: Session = Depends(get_db)):
    compute_baselines(db)
    return {"message": "Baselines recomputed", "baselines": list_baselines(db)}

@router.get("/compare")
def compare_baselines(db: Session = Depends(get_db)):
    now = datetime.now(timezone.utc)
    result = []
    for api in API_NAMES:
        baseline = db.query(Baseline).filter_by(api_name=api, metric_type="response_time").first()
        recent = db.query(APIMetric).filter(APIMetric.api_name == api,
            APIMetric.timestamp >= now - timedelta(minutes=2)).all()
        if not baseline or not recent:
            continue
        current = sum(x.response_time for x in recent) / len(recent)
        deviation = ((current - baseline.mean_value) / max(baseline.mean_value, 1)) * 100
        result.append({"api_name": api, "current_value": round(current, 2),
            "baseline_value": round(baseline.mean_value, 2), "deviation_pct": round(deviation, 2),
            "p95_value": round(baseline.p95_value, 2)})
    return result
