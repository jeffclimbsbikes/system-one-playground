"""Download the weights engines.toml pins.

    uv run --project gateway python -m gateway.fetch_weights small       the quickstart engines
    uv run --project gateway python -m gateway.fetch_weights all         every local engine
    uv run --project gateway python -m gateway.fetch_weights kev-4b ...  just these engines

Hugging Face weights go to the shared cache (~/.cache/huggingface), Ollama models to Ollama's
store. Whatever is already there is kept. Without Ollama installed, its engines are skipped.
"""

from __future__ import annotations

import os
import shutil
import socket
import subprocess
import sys
import time

from .config import OLLAMA_MODELS, ROOT, HubWeight, OllamaWeight, load_registry, parse_weight

HF = ROOT / "engines" / "laya" / ".venv" / "bin" / "hf"
ATTEMPTS = 3


def retry(cmd: list[str], env: dict[str, str] | None = None) -> bool:
    for attempt in range(1, ATTEMPTS + 1):
        if subprocess.run(cmd, env=env, stdout=subprocess.DEVNULL).returncode == 0:
            return True
        if attempt < ATTEMPTS:
            print(f"   retrying ({attempt})", flush=True)
            time.sleep(5)
    return False


def fetch_hub(weights: list[HubWeight]) -> list[str]:
    if not HF.exists():
        raise SystemExit("Run 'make setup' first.")
    failed = []
    for w in weights:
        print(f"== {w.name}", flush=True)
        revision = ["--revision", w.revision] if w.revision else []
        if not retry([str(HF), "download", w.repo, *revision, "--quiet"]):
            failed.append(w.name)
    return failed


def fetch_ollama(weights: list[OllamaWeight]) -> list[str]:
    """Pull through a short-lived server of our own, so it works whether or not Ollama is running."""
    ollama = shutil.which("ollama")
    if ollama is None:
        print(f"-- Skipped {', '.join(w.model for w in weights)}: Ollama isn't installed (brew install ollama, then rerun).")
        return []
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        host = f"127.0.0.1:{s.getsockname()[1]}"
    env = {**os.environ, "OLLAMA_HOST": host, "OLLAMA_MODELS": str(OLLAMA_MODELS), "OLLAMA_NOPRUNE": "1"}
    server = subprocess.Popen([ollama, "serve"], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    failed = []
    try:
        wait_for_port(host)
        for w in weights:
            print(f"== {w.name}", flush=True)
            if not retry([ollama, "pull", w.model], env):
                failed.append(w.name)
    finally:
        server.terminate()
        server.wait()
    return failed


def wait_for_port(host: str, timeout: float = 30.0) -> None:
    address, port = host.split(":")
    deadline = time.monotonic() + timeout
    while True:
        try:
            socket.create_connection((address, int(port)), timeout=1).close()
            return
        except OSError:
            if time.monotonic() > deadline:
                raise SystemExit("ollama serve did not start") from None
            time.sleep(0.1)


def main() -> None:
    wanted = sys.argv[1:] or ["small"]
    registry = load_registry()
    if wanted == ["all"]:
        specs = list(registry.values())
    elif wanted == ["small"]:
        specs = [s for s in registry.values() if s.quickstart]
    elif unknown := [i for i in wanted if i not in registry]:
        raise SystemExit(f"no such engine: {', '.join(unknown)}. Use small, all, or ids from engines.toml.")
    else:
        specs = [registry[i] for i in wanted]
    # An entry's subfolder only matters for counting bytes; a repo is always fetched whole.
    weights = list({w.name: w for s in specs for w in map(parse_weight, s.weights)}.values())
    hub = [w for w in weights if isinstance(w, HubWeight)]
    ollama = [w for w in weights if isinstance(w, OllamaWeight)]
    failed = (fetch_hub(hub) if hub else []) + (fetch_ollama(ollama) if ollama else [])
    if failed:
        raise SystemExit(f"Could not download: {', '.join(failed)}. Run this again to resume.")
    print("Weights ready.")


if __name__ == "__main__":
    main()
