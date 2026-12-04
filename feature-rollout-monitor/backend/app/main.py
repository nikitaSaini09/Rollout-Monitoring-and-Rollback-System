from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
import random
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler
from .database import Base, engine, SessionLocal
from .models import FeatureFlag, APIMetric, Anomaly
from .routers import flags, metrics, analysis, baselines
from .routers.metrics import summary as metrics_summary
from .services.simulator import generate_metrics
from .services.analysis import API_NAMES, BASE_LATENCY, compute_baselines, detect_anomalies, calculate_impacts

scheduler = BackgroundScheduler()

def seed():
    db=SessionLocal()
    try:
        if db.query(APIMetric).count() == 0:
            now=datetime.now(timezone.utc)
            for minute in range(60):
                for api in API_NAMES:
                    for _ in range(10):
                        latency=max(5,random.gauss(BASE_LATENCY[api],BASE_LATENCY[api]*.10))
                        db.add(APIMetric(api_name=api,response_time=round(latency,2),status_code=200,is_error=False,timestamp=now-timedelta(minutes=60-minute,seconds=random.randint(0,59))))
            db.add_all([FeatureFlag(name="checkout-redesign",description="New checkout flow",rollout_percentage=20), FeatureFlag(name="payment-v2",description="Updated payment processor",rollout_percentage=10)])
            db.commit()
        compute_baselines(db)
    finally: db.close()

@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine); seed()
    scheduler.add_job(generate_metrics,"interval",seconds=10,id="metrics",replace_existing=True)
    scheduler.add_job(lambda: _detect(),"interval",seconds=30,id="anomaly",replace_existing=True)
    scheduler.start()
    yield
    scheduler.shutdown(wait=False)

def _detect():
    db=SessionLocal()
    try: detect_anomalies(db); calculate_impacts(db)
    finally: db.close()

app=FastAPI(title="Intelligent Feature Rollout Monitor",version="1.0.0",lifespan=lifespan)
app.add_middleware(CORSMiddleware,allow_origins=["http://localhost:5173"],allow_credentials=True,allow_methods=["*"],allow_headers=["*"])
app.include_router(flags.router); app.include_router(metrics.router); app.include_router(analysis.router)
app.include_router(baselines.router)

@app.get("/api/dashboard")
def dashboard():
    db=SessionLocal()
    try:
        active_flags=db.query(FeatureFlag).filter(FeatureFlag.is_enabled==True).count()
        return {"active_flags":active_flags,"active_anomalies":db.query(Anomaly).filter_by(is_active=True).count(),"total_requests":db.query(APIMetric).count(),"apis":metrics_summary(db)}
    finally: db.close()

@app.get("/api/health")
def health(): return {"status":"ok"}
