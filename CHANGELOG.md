# Changelog

## 0.2.0 (2026-12-27)

New engines:
- **Ollama decision models:** D3.1 Nano 2B, Perplexity Decider Flash 4B and Nemotron 3.5 Decision 8B. Each runs in a private `ollama serve` inside the engine sandbox. Adding another one takes only an `engines.toml` entry.
- **OpenAI Decisions** (`gpt-6-luna`), hosted, needs a key ([#1](https://github.com/jeffclimbsbikes/system-one-playground/pull/1)).

Updated engines:
- Laya 0.7.0, decider-ai 1.10.0 (fixes NaN answers on Apple GPUs), Kev at `d65de5c` and Jev 1.16.
- Weights are pinned to a revision. Decider 2B and 4B move to the weights published on 2026-10-20, so `make weights` downloads them again. They ship a yes/no temperature of 0.05, which pushes those answers close to 0 or 1.

Fixed:
- Every project now really uses the Python the repo asks for (3.13). The old `.python-version` never reached the subprojects, so a new Mac could pick any newer Python.
- Memory and CPU cover an engine's helper processes, and count weights that llama.cpp maps from disk.
- Stopping or crashing an engine also stops anything it started.
- An engine whose weights are still downloading no longer shows as installed, and its size on disk updates without a restart.
- `HF_HUB_CACHE` now reaches the engines, not only the gateway.

Changed:
- `make weights WEIGHTS="kev-4b pplx-flash"` downloads just those engines. The list comes from `engines.toml`; `scripts/download-weights.sh` is gone.
- Node 22 or newer is required.
- CI runs on macOS 26. Python, UI and Actions dependencies are current.
- The landscape notes and the Decision Index snapshot are from December 2026. The benchmark results are still September's and say so.
- The repository moved to `jeffclimbsbikes`.

## 0.1.0 (2026-09-27)

First public release.

- 10 local engines: Laya ×3, Decider 0.8B/2B/4B, Kev 0.8B/4B, Qwen3.5-4B as a plain-LLM baseline, and a word-overlap floor. Jev is included as a hosted proxy.
- Engines run as sandboxed native processes: no network, restricted writes, no secrets, and they exit with the gateway.
- Playground with tabs (demos), a question builder, raw JSON editing, 10 presets and side-by-side answers.
- Engines page with live CPU, physical-footprint and GPU charts, and a cold-start breakdown.
- Benchmarks on 9 deterministic dataset slices:
  - accuracy, ECE, Brier, wrong@95 and auto@95;
  - reliability chart, accuracy vs latency, confusion matrix, per-language table and item explorer;
  - a leaderboard merged across runs.
- Load tests (throughput and tail latency against concurrency) and a saved run history.
- `make quickstart`, `make suite`, `make verify` and `make doctor`.
