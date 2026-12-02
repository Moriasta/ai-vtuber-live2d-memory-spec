# AI VTuber Memory Spec

A reference spec for building an AI virtual character that **expresses itself through Live2D** and **remembers its user over the long term** — written to be read by both people and AI assistants.

打造「能用 Live2D 表現、能長期記得使用者」的 AI 虛擬角色參考規格，人與 AI 都能閱讀。

## Files

| File | Language |
| --- | --- |
| [spec.en.md](spec.en.md) | English |
| [spec.zh-TW.md](spec.zh-TW.md) | 繁體中文 |
| [RESOURCES.en.md](RESOURCES.en.md) · [RESOURCES.zh-TW.md](RESOURCES.zh-TW.md) | Practical resources: projects, libraries, TTS/ASR, memory systems, benchmarks · 實際資源清單 |
| [prototype/](prototype/) | Minimal runnable Python prototype with optional VTube Studio bridge · 最小可執行原型 |

## What's inside

- Driving Live2D from an LLM: parameter ownership, tag-based expressions, streaming output, lip-sync, VTube Studio API
- Long-term memory: six common problems, a four-tier memory architecture, prompt ordering, record schemas
- Data flow tying memory and Live2D together
- What changes when memory spans decades
- Six open research questions, with a literature deep dive on R6 (hallucination fossilization) and R3 (semantic crowding)
- A runnable prototype implementing the core memory rules: write gate, hot buffer, supersede-not-delete, entity-first retrieval, background writes, plus an optional VTube Studio hotkey bridge
- A curated list of verified, practical resources

## How to use it with an AI

Drop `spec.en.md` (or `spec.zh-TW.md`) into a conversation with your AI assistant and ask it to help you build or discuss your project. The spec opens with instructions addressed to the AI, so it knows to treat the content as background and adapt to your needs.

## Status and caveats

- Written collaboratively with an AI assistant and **not peer-reviewed**.
- §1–§4 describe established engineering practice; §5–§6 are extrapolation and open questions.
- Papers and tools in the reference list were checked in December 2026. APIs and library behavior change — check official docs before relying on specifics.

Corrections and pull requests are welcome.

## License

- Documents: [CC BY 4.0](LICENSE) — share and adapt, including commercially, with credit.
- Code in `prototype/`: [MIT](prototype/LICENSE).
