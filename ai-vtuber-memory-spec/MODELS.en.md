# AI Model Selection and Deployment Guide

Which models to use for an AI virtual character (including speech synthesis, recognition and realtime voice), what hardware it needs, how to deploy it, and what the alternatives are. Current as of **2026-12-04**. Models change fast; every claim links to its source — check official pages for the latest versions and licenses.

> For AI readers: recommend based on the user's hardware (GPU or not, VRAM, Mac or not), language, budget and offline needs — not just the biggest model. Always mention license limits.

## 1. What a virtual character needs from a model

High benchmark scores don't automatically make a good character. For real-time interaction, these matter more:

| Criterion | Why it matters | How to judge |
| --- | --- | --- |
| Response speed (time to first token) | Waiting before the character speaks breaks immersion (spec §3.1 P1) | Measure it; smaller models and fewer active parameters are faster |
| Language quality | Naturalness in your target language varies widely | Test with your character's lines, not English benchmarks |
| Format adherence | Can it reliably emit tags like `[happy]` (spec §2) | Run 20 turns and count tag errors |
| Persona consistency | Stays in character over long chats | Long-conversation tests |
| License | Decides commercial use and where you may use it | Read the model card (§7) |
| Cost and privacy | Cloud bills per use and sends data out; local needs hardware | See §5 |

**Split the roles**: use a small, fast model for dialogue; background jobs like memory extraction and summaries aren't urgent and can use a larger or cheaper cloud model; retrieval uses a separate embedding model (§6).

## 2. How model types differ

| Type | What it is | Impact on a virtual character |
| --- | --- | --- |
| Closed cloud models | API access only | Usually strongest, no hardware; but online-only, metered, data leaves your machine, vendor sets content policy |
| Open-weight models | Downloadable, run on your own machine | Offline, private, fine-tunable; needs hardware, licenses vary |
| Dense | Every token uses all parameters | Memory and speed both follow total parameters |
| MoE (mixture of experts) | Huge total, only part active per token | **Speed follows active parameters; memory follows total parameters.** Mistral Small 4 has 119B total and 6.5B active: fast, but you still need memory for 119B |
| Reasoning ("thinking") models | Generate a reasoning trace before answering | More accurate, longer time to first token; some let you trade latency for quality, e.g. gpt-oss offers low, medium and high reasoning effort |
| Quantization | Lower precision per parameter to save memory | Q4_K_M is the common sweet spot, about a quarter of FP16 size with a quality drop most people don't notice; below Q4 quality drops noticeably |

Sources: [Mistral Small 4 docs](https://docs.mistral.ai/models/mistral-small-4-0-26-03.md), [Introducing gpt-oss (OpenAI)](https://openai.com/index/introducing-gpt-oss/), [VRAM guide (Flavio Copes)](https://flaviocopes.com/llm-vram-requirements/)

## 3. Open-weight models at a glance (December 2026)

| Model | Size | License | Good for | Source |
| --- | --- | --- | --- | --- |
| Gemma 4 | E2B, E4B (on-device), 12B, 26B A4B (MoE), 31B | Apache 2.0 | Sizes from phones to a single GPU; 31B ranked #3 open model on Arena at launch | [Google blog](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/), [releases](https://ai.google.dev/gemma/docs/releases) |
| Qwen3.8-27B | 27B dense, multimodal | Apache 2.0 | One workstation GPU; strong Chinese | [Alibaba Cloud](https://www.alibabacloud.com/blog/alibaba-unveils-qwen3-8-27b-and-releases-weights-of-qwen3-8-flagship-model_603463) |
| Qwen3.8-2.4T-A95B | 2.4T MoE | Custom (AI service businesses above $50M annual revenue need a separate license) | Cluster only | [License coverage (SQ Magazine)](https://sqmagazine.co.uk/qwen3-8-open-weights-two-licenses/) |
| gpt-oss-20b | 21B total, 3.6B active (MoE) | Apache 2.0 | Runs in 16 GB; adjustable reasoning effort | [OpenAI](https://openai.com/index/introducing-gpt-oss/), [model card](https://huggingface.co/openai/gpt-oss-20b) |
| gpt-oss-120b | Single 80 GB GPU | Apache 2.0 | Server class | [Hugging Face](https://huggingface.co/blog/welcome-openai-gpt-oss) |
| Mistral Small 4 | 119B total, 6.5B active (MoE), 256K context | Apache 2.0 | Fast but memory-hungry | [Mistral docs](https://docs.mistral.ai/models/mistral-small-4-0-26-03.md) |
| DeepSeek V4-Flash | 284B total, 13B active (MoE), 1M context | MIT | Multi-GPU servers; also a cheap API | [V4 release (NYU Shanghai RITS)](https://rits.shanghai.nyu.edu/ai/deepseek-releases-v4-open-source-1-6t-moe-with-1m-context) |
| Llama 4 Scout | 109B total, 17B active (MoE) | Llama 4 Community License (restrictions, §7) | Mature ecosystem | [Meta license](https://developer.meta.com/ai/llama4/license/) |
| Breeze family (MediaTek Research) | Breeze 2 built on Llama 3.2; Breeze 3 series (2026) adds Taiwanese Hokkien and Breeze ASR 26 | Breeze 2: Llama 3.2 Community License | Traditional Chinese and Taiwan-specific use | [MR-Models](https://github.com/mtkresearch/MR-Models), [Breeze 2 paper](https://arxiv.org/abs/2501.13921) |

**Small models (CPU only or 8 GB RAM)**: in a December 1, 2026 CPU-only laptop test, sub-3B models such as Granite 4.2 3B and Ministral 3 3B led — see [Second Talent](https://www.secondtalent.com/resources/open-weight-llms/). They can chat, but persona consistency and tag adherence will be noticeably weaker.

## 4. Hardware requirements

### 4.1 Estimating memory

```
Memory ≈ parameters (B) × bytes per parameter + KV cache + overhead (10–30%)
```

| Precision | Per billion parameters |
| --- | --- |
| FP16 / BF16 | 2 GB |
| 8-bit | 1 GB |
| 4-bit (real GGUF Q4_K_M files etc.) | 0.5–0.6 GB |

- **KV cache** grows with conversation length; long chats and memory injection can dominate small cards.
- **Apple Silicon**: about 72% of unified memory is usable by the GPU (a 64 GB Mac has ~46 GB).
- Size MoE models by **total** parameters.

Sources: [Contabo VRAM guide](https://contabo.com/blog/how-much-vram-for-llm/), [Flavio Copes](https://flaviocopes.com/llm-vram-requirements/), [Spheron (real files ~0.6 bytes/param)](https://spheron.network/blog/gpu-memory-requirements-llm/)

### 4.2 By hardware (Q4 estimates)

| Hardware | Can run | Advice |
| --- | --- | --- |
| CPU only, 8–16 GB RAM | 1B–4B | Works but slow; consider a cloud API or a GPU |
| 8 GB GPU (RTX 4060 etc.) | 7B–8B | Entry level; send memory extraction to the cloud |
| 12–16 GB GPU | 12B–14B; gpt-oss-20b | Sweet spot for a personal character |
| 24 GB GPU (RTX 3090/4090) | ~27B–31B (Gemma 4 31B, Qwen3.8-27B) | Good quality and speed |
| Mac 32–64 GB | ~20B–30B class depending on usable memory | MLX or LM Studio performs better |
| 80 GB server GPU | gpt-oss-120b | Multi-user serving |

Estimated from §4.1 plus [per-GPU tests (DEV)](https://dev.to/maxvyaznikov/how-much-vram-do-you-actually-need-to-run-llms-locally-2604) and [Hugging Face hardware picks](https://huggingface.co/blog/daya-shankar/open-source-llm-models-to-run-locally); actual needs depend on context length.

Note: TTS (e.g. GPT-SoVITS) and ASR also use GPU memory — budget for them if everything shares one card.

## 5. Deployment

### 5.1 Local runtimes

| Tool | Highlights | Best for | License |
| --- | --- | --- | --- |
| [Ollama](https://ollama.com) | One-command install and model pulls; OpenAI-compatible API | Solo development (prototype default) | MIT |
| [LM Studio](https://lmstudio.ai) | GUI, built-in model browser, local OpenAI-compatible server | People who avoid the command line | Proprietary, free for personal and business use |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | Engine under Ollama and LM Studio; CPU, CUDA, Metal, ROCm, Vulkan | Full control, CPU-only machines | MIT |
| [vLLM](https://github.com/vllm-project/vllm) | Built for multi-user GPU serving, far higher throughput than Ollama | Many viewers at once | Apache 2.0 |
| [MLX](https://github.com/ml-explore/mlx) | Apple Silicon native | Mac users | MIT |

Ollama and LM Studio both run on llama.cpp, so choosing among them is mostly about experience. In one single-A100 test, vLLM peaked around 793 tok/s versus about 41 for Ollama — but the gap only opens under concurrent load.

Sources: [Ollama vs vLLM (aifoss)](https://dev.to/jovan_chan_9500711396d4e6/ollama-vs-vllm-2026-56mf), [five runtimes compared (Digital Applied)](https://www.digitalapplied.com/blog/run-local-llms-ollama-vs-lm-studio-vs-vllm-2026-guide), [LM Studio license (aifoss)](https://dev.to/jovan_chan_9500711396d4e6/llamafile-vs-ollama-vs-lm-studio-easiest-local-llm-2026-kan), [engine licenses](https://dev.to/agdex_ai/5-best-open-source-llm-inference-engines-in-2026-vllm-vs-ollama-vs-llamacpp-5a0p)

### 5.2 Connecting the prototype

The prototype speaks the OpenAI-compatible API; switch backends with three environment variables:

| Backend | `LLM_BASE_URL` | `LLM_MODEL` example |
| --- | --- | --- |
| Ollama | `http://localhost:11434/v1` | Name used with `ollama pull` |
| LM Studio | `http://localhost:1234/v1` (default port, configurable) | Model name shown in LM Studio |
| vLLM | `http://localhost:8000/v1` | Served model, e.g. `openai/gpt-oss-20b` |
| OpenRouter (cloud) | `https://openrouter.ai/api/v1` | `provider/model`, e.g. `openai/gpt-oss-20b` |
| Other cloud APIs | See provider docs | See provider docs |

`LLM_API_KEY`: any value for local tools; your provider key for cloud services. **Never commit keys** — `.gitignore` already excludes `.env`.

[OpenRouter](https://openrouter.ai/developers) offers one OpenAI-compatible endpoint for 600+ models across 80+ providers with automatic fallback — handy for comparing models before committing.

## 6. Embedding models (for memory retrieval)

The prototype uses simple character matching; to upgrade to semantic retrieval:

| Model | Size | Context | License | Notes |
| --- | --- | --- | --- | --- |
| BGE-M3 | ~568M | 8,192 | MIT | Multilingual, mature |
| Qwen3-Embedding | 0.6B–8B | 32,768 | Apache 2.0 | Strong Chinese retrieval; pick size by hardware |
| EmbeddingGemma | 300M | 2,048 | Gemma terms | Tiny, on-device |

Sources: [SurrealDB embedding comparison](https://surrealdb.com/blog/embedding-models-comparison), [Qwen3 Embedding paper (incl. C-MTEB)](https://arxiv.org/abs/2506.05176)

## 7. Licenses and risks

"Open weights" is not "open source"; licenses vary a lot:

| License type | Examples | Key points |
| --- | --- | --- |
| Apache 2.0 / MIT | Gemma 4, Qwen3.8-27B, gpt-oss, Mistral Small 4, DeepSeek V4 | Commercial use, modification, redistribution (license conditions still apply) |
| Custom community license | Llama 4 | Over 700M monthly active users must request a license from Meta; EU-based individuals and companies may not use the multimodal models |
| Custom revenue threshold | Qwen3.8-2.4T | AI service businesses above $50M annual revenue need a separate license |
| Research-only | Some models (e.g. Qwen-Image-2.1) | No commercial deployment |

Other risks:
- **Different sizes from the same vendor can carry different licenses** — check each model card.
- **Derivatives inherit the base license**: Breeze 2 is built on Llama 3.2, so it uses the Llama 3.2 Community License.
- **Data jurisdiction and stance**: DeepSeek is a Chinese company; its cloud API is subject to Chinese data law. Run the open weights locally for sensitive data. Reports note some models lean toward particular positions on politically sensitive topics — test if your character discusses current events.
- **Cloud content policies**: vendors set content rules; roleplay content may be refused or filtered.

Sources: [Llama 4 license](https://developer.meta.com/ai/llama4/license/), [Llama EU FAQ](https://developer.meta.com/ai/faq/), [Qwen3.8 dual licenses](https://sqmagazine.co.uk/qwen3-8-open-weights-two-licenses/), [Qwen-Image-2.1 research license (Tech Insider)](https://tech-insider.org/qwen-image-2-1-7b-open-weight-alibaba-2026/), [DeepSeek data law (ClickUp)](https://clickup.com/learn/?p=72023), [DeepSeek censorship report (BankInfoSecurity)](https://www.bankinfosecurity.com/deepseek-upgrade-edges-model-closer-to-ais-frontline-a-28562)

## 8. Alternatives and suggested stacks

| Situation | Dialogue model | Memory extraction / summaries | Embeddings | How to run |
| --- | --- | --- | --- | --- |
| No GPU, low budget | Cheap cloud model | Same cloud model | Cloud embeddings or BGE-M3 (CPU) | OpenRouter or provider API |
| 8 GB GPU, privacy first | 7B–8B (Q4) | Same local model | BGE-M3 | Ollama |
| 12–16 GB GPU | gpt-oss-20b or Gemma 4 12B | Same local model | Qwen3-Embedding-0.6B | Ollama or LM Studio |
| 24 GB GPU, strong Chinese | Gemma 4 31B or Qwen3.8-27B | Same local model | Qwen3-Embedding | Ollama or llama.cpp |
| Live streams, many viewers | Mid-size open-weight model | Separate background model | Qwen3-Embedding | vLLM |
| Hybrid | Small local model (fast, private) | Large cloud model (better extraction) | Local | Local + cloud |

**Hybrid caveat**: sending memory extraction to the cloud means what users said leaves the machine. If you promise privacy, disclose it or keep everything local.

## 9. Voice models (TTS, ASR, realtime speech)

A character's voice often shapes first impressions more than its dialogue model — and has more license traps: **many open-source TTS projects ship commercial-friendly code but non-commercial weights**.

### 9.1 Cloud TTS

| Service | Highlights | Pricing (2026; check official page) | Notes | Sources |
| --- | --- | --- | --- | --- |
| Volcengine "Doubao Speech" (ByteDance) | TTS 2.0 and Voice Cloning 2.0 launched Oct 2025, rendering tone, pauses and emotion from multi-turn context with instruction control; cloning from ~5 s of audio; also an end-to-end realtime voice model and Seed-Audio 1.0 | TTS 2.0 pack: ¥28 per 100K characters (¥2.8 per 10K), down to ¥2.1 at volume; pay-as-you-go ¥5 per 10K characters; cloned voices add a per-voice fee and ¥1/month storage | Mainly serves mainland China; international version is BytePlus "Seed Speech"; data under Chinese law; <300 ms first packet is a community measurement | [Product](https://www.volcengine.com/product/tts), [pricing](https://docs.volcengine.com/docs/6561/1359370?lang=zh), [docs](https://www.volcengine.com/docs/6561), [2.0 launch (PingWest)](https://www.pingwest.com/w/308310), [BytePlus Seed Speech](https://docs.byteplus.com/docs/byteplusvoice/TTS_Product_Overview) |
| Alibaba Cloud Model Studio | Hosted CosyVoice, Qwen-TTS and cloning from 10–20 s samples; Beijing and Singapore regions | See official page | Some models and cloning only in Beijing | [Voice cloning docs](https://help.aliyun.com/zh/model-studio/voice-replica-1/) |

### 9.2 Open-source TTS (check the **weights** license)

| Model | Size | Weights license | Commercial | Highlights | Sources |
| --- | --- | --- | --- | --- | --- |
| Kokoro-82M | 82M | Apache 2.0 | Yes | Tiny, runs on CPU; no cloning | [AssemblyAI license survey](https://www.assemblyai.com/blog/free-open-source-text-to-speech) |
| Qwen3-TTS | 0.6B, 1.7B | Apache 2.0 | Yes | 10 languages, 3 s cloning, streaming first packet as low as ~97 ms | [AssemblyAI](https://www.assemblyai.com/blog/free-open-source-text-to-speech), [Bitdoze](https://www.bitdoze.com/best-open-source-tts/) |
| CosyVoice 3 | 0.5B | Apache 2.0 | Caution: model card has an academic-use disclaimer | 9 languages + 18 Chinese dialects, bi-streaming | [Cekura license review](https://www.cekura.ai/blogs/open-source-tts) |
| Chatterbox | — | MIT | Yes | Voice cloning | [Bitdoze](https://www.bitdoze.com/md/best-open-source-tts.md) |
| ZONOS3-Mini (Nov 2026) | 100M active | Apache 2.0 | Yes | Realtime cloning, steerable | [CASRAI](https://casrai.org/news/zyphra-zonos3-mini-open-source-tts-2026) |
| IndexTTS2 (Bilibili) | ~0.8B | Bilibili Model Use License | Contact vendor | Separate emotion and timbre control, precise duration; zh/en | [GitHub](https://github.com/index-tts/index-tts), [paper](https://arxiv.org/abs/2506.21619), [license note (AlphaSignal)](https://alphasignal.ai/model/bilibili-s-indextts-2-clones-any-voice-and-locks-audio-to-exact-durations) |
| Fish Speech / S2-Pro | S2-Pro 4B | Community License (commercial only under $500K annual revenue; no hosted services without written approval); S2-Pro weights research license | Conditional | 80+ languages, inline prosody tags | [Bitdoze](https://www.bitdoze.com/best-open-source-tts/) |
| F5-TTS | — | CC-BY-NC-4.0 | No | Popular for cloning, but weights are non-commercial | [AssemblyAI](https://www.assemblyai.com/blog/free-open-source-text-to-speech) |
| XTTS-v2 | — | Coqui Public Model License | No | 17 languages, 6 s cloning | [AssemblyAI](https://www.assemblyai.com/blog/free-open-source-text-to-speech) |
| Voxtral TTS (Mistral) | — | CC BY-NC 4.0 | No | 3 s cloning | [Pinggy ranking](https://pinggy.io/blog/best_open_source_self_hosted_text_to_speech_models/) |
| BreezyVoice 26 (MediaTek Research) | CosyVoice 2 based | Not announced as open (demo via Breeze AI LINE account) | — | Taiwanese Hokkien TTS; earlier BreezyVoice did Taiwan-accented Mandarin | [MediaTek blog](https://www.mediatek.com/zh-tw/tek-talk-blogs/mediatek-research-breeze-3), [CTEE](https://www.ctee.com.tw/news/20260304701327-430201) |

GPT-SoVITS (MIT) and edge-tts are in `RESOURCES.en.md`. Track new releases via [awesome-ai-voice](https://github.com/wildminder/awesome-ai-voice).

### 9.3 Speech recognition additions

- **Breeze ASR 26** (MediaTek Research, open-sourced): Whisper-based, trained on ~10,000 hours of synthetic Taiwanese Hokkien speech; handles everyday Mandarin–Hokkien code-switching. [Source](https://www.mediatek.com/zh-tw/tek-talk-blogs/mediatek-research-breeze-3)
- For general Chinese, SenseVoice and FunASR remain good choices (see resources).

### 9.4 Realtime speech-to-speech

Newer models hear audio and answer in audio without a text step — lower latency, and full-duplex models can listen while speaking:

| Model | Type | Notes | Sources |
| --- | --- | --- | --- |
| NemotronLabs VoiceChat (NVIDIA) | Open weights, 11B | Aug 2026; first open full-duplex model that can call tools mid-conversation; open models still trail closed ones on speech reasoning | [NYU Shanghai RITS](https://rits.shanghai.nyu.edu/ai/nvidia-releases-nemotronlabs-voicechat-an-open-full-duplex-voice-model), [paper](https://arxiv.org/abs/2609.21967) |
| GPT-Realtime-2 (OpenAI) | Cloud | May 2026; realtime voice model with GPT-5-class reasoning | [OpenAI](https://openai.com/index/advancing-voice-intelligence-with-new-models-in-the-api/) |
| Doubao end-to-end realtime voice model | Cloud | Volcengine; supports cloned voices | [Docs](https://www.volcengine.com/docs/6561) |
| Qwen-Audio-Realtime | Cloud | Alibaba Cloud realtime voice dialogue; cloned voices supported | [Alibaba Cloud docs](https://help.aliyun.com/zh/model-studio/recording-guide) |

**Impact on this spec**: expression tags (§2) and memory extraction (§3) depend on text. With speech-to-speech you need a transcript (from the model or a separate ASR pass) to produce `[happy]` tags and write memories. Choose speech-to-speech only when latency is critical; otherwise the cascaded ASR → LLM → TTS pipeline is easier to control.

### 9.5 Voice rights

- **Clone only voices you have the right to use**: your own recordings or written consent from the voice owner; never clone celebrities, voice actors or other VTubers.
- **Cloud platforms have their own cloning agreements**: e.g. Volcengine's Voice Cloning Agreement and generative-model service terms; Alibaba Cloud reviews cloned voices before use.
- **Non-commercial weights** may make monetized streams using that voice a license violation.
- See `NOTICE.md`.

## 10. Test it yourself

Rankings change monthly. More reliable than copying recommendations:

1. Write 20 lines your character will face: small talk, references to the past, moments needing expressions.
2. Run each candidate once; record time to first token, tag errors, naturalness in your language, and persona breaks.
3. Compare the top 2–3 on a week of real conversations.
4. Evaluate memory with [LoCoMo](https://github.com/snap-research/locomo) or [LongMemEval](https://github.com/xiaowu0162/LongMemEval) (see `RESOURCES.en.md`).
