"""Needs the Kev 0.8B adapter at SHA, its Qwen3.5 base at BASE_SHA, and Apple Silicon (MLX)."""

import platform

import pytest

import engine_kev

SHA = "bf75a6a8848ea6960ff2ed108d9ed44c2941174f"
BASE_SHA = "dc7cdfe2ee4154fa7e30f5b51ca41bfa40174e68"
pytestmark = pytest.mark.skipif(platform.machine() != "arm64", reason="needs Apple Silicon")


@pytest.fixture(scope="module")
def predictor():
    return engine_kev.load(f"jaredpalmer/kev-0.8b@{SHA}", "mlx", None)


def test_info(predictor):
    i = predictor.info()
    assert i["backend"] == "mlx"
    assert (i["repo"], i["revision"]) == ("jaredpalmer/kev-0.8b", SHA)
    assert (i["base_model"], i["base_revision"]) == ("Qwen/Qwen3.5-0.8B-Base", BASE_SHA)


def test_predict_shape(predictor):
    r = predictor.predict("I was charged twice", {
        "team": {"type": "choice", "instructions": "Which team?", "criteria": {"billing": "refunds", "tech": "bugs"}},
        "urgency": {"type": "score", "instructions": "How urgent?", "criteria": ["low", "high"]},
    })
    assert set(r["answers"]) == {"team", "urgency"}
    assert r["answers"]["team"]["choice"] == "billing"
    assert r["usage"]["input_tokens"] > 0


def test_unknown_device():
    with pytest.raises(ValueError, match="Kev runs on"):
        engine_kev.load("jaredpalmer/kev-0.8b", "tpu", None)
