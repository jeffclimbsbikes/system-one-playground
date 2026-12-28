"""Needs decider-0.8b weights at SHA; the model tests also need an Apple GPU (MPS)."""

from types import SimpleNamespace

import pytest
import torch

import engine_decider

SHA = "a0a01d6f8135298f400a8c856b355793012ae971"
needs_mps = pytest.mark.skipif(not torch.backends.mps.is_available(), reason="needs MPS")


@pytest.fixture(scope="module")
def predictor():
    return engine_decider.load(f"Mapika/decider-0.8b@{SHA}", "mps", None)


@pytest.fixture
def opened(monkeypatch):
    paths = []

    def fake(path, device):
        paths.append(path)
        return SimpleNamespace(m=SimpleNamespace(tok=None), layout="plain", name="decider-dev")

    monkeypatch.setattr(engine_decider, "Decider", fake)
    monkeypatch.setattr(engine_decider, "chat_template", lambda tok: "template")
    return paths


def test_pinned_model_opens_that_snapshot(opened):
    engine_decider.load(f"Mapika/decider-0.8b@{SHA}", "cpu", None)
    assert opened[0].endswith(f"/snapshots/{SHA}")


def test_unpinned_model_is_passed_through(opened):
    engine_decider.load("Mapika/decider-0.8b", "cpu", None)
    assert opened == ["Mapika/decider-0.8b"]


def test_pinned_stock_model_still_gets_the_chat_layout(opened, monkeypatch):
    monkeypatch.setattr(engine_decider, "snapshot_download", lambda *a, **k: "/snapshot")
    d = engine_decider.load(f"Qwen/Qwen3.5-4B@{SHA}", "cpu", None).decider
    assert (d.layout, d.chat, d.name) == ("chat", "template", "Qwen/Qwen3.5-4B")


@needs_mps
def test_info(predictor):
    i = predictor.info()
    assert i["layout"] == "plain" and i["dtype"] == "float16" and i["params"] > 7e8
    assert (i["repo"], i["revision"]) == ("Mapika/decider-0.8b", SHA)


@needs_mps
def test_predict_shape(predictor):
    r = predictor.predict("I was charged twice", {
        "team": {"type": "choice", "instructions": "Which team?", "criteria": {"billing": "refunds", "tech": "bugs"}},
        "calm": {"type": "noul", "criteria": {"true": "customer is calm", "false": "customer is upset"}},
    })
    assert set(r["answers"]) == {"team", "calm"}
    assert r["answers"]["team"]["choice"] == "billing"
    assert r["usage"]["input_tokens"] > 0
