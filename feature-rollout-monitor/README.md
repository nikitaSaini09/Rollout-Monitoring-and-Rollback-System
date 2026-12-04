# Intelligent Feature Rollout Monitoring and Rollback System

A runnable demo skeleton using FastAPI, SQLAlchemy, SQLite, NumPy, scikit-learn, APScheduler, React, Vite and Recharts.

## Requirements
- Python 3.10+
- Node.js 18+

## Backend (terminal 1)
```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.venv\\Scripts\\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Backend: http://localhost:8000 · Swagger: http://localhost:8000/docs

## Frontend (terminal 2)
```bash
cd frontend
npm install
npm run dev
```
Frontend: http://localhost:5173

## Demo flow
1. Open Feature Flags and create `checkout-redesign-demo`.
2. Enable it and set rollout to 100%.
3. Wait for simulator ticks (every 10 seconds) and anomaly analysis (every 30 seconds).
4. Monitoring should show Checkout latency rising.
5. Review Anomaly Detection and Impact Analysis.
6. Roll back the flag to disable degradation.

## Notes
- Synthetic local demo only; not production monitoring.
- SQLite is created automatically at `backend/rollout_monitor.db`.
- Extend auth, migrations, deduplication, tests, and production scheduler deployment before production use.
