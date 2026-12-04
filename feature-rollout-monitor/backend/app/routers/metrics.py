from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import get_db
from ..models import APIMetric
router = APIRouter(prefix="/api/metrics", tags=["Metrics"])

@router.get("/summary")
def summary(db: Session = Depends(get_db)):
    since = datetime.now(timezone.utc) - timedelta(minutes=5)
    rows = db.query(APIMetric.api_name, func.avg(APIMetric.response_time), func.avg(APIMetric.is_error), func.count(APIMetric.id)).filter(APIMetric.timestamp >= since).group_by(APIMetric.api_name).all()
    return [{"api_name": r[0], "avg_response_time": round(r[1] or 0, 2), "error_rate": round((r[2] or 0)*100, 2), "requests": r[3]} for r in rows]

@router.get("/timeseries")
def timeseries(minutes: int = 60, db: Session = Depends(get_db)):
    since = datetime.now(timezone.utc) - timedelta(minutes=minutes)
    rows = db.query(APIMetric).filter(APIMetric.timestamp >= since).order_by(APIMetric.timestamp.asc()).all()
    buckets = {}
    for r in rows:
        key = r.timestamp.replace(second=0, microsecond=0).isoformat()
        b = buckets.setdefault((key, r.api_name), {"timestamp": key, "api_name": r.api_name, "latencies": [], "errors": 0, "requests": 0})
        b["latencies"].append(r.response_time); b["errors"] += int(r.is_error); b["requests"] += 1
    output = []
    for b in buckets.values():
        output.append({"timestamp": b["timestamp"], "api_name": b["api_name"], "response_time": round(sum(b["latencies"])/len(b["latencies"]), 2), "error_rate": round(100*b["errors"]/b["requests"], 2), "requests": b["requests"]})
    return sorted(output, key=lambda x: x["timestamp"])
