from datetime import datetime, timedelta, timezone
import numpy as np
from sklearn.ensemble import IsolationForest
from sqlalchemy.orm import Session
from ..models import APIMetric, Baseline, Anomaly, FeatureFlag, ImpactScore

API_NAMES = ["Product", "Checkout", "Payment"]
BASE_LATENCY = {"Product": 120, "Checkout": 200, "Payment": 350}

def affected_apis(flag_name: str):
    name = flag_name.lower()
    if "checkout" in name: return ["Checkout"]
    if "payment" in name: return ["Payment"]
    if "product" in name: return ["Product"]
    return API_NAMES

def compute_baselines(db: Session):
    for api in API_NAMES:
        rows = db.query(APIMetric).filter(APIMetric.api_name == api).order_by(APIMetric.timestamp.desc()).limit(3000).all()
        if len(rows) < 10: continue
        values = np.array([r.response_time for r in rows], dtype=float)
        baseline = db.query(Baseline).filter_by(api_name=api, metric_type="response_time").first()
        if baseline is None:
            baseline = Baseline(api_name=api, metric_type="response_time")
            db.add(baseline)
        baseline.mean_value = float(np.mean(values))
        baseline.std_dev = float(np.std(values)) or 1.0
        baseline.p95_value = float(np.percentile(values, 95))
    db.commit()

def detect_anomalies(db: Session):
    now = datetime.now(timezone.utc)
    recent = db.query(APIMetric).filter(APIMetric.timestamp >= now - timedelta(minutes=2)).all()
    created = []
    for api in API_NAMES:
        rows = [r for r in recent if r.api_name == api]
        baseline = db.query(Baseline).filter_by(api_name=api, metric_type="response_time").first()
        if not rows or not baseline: continue
        avg = float(np.mean([r.response_time for r in rows]))
        deviation = (avg - baseline.mean_value) / max(baseline.std_dev, 1)
        if deviation >= 2:
            severity = "critical" if deviation >= 3 else "warning"
            db.add(Anomaly(api_name=api, severity=severity, detection_method="threshold", current_value=avg,
                           baseline_value=baseline.mean_value, deviation_pct=(avg / max(baseline.mean_value, 1)-1)*100))
            created.append(api)
        history = db.query(APIMetric).filter(APIMetric.api_name == api, APIMetric.timestamp < now - timedelta(minutes=2)).order_by(APIMetric.timestamp.desc()).limit(500).all()
        if len(history) >= 30 and len(rows) >= 5:
            train = np.array([[r.response_time, int(r.is_error)] for r in history])
            test = np.array([[r.response_time, int(r.is_error)] for r in rows])
            model = IsolationForest(contamination=0.08, random_state=42)
            model.fit(train)
            anomalous_pct = float(np.mean(model.predict(test) == -1)) * 100
            if anomalous_pct > 30:
                db.add(Anomaly(api_name=api, severity="critical" if anomalous_pct > 50 else "warning",
                    detection_method="isolation_forest", current_value=anomalous_pct,
                    baseline_value=0, deviation_pct=anomalous_pct))
                created.append(api)
    db.commit()
    return list(set(created))

def calculate_impacts(db: Session):
    flags = db.query(FeatureFlag).filter(FeatureFlag.is_enabled == True).all()
    result = []
    for flag in flags:
        apis = affected_apis(flag.name)
        active = db.query(Anomaly).filter(Anomaly.is_active == True, Anomaly.api_name.in_(apis)).all()
        severity = 1.0 if any(a.severity == "critical" for a in active) else (0.55 if active else 0.05)
        coverage = len({a.api_name for a in active}) / max(len(apis), 1)
        density = min(len(active) / 5, 1)
        correlation = 0.9 if active else 0.05
        rollout = flag.rollout_percentage / 100
        score = min(1, 0.30*severity + 0.25*correlation + 0.20*coverage + 0.15*density + 0.10*rollout)
        recommendation = "rollback" if score > 0.7 else ("pause" if score >= 0.3 else "continue")
        row = ImpactScore(feature_flag_id=flag.id, score=score, recommendation=recommendation,
                          time_correlation=correlation, severity_weight=severity, affected_apis=apis)
        db.add(row); result.append(row)
    db.commit()
    return result
