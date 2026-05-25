# QuantVista AI — Next.js Frontend (Scaffold)

A starter for migrating the Streamlit dashboard to a fuller Next.js + Tailwind UI.

## How it connects to the backend

The Python backend (`backend/engine.py`) is framework-agnostic. To plug into Next.js, expose `engine.analyze(query)` through a small FastAPI server:

```python
# server.py
from fastapi import FastAPI
from backend import engine
app = FastAPI()

@app.get("/analyze")
def analyze(q: str, peers: bool = True, n: int = 5):
    return engine.analyze(q, with_peers=peers, peer_limit=n)
```

Run with `uvicorn server:app --reload`, set `QV_API_BASE` in `.env.local`, then replace the `SAMPLE` constant in `app/page.tsx` with a `fetch(...)` call.

## Run locally

```bash
cd frontend
npm install
npm run dev
```

The scaffold ships with a hard-coded sample payload so the dashboard renders end-to-end without a live backend.
