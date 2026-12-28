"""Decision models that Ollama runs: any model in its library with the "decision" capability.

The adapter starts its own `ollama serve` on a private port instead of using the one you may
already have running. That keeps the model inside the engine's sandbox (offline, no writes to
your Ollama store, no access to your Ollama account), lets the lab measure its memory and CPU,
and means stopping the engine frees everything. Weights are read from the normal Ollama store.
"""

from __future__ import annotations

import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

import httpx

BINARIES = ("/opt/homebrew/bin/ollama", "/usr/local/bin/ollama", "/Applications/Ollama.app/Contents/Resources/ollama")
START_TIMEOUT = 30.0


def find_ollama() -> str:
    for path in (shutil.which("ollama"), *BINARIES):
        if path and os.access(path, os.X_OK):
            return path
    raise RuntimeError("Ollama is not installed: brew install ollama, or https://ollama.com/download")


def serve() -> tuple[subprocess.Popen, str]:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        host = f"127.0.0.1:{s.getsockname()[1]}"
    home = Path(tempfile.gettempdir()) / "ollama-home"
    home.mkdir(exist_ok=True)
    env = {
        "PATH": "/usr/bin:/bin:/usr/sbin:/sbin", "HOME": str(home),
        "TMPDIR": tempfile.gettempdir(), "OLLAMA_HOST": host, "OLLAMA_MODELS": models_dir(),
        "OLLAMA_KEEP_ALIVE": "-1", "OLLAMA_MAX_LOADED_MODELS": "1", "OLLAMA_NOPRUNE": "1", "OLLAMA_NO_CLOUD": "1",
    }
    return subprocess.Popen([find_ollama(), "serve"], env=env, stdout=sys.stdout, stderr=sys.stderr), f"http://{host}"


def models_dir() -> str:
    return os.environ.get("OLLAMA_MODELS") or str(Path.home() / ".ollama" / "models")


def wire_question(q: dict[str, Any]) -> dict[str, Any]:
    """Ollama needs instructions on every question, and text for score levels and noul descriptions."""
    q = dict(q)
    if q["type"] == "score":
        q["criteria"] = [_text(level) for level in q["criteria"]]
    if q["type"] == "noul" and q.get("criteria"):
        q["criteria"] = {k: _text(v) for k, v in q["criteria"].items()}
    if q.get("instructions") in (None, ""):
        q["instructions"] = _default_instructions(q)
    return q


def _default_instructions(q: dict[str, Any]) -> str:
    if q["type"] == "choice":
        return "Which option fits best?"
    if q["type"] == "score":
        return "Which level fits best?"
    criteria = q["criteria"]
    return f"Is this true: {criteria.get('true') or 'not: ' + criteria.get('false', '')}?"


def _text(value: Any) -> str:
    return value if isinstance(value, str) else json.dumps(value, ensure_ascii=False)


class OllamaPredictor:
    def __init__(self, model: str, client: httpx.Client, server: subprocess.Popen | None = None):
        self.model = model
        self.client = client
        self.server = server
        self.version = self._wait_until_up()
        r = client.post("/api/show", json={"model": model})
        if r.status_code != 200:
            raise RuntimeError(f"Ollama can't open {model}: {_error(r)}")
        self.details = r.json()
        if "decision" not in (self.details.get("capabilities") or []):
            raise RuntimeError(f"{model} is not a decision model, or Ollama {self.version} is too old to run it as one")

    def _wait_until_up(self) -> str:
        deadline = time.monotonic() + START_TIMEOUT
        while True:
            if self.server and self.server.poll() is not None:
                raise RuntimeError(f"ollama serve exited with code {self.server.returncode}; see the engine log")
            try:
                return self.client.get("/api/version").json()["version"]
            except httpx.TransportError:
                if time.monotonic() > deadline:
                    raise RuntimeError(f"ollama serve did not start within {START_TIMEOUT:.0f} s") from None
                time.sleep(0.05)

    def info(self) -> dict[str, Any]:
        details = self.details.get("details") or {}
        loaded = next((m for m in self.client.get("/api/ps").json()["models"] if m["model"] == self.model), {})
        return {
            "backend": f"Ollama {self.version} ({loaded.get('runner') or details.get('runner') or details.get('format')})",
            "repo": f"ollama.com/library/{self.model}",
            "digest": loaded.get("digest"),
            "dtype": details.get("quantization_level"),
            "context_tokens": loaded.get("context_length"),
        }

    def predict(self, state: Any, questions: dict[str, dict[str, Any]]) -> dict[str, Any]:
        r = self.client.post("/v1/systemone", json={
            "model": self.model, "state": state, "questions": {qid: wire_question(q) for qid, q in questions.items()}})
        if r.status_code in (400, 413):
            raise ValueError(f"Ollama rejected the request: {_error(r)}")
        if r.status_code != 200:
            raise RuntimeError(f"Ollama returned HTTP {r.status_code}: {_error(r)}")
        body = r.json()
        return {"answers": body.get("answers"), "usage": body.get("usage") or {}}


def _error(r: httpx.Response) -> str:
    try:
        return str(r.json().get("error"))[:300]
    except ValueError:
        return r.text[:300]


def load(model: str, device: str, threads: int | None) -> OllamaPredictor:
    server, url = serve()
    try:
        return OllamaPredictor(model, httpx.Client(base_url=url, timeout=httpx.Timeout(600.0, connect=5.0)), server)
    except BaseException:
        server.kill()
        raise
