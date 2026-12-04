import random
from datetime import datetime, timezone
from ..database import SessionLocal
from ..models import APIMetric, FeatureFlag
from .analysis import API_NAMES, BASE_LATENCY, affected_apis, compute_baselines

def generate_metrics():
    db = SessionLocal()
    try:
        flags = db.query(FeatureFlag).filter(FeatureFlag.is_enabled == True).all()
        affected = {}
        for flag in flags:
            for api in affected_apis(flag.name):
                affected[api] = max(affected.get(api, 1), 1 + (flag.rollout_percentage / 100) * 2.5)
        for api in API_NAMES:
            multiplier = affected.get(api, 1)
            for _ in range(random.randint(8, 14)):
                latency = max(5, random.gauss(BASE_LATENCY[api], BASE_LATENCY[api]*0.10) * multiplier)
                error_probability = min(0.65, 0.015 + (multiplier - 1) * 0.15)
                error = random.random() < error_probability
                db.add(APIMetric(api_name=api, response_time=round(latency, 2), status_code=500 if error else 200,
                                 is_error=error, timestamp=datetime.now(timezone.utc)))
        db.commit()
        if random.random() < 0.1: compute_baselines(db)
    finally: db.close()
