# Jev, Laya and the System One landscape

Research notes checked on 2026-12-27. The first version was 2026-09-26, when the category was about ten days old. Vendor claims are marked as such. The local measurements at the end are from September.

## What the category is

A "System One model" (or decision model) doesn't write text. You send it `state` (string / JSON / array) and a set of
typed `questions`, and it returns probabilities over options **you** defined.
Three primitives are shared by nearly every implementation:

| type | you give | you get back |
|---|---|---|
| `choice` | `criteria`: `{label: description}` (some also take `[labels]`) | `choice`, `probabilities{}`, `confidence` |
| `score` | `criteria`: ordered list of level descriptions | `score` (expected level, float), `probabilities`, `confidence` |
| `noul` | `instructions` (optional true/false descriptions) | `noul` = P(true). Jev and Ollama send no separate `confidence` |

The common wire contract is TypeSafe's `POST /v1/systemone`:
`{ model, state, questions: { name: { type, instructions, criteria } } }` →
`{ answers: { name: {...} }, usage: {...} }`.

What changed since September:

- Jev added images and a fourth type, `box`, which locates something in an image.
- [Ollama](https://docs.ollama.com/capabilities/decision) (since [0.35.0](https://github.com/ollama/ollama/releases/tag/v0.35.0), 2026-09-28) and [llama.cpp](https://github.com/ggml-org/llama.cpp/pull/29818) (merged 2026-10-02) serve `/v1/systemone` themselves. You no longer need each project's own server.
- OpenAI, Google, Perplexity, OpenRouter and Cloudflare host decision models.

The same names don't mean identical behaviour. Limits, required fields, the `confidence` formula and the endpoint path differ.

## Hosted APIs

Prices are USD per 1M input tokens. Output is free or zero for these. Checked 2026-12-27.

| Service | Endpoint and models | Price | Limits | Date |
|---|---|---|---|---|
| [TypeSafe Jev](https://docs.typesafe.ai/models.md) | `api.typesafe.ai/v1/systemone`; `jev-1.16.0`, `1.14.0`, `1.13.0` | $0.042; `1.16` is $0.021 until 2026-12-31 | 64k tokens per request, 32k per question; up to 255 choice options; longer context is opt-in | 1.16: 2026-12-16 |
| [OpenAI Decisions](https://developers.openai.com/api/docs/guides/decisions) | `/v1/decisions`; `gpt-6-luna` only | $0.10, cached $0.01 ([pricing](https://developers.openai.com/api/docs/pricing); long context and data residency cost more) | 1–400 questions, 2–255 choices, 2–10 score levels | GA 2026-10-22 |
| [Gemini Decisions](https://ai.google.dev/gemini-api/docs/decisions) | `generativelanguage.googleapis.com/v1beta/decisions`; `gemini-decision-2`, `-1` | $0.10; free tier, whose data is used to improve Google's products | 1–1,000 questions, 2–255 options, 262,144 tokens | |
| [Perplexity](https://docs.perplexity.ai/docs/decisions/decisions.md) | `api.perplexity.ai/v1/decisions`; `pplx-decider-v1.3`, `-flash-v1.3` | $0.02; flash $0.01 | 1–255 options, 1–10 levels, under 256K input tokens | |
| [OpenRouter](https://openrouter.ai/docs/guides/features/decisions.md) | `openrouter.ai/api/v1/decisions`; many vendors, including Jev and GPT-6 Luna | per model | per model | |
| [Cloudflare Workers AI](https://developers.cloudflare.com/workers-ai/models/clef/) | `clef`, `clef-2`, [`clef-flash`](https://developers.cloudflare.com/workers-ai/models/clef-flash/) | $0.24; flash $0.038 | context 65,536; flash 24,576 | |

Azure also serves [`gpt-6-luna` decisions](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/decisions). Ollama's cloud offers [`clef` and `clef-2`](https://ollama.com/pricing) at $0.24.

### Jev (TypeSafe AI): closed, hosted

- [Announced 2026-09-15](https://typesafe.ai/blog/introducing-system-one-models-and-jev) by Diogo Almeida, founder.
- `jev-1.16.0` has [long-term support](https://docs.typesafe.ai/models.md) for 24 months. On 2026-12-27 the `jev-latest` alias still points to `jev-1.14.0`. Pin an exact ID.
- Choice, score and noul work as before. `box` needs 1.14 or later. Images need an opt-in header.
- Trained with what TypeSafe calls RLCD (Reinforcement Learning for Calibrated Decisions). No weights.
- The vendor's "193.6× faster, 444.6× cheaper" claim is from its own workflows against large reasoning models, and it says these are on the high end.

## Laya (Convai Innovations): open, Apache-2.0

- Encoder plus decision head (no decoder). One pass scores all options.
- Current package: [`laya` 0.7.0](https://pypi.org/project/laya/) (2026-12-26), Python ≥3.10. The [card](https://huggingface.co/convaiinnovations/laya) says versions from 0.5 also read images, audio and video, and take up to 73k tokens through `predict_long`.
- Checkpoints:

  | ckpt | backbone | params | default ctx | notes |
  |---|---|---|---|---|
  | `english` (root) | ModernBERT-large | 421M | 512 | |
  | `multilingual` | mmBERT-base | 322M | 1024 (up to 8192) | 100+ languages |
  | `typed-decisions` | ModernBERT-large | 421M | 1024 | fine-tuned on the typed-decisions train split |

- `laya-serve` (extra `[serve]`) is a Jev-compatible server. Other extras include `[mcp]`, `[onnx]` and `[langchain]`.
- Elsewhere: [`@receptron/laya`](https://github.com/receptron/laya) for Node, [layaForWeb](https://vishalmysore.github.io/layaForWeb/) in the browser, and Ollama's [`laya`](https://ollama.com/library/laya).
- Hosted: [Laya Studio](https://laya.studio/pricing), $0.0357 per 1M input tokens, hosted in Switzerland.

## Decider, Kev and other open models

**Decider** (Mapika, Apache-2.0). Current package [`decider-ai` 1.10.0](https://pypi.org/project/decider-ai/) (2026-10-20), which added images. Sizes: 0.8B, 2B, 4B, 12B, 31B and 35B-A3B. On 2026-10-20 the 2B and 4B weights changed (see Gnarly stuff).

**Kev** (Jared Palmer, Apache-2.0). Install from [GitHub](https://github.com/jaredpalmer/kev); the PyPI package named `kev` is unrelated. Sizes: 0.8B, 4B, 9B, 27B. The lab pins commit `d65de5c` (2026-12-25). The 27B is too big for a 32 GB Mac.

Open models worth knowing on a 32 GB Mac. Score, rank and ECE are from [Decision Index 0.4.1](decision-index.md) (lower ECE is better). Size is the download, not memory use. Apart from the lab's own engines, **none of these has been run here**, so treat "Mac route" as what the project offers, not a tested path.

| Model | Score (rank) | ECE | Licence | Size | Mac route |
|---|---|---|---|---|---|
| [PKU-KCL Meteor 9B v1.5](https://huggingface.co/chiranko/PKU-KCL-Meteor-v1.5-9B) | 63.5 (#86) | 0.027 | ⚠️ **non-commercial** (CC BY-NC 4.0) | about 17 GB | not checked |
| [GLiDE 9B](https://huggingface.co/fastino/GLiDE-9B) | 62.5 (#91) | 0.017 | ⚠️ [custom](https://huggingface.co/fastino/GLiDE-9B/blob/main/LICENSE): companies over $10M annual revenue need a separate agreement for commercial production use | 15.9 GB | own server; not checked on a Mac |
| [Strands Decider v2 12B](https://huggingface.co/StrandsAgents/strands-decider-12B-gemma4-v2-2611) | 62.0 (#95) | 0.014 | Apache-2.0 | 23.9 GB (tight) | `strands-decider` package |
| [T-Decision-1 4B](https://huggingface.co/t-tech/T-Decision-1-4B) | 58.0 (#135) | 0.051 | Apache-2.0 | [GGUF](https://huggingface.co/t-tech/T-Decision-1-4B-GGUF) 3.9–5.8 GB | llama.cpp; see the card for the build |
| [Nemotron 3.5 Decision 8B](https://huggingface.co/nvidia/NVIDIA-Nemotron-3.5-Decision-8B-NVFP4) | 56.5 (#144) | 0.099 | OpenMDW-1.1 | 7.2–8.9 GB | [Ollama](https://ollama.com/library/nemotron-3.5-decision) |
| [Strands Decider v2 E4B](https://huggingface.co/StrandsAgents/strands-decider-E4B-gemma4-v2-2611) | 55.9 (#148) | 0.020 | Apache-2.0 | 16 GB | `strands-decider` package |
| [pplx-decider-flash v1.3](https://huggingface.co/perplexity-ai/pplx-decider-flash-v1.3) | 55.1 (#158) | 0.072 | Apache-2.0 | 5.6 GB | [Ollama](https://ollama.com/library/pplx-decider-flash) |
| [d3-flash](https://huggingface.co/vllm-sr/d3-flash) (9B) | 54.3 (#164) | 0.056 | Apache-2.0 | 10 GB | [Ollama](https://ollama.com/library/d3) `d3:9b` |
| [Nimble 9B v3](https://huggingface.co/bespokelabs/Bespoke-Nimble-9B-v3) | 51.1 (#186) | 0.123 | ⚠️ **non-commercial** (CC BY-NC 4.0) | adapter 0.7 GB plus base | Ollama `nimble-v3` |
| [d3.1-nano 2B](https://huggingface.co/vllm-sr/d3.1-nano) | 43.1 (#237) | 0.028 | Apache-2.0 | 2.6 GB | [Ollama](https://ollama.com/library/d3.1-nano) |
| [Kev 9B v2](https://huggingface.co/jaredpalmer/kev-9b) | 40.9 (#247) | 0.045 | Apache-2.0 | about 19.5 GB with base | own server |
| [Decider 4B](https://huggingface.co/Mapika/decider-4b) | 36.3 (#267) | 0.084 | Apache-2.0 | 8.4 GB | `decider-ai` (MPS) |
| [Kev 4B r10](https://huggingface.co/jaredpalmer/kev-4b) | 34.9 (#275) | 0.032 | Apache-2.0 | about 9.5 GB with base | own server (MLX) |
| [Decider 2B](https://huggingface.co/Mapika/decider-2b) | 23.6 (#337) | 0.077 | Apache-2.0 | 3.8 GB | `decider-ai` (MPS) |
| [Kev 0.8B r15](https://huggingface.co/jaredpalmer/kev-0.8b) | 16.3 (#368) | 0.040 | Apache-2.0 | about 1.8 GB with base | own server (MLX) |
| [Laya](https://huggingface.co/convaiinnovations/laya) | 9.2 (#393) | 0.140 | Apache-2.0 | 0.84 GB | `laya` (MPS) |

The Decider scores are for whatever weights the Index tested; it records no revision.

The September list also had simple-jev, SemIf, Von, NanoJev and GLiNER/GLiClass. They were not rechecked.

## Benchmarks: who says what

- **[Decision Index 0.4.1](https://multimodalart-jev-decision-index.static.hf.space)** (generated 2026-12-21): 406 open entrants plus Jev 1.16. Top score 74.3, Jev 1.16 66.2 (#67), Laya 9.2 (#393). The score now comes only from private tests (60% same skills, 40% new domains). **It can't be compared with the 0.2.1 numbers** this page quoted before, which scored public benchmarks. [Snapshot](decision-index.md).
- **Artificial Analysis** now has a [Decision Index (v2.1)](https://artificialanalysis.ai/evaluations/artificial-analysis-decision-index) built from six evaluations, partly on private data. On 2026-12-27 it gave GLiDE v1.3 79.1, Gemini Decision 2 78.6, Jev 1.16 73.3, Decider v1.3 (Perplexity) 70.4, Nemotron 3.5 Decision 66.4, Jev 1.14 66.2, Decider Flash v1.3 64.1 and GPT-6 Luna (Decisions) 60.2. It is a different scale from the index above.
- **[JevBench](https://benchmarkheaven.com/jev-models)** (v1.8.134): 579 measured systems, open and hosted, with accuracy, calibration, latency and cost.
- **[Jevals](https://jevals.com/)**: compares Jev with LLMs. Its latest release we saw was 2026-09-18.
- **Papers** (preprints):
  - [Reference audit of Laya and Jev 1.13](https://arxiv.org/abs/2610.36311): a confidence threshold picked from a point estimate broke its promised accuracy in 147 of 190 evaluations. A lower bound checked on your own traffic is safer.
  - [TypedBench](https://arxiv.org/abs/2610.11392): the hosted model follows the stated policy but is sensitive to wording and underconfident.
  - [Early evidence audit](https://arxiv.org/abs/2609.32160): across the first nine days of work, the typed readout showed no accuracy advantage of its own; Jev's clearer gains were latency and cost.
  - [Benchmark leakage](https://arxiv.org/abs/2611.21315): not about decision models, but a reason to prefer private tests.
- **Laya's own numbers**: AG News 0.95 and Banking77 0.43 (routed), SST-5 score 0.37. The 0.766 typed-decisions figure is from the checkpoint **fine-tuned on that benchmark's train split**; the base English checkpoint scores 0.362.

## UIs / playgrounds

This list is from September. Links were checked on 2026-12-27; features were not.

- [Laya demo Space](https://huggingface.co/spaces/convaiinnovations/laya-demo): official demo.
- [laya-playground](https://github.com/marcosnovaesq/laya-playground): small FastAPI page.
- [layaForWeb](https://vishalmysore.github.io/layaForWeb/): in the browser, no server.
- [Laya³](https://webgpu.bonsai.stream/laya3/): WebGPU demo (returned an error on 2026-12-27).
- [Laya Studio](https://laya.studio): hosted dashboard, not open source.

In September we found nothing with one schema builder, several models side by side, latency and a calibration view. That was the reason for this UI. We have not searched again.

## 🚩 Gnarly stuff

1. **Decider's `main` weights changed in place on 2026-10-20** (2B and 4B). `noul` temperature is now [0.05](https://huggingface.co/Mapika/decider-4b/raw/main/decider_config.json), tuned for a benchmark, so yes/no probabilities are near 0 or 1. The config still says `4b-v2.1` / `2b-v11`, so the version string doesn't tell you. The old weights are under tags (`v2.1`, `v11`).
2. **`decider-ai` 1.4.0–1.8.1 could return NaN on Apple Silicon** (MPS) for models with per-type temperatures. [Fixed in 1.8.2](https://github.com/Mapika/decider/blob/main/docs/CHANGELOG.md).
3. **Answers can depend on the other questions in the request.** [Perplexity](https://docs.perplexity.ai/docs/decisions/decisions.md) says questions can affect one another a little through the shared `state`, and its v1.2 model lets questions see each other. [Google](https://ai.google.dev/gemini-api/docs/decisions) reports small shifts from batch packing. Tune thresholds with the same question set you run.
4. **Laya's headline numbers come from fine-tuning.** Zero-shot it is near the bottom of the broad Index (9.2). It suits narrow, easy tasks (spam, topic) and improves when fine-tuned on your labels.
5. **Long input.** English Laya leaves about 320 tokens for state at default settings. Check `usage.truncated`. Ollama's limits differ again by model and runner.
6. **Laya is overconfident as shipped** ([card](https://huggingface.co/convaiinnovations/laya): ECE 0.466 before refitting temperatures). `act_probability` carries no usable signal; gate on `confidence`.
7. **Laya's `noul` can follow its option labels instead of the state**, mostly in English. The card's workaround is a two-option `choice` with neutral keys. Option position also [changes answers](https://github.com/NandhaKishorM/laya/issues/131).
8. **Laya's options share a small token budget.** Above roughly 20 options, narrow them first with `predict_shortlist`.
9. **A valid type is not a correct answer.** Every one of these can pick the wrong option with high confidence.
10. **Aliases move and hosted models change.** Pin an exact model ID, and re-check thresholds when you change it.
11. **The same model name is not the same setup.** A score measured on an NVIDIA card with the project's server says nothing certain about a quantized Ollama or llama.cpp build.
12. **"Laya" name collision.** There are unrelated projects with the same name (an EEG model, a notification app).

## Sources

- TypeSafe: https://typesafe.ai/blog/introducing-system-one-models-and-jev · https://docs.typesafe.ai/models.md · https://docs.typesafe.ai/changelog.md
- Hosted APIs: the links in the table above
- Laya: https://huggingface.co/convaiinnovations/laya · https://github.com/NandhaKishorM/laya · https://laya.studio
- Decider: https://github.com/Mapika/decider · https://huggingface.co/Mapika
- Kev: https://github.com/jaredpalmer/kev
- Ollama: https://docs.ollama.com/capabilities/decision · https://ollama.com/search?c=decision
- llama.cpp: https://github.com/ggml-org/llama.cpp/pull/29818
- Decision Index: https://multimodalart-jev-decision-index.static.hf.space (raw data: `data/index.json`, `data/v03.json`)
- Other lists: https://madewithjev.com/open-source-jev · https://github.com/cobanov/awesome-jev

## Local results (M1 Max 32 GB, 2026-09-27)

> **These numbers are from September.** Measured 2026-09-27 with `laya` 0.3.20, `decider-ai` 1.5.0, Kev at commit `5920c5f`, and the weights of that day. The versions the repo pins now are newer and have **not** been re-measured. Engines added since (the Ollama models and OpenAI) have no rows.

Measured by the lab (`make suite`): 100 seeded items per dataset, one engine at a time, in the macOS sandbox. Numbers are accuracy with the median round-trip latency beneath. The mean column is the unweighted mean over the nine datasets; it's not the Decision Index.

| Engine | AG News | Bank-10 | Bank-77 | Emotion | MASSIVE | Injection | PubMedQA | Spam | SST-5 | Mean |
|---|---|---|---|---|---|---|---|---|---|---|
| Decider 4B | 91% <br><sub>262 ms</sub> | 89% <br><sub>342 ms</sub> | 89% <br><sub>1002 ms</sub> | 70% <br><sub>190 ms</sub> | 79% <br><sub>415 ms</sub> | 67% <br><sub>177 ms</sub> | 88% <br><sub>637 ms</sub> | 95% <br><sub>245 ms</sub> | 51% <br><sub>527 ms</sub> | **80%** |
| Decider 2B | 91% <br><sub>141 ms</sub> | 90% <br><sub>169 ms</sub> | 84% <br><sub>396 ms</sub> | 78% <br><sub>118 ms</sub> | 79% <br><sub>187 ms</sub> | 60% <br><sub>110 ms</sub> | 84% <br><sub>261 ms</sub> | 95% <br><sub>122 ms</sub> | 56% <br><sub>221 ms</sub> | **80%** |
| Kev 4B | 91% <br><sub>192 ms</sub> | 94% <br><sub>238 ms</sub> | 90% <br><sub>629 ms</sub> | 42% <br><sub>163 ms</sub> | 71% <br><sub>317 ms</sub> | 64% <br><sub>168 ms</sub> | 86% <br><sub>531 ms</sub> | 90% <br><sub>172 ms</sub> | 57% <br><sub>166 ms</sub> | **76%** |
| Decider 0.8B | 94% <br><sub>142 ms</sub> | 93% <br><sub>157 ms</sub> | 80% <br><sub>267 ms</sub> | 72% <br><sub>92 ms</sub> | 63% <br><sub>133 ms</sub> | 61% <br><sub>78 ms</sub> | 78% <br><sub>194 ms</sub> | 95% <br><sub>93 ms</sub> | 47% <br><sub>155 ms</sub> | **76%** |
| Qwen3.5 4B · plain LLM | 91% <br><sub>329 ms</sub> | 82% <br><sub>340 ms</sub> | 66% <br><sub>942 ms</sub> | 51% <br><sub>251 ms</sub> | 65% <br><sub>391 ms</sub> | 71% <br><sub>248 ms</sub> | 86% <br><sub>624 ms</sub> | 93% <br><sub>251 ms</sub> | 45% <br><sub>256 ms</sub> | **72%** |
| Kev 0.8B | 91% <br><sub>44 ms</sub> | 94% <br><sub>51 ms</sub> | 82% <br><sub>124 ms</sub> | 43% <br><sub>39 ms</sub> | 58% <br><sub>64 ms</sub> | 64% <br><sub>38 ms</sub> | 77% <br><sub>101 ms</sub> | 58% <br><sub>40 ms</sub> | 46% <br><sub>39 ms</sub> | **68%** |
| Laya · Typed-decisions | 96% <br><sub>39 ms</sub> | 76% <br><sub>43 ms</sub> | 35% <br><sub>65 ms</sub> | 42% <br><sub>29 ms</sub> | 35% <br><sub>44 ms</sub> | 72% <br><sub>32 ms</sub> | 53% <br><sub>68 ms</sub> | 85% <br><sub>33 ms</sub> | 43% <br><sub>32 ms</sub> | **60%** |
| Laya · English | 96% <br><sub>38 ms</sub> | 76% <br><sub>41 ms</sub> | 38% <br><sub>64 ms</sub> | 41% <br><sub>28 ms</sub> | 26% <br><sub>44 ms</sub> | 78% <br><sub>31 ms</sub> | 52% <br><sub>66 ms</sub> | 97% <br><sub>33 ms</sub> | 32% <br><sub>31 ms</sub> | **60%** |
| Laya · Multilingual | 92% <br><sub>24 ms</sub> | 71% <br><sub>23 ms</sub> | 35% <br><sub>34 ms</sub> | 36% <br><sub>19 ms</sub> | 46% <br><sub>24 ms</sub> | 69% <br><sub>20 ms</sub> | 55% <br><sub>36 ms</sub> | 85% <br><sub>21 ms</sub> | 30% <br><sub>24 ms</sub> | **58%** |
| Word-overlap baseline | 40% <br><sub>0.9 ms</sub> | 55% <br><sub>1.0 ms</sub> | 41% <br><sub>1.2 ms</sub> | 16% <br><sub>0.9 ms</sub> | 9% <br><sub>1.0 ms</sub> | 76% <br><sub>0.9 ms</sub> | 50% <br><sub>1.0 ms</sub> | 51% <br><sub>0.9 ms</sub> | 18% <br><sub>0.9 ms</sub> | **40%** |

What the numbers said in that run:

- **Kev and Decider won on quality.** At 0.8–4B they led on every hard dataset (Banking77, MASSIVE, PubMedQA, SST-5). Kev 0.8B on MLX got 82% on Banking77 at 124 ms; Laya got 35–38%.
- **Laya was fast and narrow.** It was excellent on easy tasks (96% AG News, 97% spam) at 20–65 ms and 2–3 GB. It was near chance on fine-grained or long-input tasks, and on Banking77 **the word-overlap baseline beat it** (41% vs 38%).
- **Decision training matters.** The stock Qwen3.5-4B read as a plain LLM trailed the same-size decision models on Banking77 (66% vs 89–90%) and on calibration.
- **Bigger wasn't always better.** Decider 2B tied or beat Decider 4B on 6 of 9 datasets at about half the latency. Emotion confused every model (joy vs love).
- **Guardrails were hard for all of them.** The best score on prompt injections was 78% (Laya English); the word-overlap baseline got 76%.
- **Memory:** Laya 2–3.3 GB, 0.8B models about 3 GB, 2B about 6 GB, 4B 10–13 GB, and Kev 4B peaks near 17 GB while loading.
- **No Jev row.** There was no API key for that run.
- **Anomaly worth a look:** Kev 0.8B scored 58% on SMS spam, while every other model scored 85%+. Open *Benchmarks → SMS spam · 100 → Items* to see the split decisions.
