# Decision Index 0.4.1: snapshot

Source: [the full board](https://multimodalart-jev-decision-index.static.hf.space), files `data/index.json` and `data/v03.json`, generated 2026-12-21. This page is a selection. It has 51 of the 407 rows (406 open entrants and Jev).

Rows shown:

- the top 15;
- the best 25 open models with 12B parameters or fewer;
- the models this lab runs, marked ◆ and in bold;
- Jev's two earlier versions.

`#` is the true rank on the full board, so there are gaps. It is plain order by score. The Index itself treats scores within 0.9 points as a tie.

## The score changed

The score shown is the Index's Full score: 60% private tests of the same skills and 40% private tasks from new domains, put on a common scale. Public benchmarks are still run but no longer count. The public set also changed: GSM8K was rebuilt and ForecastBench retired.

**Do not compare these numbers with 0.2.1**, which this page showed before and which scored public benchmarks. A lower number here does not mean a model got worse.

## Columns

- **ECE** and **wrong@95**: calibration on the public tests. Lower is better. wrong@95 is taken from the Index's `over95` field.
- **Median ms**: one local process on 1 x NVIDIA RTX PRO 6000. Jev is a hosted HTTPS round trip, so it does not compare. None of these are Mac timings.
- **Coverage**: the Index's `coverage` field. An unanswered request counts as wrong. Many older entries show 0.76: their records list six interactive games as not run. Those games are not in this edition's suite, so do not read 0.76 as "a quarter of the answers are missing".
- **Params**: parameters served, in billions.
- Licences are not in the data. Some models here are non-commercial. Check the model card.

Decider 0.8B and OpenAI's GPT-6 Luna are not on this board. Jev 1.13 and 1.14 are shown for comparison; the lab runs 1.16. A row is the version the Index tested, which may be older than the weights this lab downloads. The Index does not record a weight revision for the Decider rows, and Decider's 2B and 4B weights changed on 2026-10-20.

| # | Model | Score | Kind | Base | Params (B) | ECE | wrong@95 | Median ms | Coverage |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Duumvir Decider (31B) | 74.3 | inference technique | google/gemma-4-31B-it | 35.7 | 0.039 | 1.9% | 155.7 | 1.00 |
| 2 | REAX 1.5 | 74.0 | inference technique | ? | 88.6 | 0.021 | 1.0% | 62.0 | 1.00 |
| 3 | karpo-decision-31B | 73.9 | full fine-tune | google/gemma-4-31B-it | 31.3 | 0.048 | 1.9% | 94.3 | 1.00 |
| 4 | LaaC (31B) | 73.5 | full fine-tune | google/gemma-4-31B-it | 31.3 | 0.026 | 1.1% | 113.6 | 1.00 |
| 5 | GLiDE 27B | 73.4 | full fine-tune | Qwen/Qwen3.8-27B | 26.1 | 0.021 | 0.9% | 122.4 | 1.00 |
| 6 | kudhab (Gemma 4 31B) | 73.0 | full fine-tune | google/gemma-4-31B-it | 31.3 | 0.043 | 1.5% | 93.0 | 1.00 |
| 7 | Logits Sigma-1 Duo | 72.3 | inference technique | ? | 57.4 | 0.027 | 0.4% | 368.3 | 1.00 |
| 8 | KnowLine 31B Gen2 | 72.2 | LoRA | google/gemma-4-31B-it | 31.3 | 0.021 | 0.8% | 205.0 | 1.00 |
| 9 | Strands Decider v2 31B | 72.1 | full fine-tune | google/gemma-4-31B-it | 31.3 | 0.023 | 0.8% | 109.8 | 1.00 |
| 10 | Solon 1.0 (31B) | 72.1 | full fine-tune | google/gemma-4-31B-it | 31.3 | 0.116 | 9.9% | 122.1 | 1.00 |
| 11 | Copernicus-31B | 72.1 | full fine-tune | google/gemma-4-31B-it | 31.3 | 0.018 | 0.5% | 154.8 | 1.00 |
| 12 | Copernicus-57B | 71.8 | inference technique | ? | 57.4 | 0.014 | 0.5% | 248.7 | 1.00 |
| 13 | IF-YFXJ-27B v4 | 71.8 | inference technique | Qwen/Qwen3.8-27B | 27.4 | 0.025 | 0.9% | 77.4 | 1.00 |
| 14 | FlexDM-LoRA 2.1 · Gemma-4-31B | 71.6 | LoRA | google/gemma-4-31B-it | 31.3 | 0.054 | 0.3% | 155.0 | 1.00 |
| 15 | APUS Reflex 2.2 Think (27B) | 71.6 | inference technique | Qwen/Qwen3.8-27B | 26.9 | 0.043 | 1.4% | 96.4 | 1.00 |
| 67 | **Jev 1.16 (closed, hosted)** ◆ | 66.2 | hosted | ? | ? | 0.088 | 3.4% | 189.5 | 1.00 |
| 86 | PKU-KCL-Meteor-9B v1.5 | 63.5 | full fine-tune | Qwen/Qwen3.5-9B | 8.4 | 0.027 | 0.6% | 44.4 | 1.00 |
| 90 | z3-flash weekly (2026-w51) | 62.6 | LoRA | vllm-sr/d3-flash | 8.4 | 0.056 | 1.6% | 48.4 | 1.00 |
| 91 | GLiDE 9B | 62.5 | full fine-tune | Qwen/Qwen3.5-9B | 7.9 | 0.017 | 0.7% | 86.0 | 1.00 |
| 92 | KnowLine 12B Gen1 | 62.3 | LoRA | google/gemma-4-12B-it | 12.0 | 0.014 | 0.6% | 84.6 | 1.00 |
| 93 | Starlord 9B v2.1 EVoD Preview | 62.2 | full fine-tune | Qwen/Qwen3.5-9B | 9.4 | 0.053 | 2.9% | 61.4 | 1.00 |
| 94 | Saif 9B r3 | 62.2 | inference technique | Qwen/Qwen3.5-9B | 9.0 | 0.057 | 1.9% | 252.8 | 1.00 |
| 95 | Strands Decider v2 12B | 62.0 | full fine-tune | google/gemma-4-12B-it | 12.0 | 0.014 | 0.6% | 55.4 | 1.00 |
| 97 | Starlord 9B v2.1 Preview | 61.7 | full fine-tune | Qwen/Qwen3.5-9B | 9.4 | 0.055 | 2.9% | 27.0 | 1.00 |
| 100 | Jeffan-9B-1211 | 61.5 | full fine-tune | Qwen/Qwen3.5-9B | 9.0 | 0.045 | 1.7% | 77.3 | 1.00 |
| 103 | LP-Decision-4B | 60.5 | inference technique | chiranko/PKU-KCL-Meteor-v1.5-4B | 4.5 | 0.058 | 1.8% | 43.9 | 1.00 |
| 105 | baselabs elephant-1 (9B) | 60.3 | full fine-tune | Qwen/Qwen3.5-9B | 9.4 | 0.058 | 1.5% | 113.7 | 1.00 |
| 106 | Jev 1.14 | 60.2 | hosted API | ? | ? | 0.080 | 2.6% | 196.0 | 1.00 |
| 112 | wps-decision-1 v1.1 | 59.8 | LoRA | Qwen/Qwen3.5-9B | 9.4 | 0.076 | 2.5% | 41.2 | 1.00 |
| 116 | SingVL S1 4B (v2) | 59.4 | full fine-tune | ? | 4.5 | 0.041 | 0.7% | 45.3 | 1.00 |
| 117 | PKU-KCL-Meteor-4B v1.5 | 59.2 | full fine-tune | Qwen/Qwen3.5-4B | 4.5 | 0.031 | 0.8% | 43.8 | 1.00 |
| 118 | Jev 1.13 | 59.2 | hosted API | ? | ? | 0.078 | 2.1% | 524.0 | 1.00 |
| 120 | Adjudex-9B v5 | 59.2 | full fine-tune | Qwen/Qwen3.5-9B | 8.4 | 0.047 | 1.6% | 65.3 | 1.00 |
| 122 | Cerno 9B v1.2 | 59.0 | full fine-tune | Qwen/Qwen3.5-9B | 9.0 | 0.063 | 1.8% | 74.0 | 1.00 |
| 128 | z3-mini weekly (2026-w51) | 58.5 | LoRA | vllm-sr/d3-mini | 4.5 | 0.051 | 1.5% | 56.2 | 1.00 |
| 129 | Saif 4B r3 | 58.5 | inference technique | Qwen/Qwen3.5-4B | 4.2 | 0.060 | 2.3% | 210.3 | 1.00 |
| 131 | KnowLine 9B Gen2 | 58.4 | LoRA | Qwen/Qwen3.5-9B | 9.7 | 0.011 | 0.8% | 53.0 | 1.00 |
| 132 | Starlord 4B v2.1 Preview | 58.1 | full fine-tune | Qwen/Qwen3.5-4B | 4.5 | 0.045 | 1.5% | 19.8 | 1.00 |
| 133 | StartLux-Decision v1.1 9B | 58.1 | full fine-tune | Qwen/Qwen3.5-9B | 9.7 | 0.046 | 1.4% | 38.6 | 1.00 |
| 135 | T-Decision-1 4B | 58.0 | full fine-tune | Qwen/Qwen3.5-4B | 5.2 | 0.051 | 2.7% | 44.5 | 1.00 |
| 138 | Piccolo 9B | 57.3 | full fine-tune | Qwen/Qwen3.5-9B | 9.7 | 0.084 | 2.4% | 83.7 | 1.00 |
| 140 | Domr-Decide-Loop-4B v1 | 57.3 | full fine-tune | perplexity-ai/pplx-decider-flash-v1.3 | 4.5 | 0.082 | 2.7% | 64.7 | 1.00 |
| 141 | Adjudex-4B v7 | 57.2 | full fine-tune | Qwen/Qwen3.5-4B | 4.5 | 0.049 | 1.7% | 46.1 | 1.00 |
| 144 | **Nemotron-3.5-Decision-8B** ◆ | 56.5 | full fine-tune | ? | 8.5 | 0.099 | 4.3% | 18.3 | 1.00 |
| 158 | **Perplexity Decider Flash v1.3 (4B)** ◆ | 55.1 | full fine-tune | Qwen/Qwen3.5-4B | 4.5 | 0.072 | 1.9% | 94.0 | 1.00 |
| 237 | **vLLM-SR d3.1-nano (2B)** ◆ | 43.1 | full fine-tune | Qwen/Qwen3.5-2B | 2.2 | 0.028 | 0.8% | 74.6 | 1.00 |
| 267 | **Decider 4B** ◆ | 36.3 | full fine-tune | Qwen/Qwen3.5-4B-Base | 4.7 | 0.084 | 1.8% | 12.6 | 0.76 |
| 275 | **Kev 4B r10** ◆ | 34.9 | LoRA + head | Qwen/Qwen3.5-4B-Base | 4.7 | 0.032 | 0.8% | 59.2 | 1.00 |
| 337 | **Decider 2B** ◆ | 23.6 | full fine-tune | Qwen/Qwen3.5-2B-Base | 2.3 | 0.077 | 1.0% | 8.1 | 0.76 |
| 368 | **Kev 0.8B r15** ◆ | 16.3 | LoRA + head | Qwen/Qwen3.5-0.8B-Base | 0.9 | 0.040 | 0.1% | 45.0 | 1.00 |
| 393 | **Laya** ◆ | 9.2 | full fine-tune | ? | 0.4 | 0.140 | 1.2% | 5.8 | 0.76 |
