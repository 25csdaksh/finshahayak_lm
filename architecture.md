# FinSahayakLM V2 — Modular Platform Architecture

## 1. System Boundaries
- **AI Model (`ai_model/`, `model/`, `tokenizer/`, `training/`, `inference/`, `evaluation/`)**: Standalone intelligence engine (`FinSahayakEngine.from_pretrained()`, `python -m ai_model.cli --health`). Zero dependency on `backend/` or `frontend/`.
- **Backend (`backend/`)**: API & orchestration layer (`backend/app.py`, `backend/service.py`, `backend/model_gateway.py`). Communicates with AI Model solely through `ModelGateway`. Exposes `/api/v1/health`, `/api/v1/models`, `/api/v1/chat`, `/api/v1/finance/emi`, `/api/v1/finance/simple-interest`.
- **Frontend (`frontend/index.html`)**: Independent UI communicating only with Backend HTTP endpoints.

## 2. Local Startup Commands
- **AI Model Health CLI**: `.\.venv\Scripts\python.exe -m ai_model.cli --health`
- **Backend API Server**: `.\.venv\Scripts\python.exe -c "from backend.app import run_server; run_server()"`
- **Full Test Suite**: `.\.venv\Scripts\python.exe -m pytest -v`
