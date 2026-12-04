from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey, JSON
from sqlalchemy.sql import func
from .database import Base

class FeatureFlag(Base):
    __tablename__ = "feature_flags"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(String, default="")
    is_enabled = Column(Boolean, default=False)
    rollout_percentage = Column(Float, default=0)

class APIMetric(Base):
    __tablename__ = "api_metrics"
    id = Column(Integer, primary_key=True, index=True)
    api_name = Column(String, index=True)
    response_time = Column(Float, nullable=False)
    status_code = Column(Integer, default=200)
    is_error = Column(Boolean, default=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)

class Baseline(Base):
    __tablename__ = "baselines"
    id = Column(Integer, primary_key=True, index=True)
    api_name = Column(String, index=True)
    metric_type = Column(String, default="response_time")
    mean_value = Column(Float)
    std_dev = Column(Float)
    p95_value = Column(Float)

class Anomaly(Base):
    __tablename__ = "anomalies"
    id = Column(Integer, primary_key=True, index=True)
    api_name = Column(String, index=True)
    severity = Column(String)
    detection_method = Column(String)
    current_value = Column(Float)
    baseline_value = Column(Float)
    deviation_pct = Column(Float)
    is_active = Column(Boolean, default=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

class ImpactScore(Base):
    __tablename__ = "impact_scores"
    id = Column(Integer, primary_key=True, index=True)
    feature_flag_id = Column(Integer, ForeignKey("feature_flags.id"))
    score = Column(Float)
    recommendation = Column(String)
    time_correlation = Column(Float)
    severity_weight = Column(Float)
    affected_apis = Column(JSON, default=list)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
