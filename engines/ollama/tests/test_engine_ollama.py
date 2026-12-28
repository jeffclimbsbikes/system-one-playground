"""Offline tests against a fake Ollama; `make test-engines` adds one against a real model."""

import json
import os
from pathlib import Path

import httpx
import pytest

import engine_ollama
from labkit.contract import normalise_answers, parse_request

MODEL = "d3.1-nano:2b"
QUESTIONS = {
    "team": {"type": "choice", "instructions": "Which team?", "criteria": {"billing": "refunds", "tech": None}},
    "impact": {"type": "score", "criteria": ["Cosmetic", {"description": "Blocked"}]},
    "damaged": {"type": "noul", "criteria": {"true": "item arrived damaged"}},
}
ANSWERS = {
    "team": {"type": "choice", "choice": "billing", "probabilities": {"billing": 0.9, "tech": 0.1}, "confidence": 0.5},
    "impact": {"type": "score", "score": 0.8, "probabilities": {"0": 0.2, "1": 0.8}, "confidence": 0.3},
    "damaged": {"type": "noul", "noul": 0.95},
}


def fake(answer=(200, {"model": MODEL, "answers": ANSWERS, "usage": {"input_tokens": 42, "output_tokens": 1}}),
         show=(200, {"capabilities": ["decision"], "details": {"format": "gguf", "quantization_level": "Q8_0"}})):
    sent = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/api/version":
            return httpx.Response(200, json={"version": "0.40.26"})
        if request.url.path == "/api/show":
            return httpx.Response(show[0], json=show[1])
        if request.url.path == "/api/ps":
            return httpx.Response(200, json={"models": [
                {"model": MODEL, "digest": "abc", "context_length": 8192, "runner": "llamacpp"}]})
        sent.append(json.loads(request.content))
        return httpx.Response(answer[0], json=answer[1])

    return sent, httpx.Client(transport=httpx.MockTransport(handler), base_url="http://ollama")


def test_every_question_type_round_trips_through_the_contract():
    sent, client = fake()
    request = parse_request({"state": {"subject": "Charged twice"}, "questions": QUESTIONS})
    result = engine_ollama.OllamaPredictor(MODEL, client).predict(request.state, request.wire_questions())
    canonical = normalise_answers(request, result["answers"])
    assert canonical["team"]["choice"] == "billing" and canonical["impact"]["level"] == 1
    assert canonical["damaged"]["noul"] == 0.95 and result["usage"]["input_tokens"] == 42
    assert sent[0]["model"] == MODEL and sent[0]["state"] == {"subject": "Charged twice"}


def test_fills_in_what_ollama_requires():
    sent, client = fake()
    engine_ollama.OllamaPredictor(MODEL, client).predict("x", QUESTIONS)
    asked = sent[0]["questions"]
    assert "item arrived damaged" in asked["damaged"]["instructions"]
    assert asked["impact"]["instructions"] and asked["impact"]["criteria"] == ["Cosmetic", '{"description": "Blocked"}']
    assert asked["team"] == QUESTIONS["team"]


@pytest.mark.parametrize("status, kind", [(400, ValueError), (413, ValueError), (500, RuntimeError)])
def test_input_errors_are_told_apart_from_failures(status, kind):
    _, client = fake(answer=(status, {"error": "at most 24 options"}))
    with pytest.raises(kind, match="at most 24 options"):
        engine_ollama.OllamaPredictor(MODEL, client).predict("x", QUESTIONS)


def test_refuses_models_that_do_not_decide():
    _, client = fake(show=(200, {"capabilities": ["completion"]}))
    with pytest.raises(RuntimeError, match="not a decision model"):
        engine_ollama.OllamaPredictor(MODEL, client)


def test_info_names_the_exact_model():
    _, client = fake()
    info = engine_ollama.OllamaPredictor(MODEL, client).info()
    assert info["digest"] == "abc" and info["dtype"] == "Q8_0" and "0.40.26" in info["backend"]


def test_missing_ollama_says_how_to_get_it(monkeypatch):
    monkeypatch.setattr(engine_ollama.shutil, "which", lambda _: None)
    monkeypatch.setattr(engine_ollama, "BINARIES", ())
    with pytest.raises(RuntimeError, match="brew install ollama"):
        engine_ollama.find_ollama()


@pytest.mark.skipif("OLLAMA_REAL_MODEL" not in os.environ, reason="set OLLAMA_REAL_MODEL to a pulled decision model")
def test_real_model_runs_on_a_private_server(tmp_path, monkeypatch):
    monkeypatch.setattr(engine_ollama.tempfile, "gettempdir", lambda: str(tmp_path))
    predictor = engine_ollama.load(os.environ["OLLAMA_REAL_MODEL"], "gpu", None)
    try:
        request = parse_request({"state": "I was billed twice. Please refund one charge.", "questions": {
            "team": {"type": "choice", "criteria": {"billing": "payments, refunds", "technical": "bugs, outages"}}}})
        answers = normalise_answers(request, predictor.predict(request.state, request.wire_questions())["answers"])
        assert answers["team"]["choice"] == "billing"
        assert predictor.info()["digest"]
        assert (Path(tmp_path) / "ollama-home").is_dir()
    finally:
        predictor.server.terminate()
        predictor.server.wait()
