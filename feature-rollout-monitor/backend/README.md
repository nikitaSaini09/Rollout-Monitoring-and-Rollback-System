# Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate | macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

API docs: http://localhost:8000/docs. SQLite database `rollout.db` is created automatically. The simulator writes metrics every 10s; anomaly detection and impact calculations run every 30s. To make the demo deterministic, enable `checkout-redesign` at 100% and watch Checkout spike.
