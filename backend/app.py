"""Phase 60: Local HTTP API & Product Integration."""
from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from typing import Any, Dict

from backend.model_gateway import ModelGateway
from backend.service import FinSahayakService
from orchestration.pipeline import OrchestrationRequest, Orchestrator
from tools.calculators import emi_calculator, simple_interest

_SERVICE = FinSahayakService()
_GATEWAY = ModelGateway()
_ORCHESTRATOR = Orchestrator(model_ready=False)


def handle_api_request(path: str, payload: Dict[str, Any] | None = None) -> Dict[str, Any]:
    """Pure-Python request dispatcher for local API and unit testing."""
    data = payload or {}
    if path in ("/health", "/api/v1/health"):
        return _SERVICE.health()
    if path == "/api/v1/models":
        return _GATEWAY.get_model_status()
    if path in ("/chat", "/api/v1/chat"):
        req = OrchestrationRequest(
            query=str(data.get("query", "")),
            language=str(data.get("language", "auto")),
        )
        res = _ORCHESTRATOR.run(req)
        return {
            "status": res.status,
            "intent": res.intent,
            "language": res.language,
            "answer": res.answer,
            "citations": res.citations,
            "disclaimer": res.disclaimer,
        }
    if path in ("/tools/emi", "/api/v1/finance/emi"):
        return emi_calculator(
            principal=float(data.get("principal", 100000)),
            annual_rate_pct=float(data.get("annual_rate_pct", 10.0)),
            months=int(data.get("months", 12)),
        )
    if path in ("/tools/simple-interest", "/api/v1/finance/simple-interest"):
        return simple_interest(
            principal=float(data.get("principal", 10000)),
            rate_pct=float(data.get("rate_pct", 8.0)),
            years=float(data.get("years", 2)),
        )
    return {"error": f"Unknown endpoint: {path}"}


class LocalHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        resp = handle_api_request(self.path)
        body = json.dumps(resp).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
        resp = handle_api_request(self.path, json.loads(raw))
        body = json.dumps(resp).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)


def run_server(host: str = "127.0.0.1", port: int = 8080) -> None:
    HTTPServer((host, port), LocalHandler).serve_forever()
