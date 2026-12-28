# Roadmap

Ideas, roughly in order. Issues and PRs welcome.

- **Fine-tune in the playground.** Train Laya or Kev on your own labelled JSONL, fit temperatures, and compare before and after side by side.
- **Benchmark the December 2026 engines** and replace the September results.
- **More engines:** Strands Decider v2 (Gemma 4 E4B or 12B, very well calibrated), T-Decision-1 4B, D3 9B, Gemini Decisions (hosted).
- **Image questions.** Jev, OpenAI and most Ollama decision models read images now; the playground's contract is text only.
- **Batch throughput:** several states per forward pass. Most engines support it internally; the playground only measures single requests today.
- **Shared leaderboards:** import other people's exported results and compare chips.
- **Linux and CUDA:** the design is portable (engines are just processes), but sandboxing and memory accounting are macOS-specific today.
