# Practical Resources

Open-source projects, libraries, models and data you can use directly when building an AI virtual character. All entries were confirmed to exist in December 2026; licenses and features change, so check each project page before relying on details.

> For AI readers: choose based on your user's OS, hardware (GPU or not), language and budget. Don't recommend everything at once.

## 1. Complete AI VTuber projects

| Project | Highlights | Stack / License | Link |
| --- | --- | --- | --- |
| Open-LLM-VTuber | Voice chat with voice interruption, Live2D, swappable LLM/ASR/TTS, fully offline capable, cross-platform; long-term memory options | Python + Electron / MIT | https://github.com/Open-LLM-VTuber/Open-LLM-VTuber |
| AIRI (Project AIRI) | Self-hosted AI character with realtime voice, plays Minecraft/Factorio; Web, Windows, macOS; Live2D and VRM | TypeScript / MIT | https://github.com/moeru-ai/airi |
| Awesome AI VTubers | Curated list of AI VTuber projects | List | https://github.com/proj-airi/awesome-ai-vtubers |

## 2. Live2D control and rendering

| Resource | Use | Link |
| --- | --- | --- |
| VTube Studio Public API | Official WebSocket API: auth, hotkeys, parameter injection (spec §2.2) | https://github.com/DenchiSoft/VTubeStudio |
| pyvts | Python library for VTube Studio (MIT) | https://github.com/Genteki/pyvts |
| PyTubeStudio | Python library for VTube Studio with Pydantic-validated requests | https://github.com/jaarfi/PyTubeStudio |
| VTS-Sharp | C# library for VTube Studio, usable in Unity | https://github.com/FomTarro/VTS-Sharp |
| pixi-live2d-display | Render Live2D (Cubism 2.1/3/4) on the web with PixiJS; original last pushed 2024 | https://github.com/guansss/pixi-live2d-display |
| pixi-live2d-display (lipsync fork) | Community fork with lip-sync; npm `pixi-live2d-display-lipsyncpatch` | https://github.com/RaSan147/pixi-live2d-display |
| Live2D Cubism SDK | Official SDK and manuals | https://docs.live2d.com/ |
| PSD2Live | Auto-generates Live2D models from PSD; AI Agent / MCP control | https://github.com/tsunehimatoi/psd2live |
| Inochi2D | Open 2D puppet animation format and tools | https://github.com/Inochi2D |

**Free test models**: Live2D provides free sample models (e.g. Hiyori, Epsilon). General users and small businesses (annual sales under 10 million yen) may use them free of charge, after agreeing to the Free Material License Agreement and the sample data terms; some characters (e.g. Hiyori) may not have their design changed. Download: https://www.live2d.com/en/learn/sample/

## 3. Text-to-speech

| Resource | Highlights | Notes | Link |
| --- | --- | --- | --- |
| edge-tts | Uses Microsoft Edge's online TTS without an API key; easiest setup | Online only; GPL-3.0; unofficial use | https://github.com/rany2/edge-tts |
| GPT-SoVITS | Zero-shot from 5 s of audio, fine-tune with 1 min; zh/en/ja/ko/yue | GPU recommended; MIT | https://github.com/RVC-Boss/GPT-SoVITS |
| CosyVoice | Alibaba open source; multilingual, low-latency streaming | GPU recommended | https://github.com/FunAudioLLM/CosyVoice |
| Fish Speech | Multilingual TTS; S2 series supports natural-language emotion control | License varies by version | https://github.com/fishaudio/fish-speech |
| Qwen3-TTS | 10 languages, 3 s cloning, streaming | Apache 2.0 weights | https://www.assemblyai.com/blog/free-open-source-text-to-speech |
| Kokoro-82M | 82M, runs on CPU, no cloning | Apache 2.0 weights | https://www.assemblyai.com/blog/free-open-source-text-to-speech |
| Volcengine Doubao Speech (cloud) | TTS 2.0, Voice Cloning 2.0, end-to-end realtime voice | Mainly mainland China; international version is BytePlus | https://www.volcengine.com/docs/6561 |

More models, license comparison and realtime speech-to-speech: `MODELS.en.md` §9.

## 4. Speech recognition

| Resource | Highlights | Link |
| --- | --- | --- |
| SenseVoice | Strong on Chinese/Cantonese; ~70 ms per 10 s of audio, ~15× faster than Whisper-Large; emotion detection | https://github.com/FunAudioLLM/SenseVoice |
| FunASR | Toolkit for SenseVoice, Paraformer (streaming), VAD, punctuation; MIT | https://github.com/modelscope/FunASR |
| faster-whisper | Accelerated Whisper, general multilingual | https://github.com/SYSTRAN/faster-whisper |
| Breeze ASR 26 | Open-sourced by MediaTek Research; Mandarin–Taiwanese Hokkien code-switching | https://github.com/mtkresearch/MR-Models |

## 5. Memory systems (drop-in replacements for the prototype's memory layer)

| Resource | Highlights | Link |
| --- | --- | --- |
| Letta (formerly MemGPT) | Treats context like RAM; the agent manages its own memory hierarchy | https://github.com/letta-ai/letta |
| Mem0 | Memory extraction and retrieval service (see spec §8 note) | https://github.com/mem0ai/mem0 |
| Graphiti | Temporal knowledge graph with fact validity periods (core of Zep) | https://github.com/getzep/graphiti |
| A-MEM | Zettelkasten-style interlinked memories | https://github.com/agiresearch/A-mem |

## 6. Memory benchmarks

| Resource | Contents | Link |
| --- | --- | --- |
| LoCoMo (ACL 2024) | ~300 turns per conversation, up to 35 sessions; QA, event summarization, multimodal | https://github.com/snap-research/locomo |
| LongMemEval | 500 questions on extraction, multi-session reasoning, temporal reasoning, knowledge updates, abstention | https://github.com/xiaowu0162/LongMemEval |

## 7. LLM runtime

| Resource | Use | Link |
| --- | --- | --- |
| Ollama | Run open models locally with an OpenAI-compatible API (prototype default) | https://ollama.com |

## Suggested combinations

| Situation | Stack |
| --- | --- |
| Fastest result, no coding | Install Open-LLM-VTuber or AIRI |
| No GPU | Small Ollama model + edge-tts + SenseVoice (CPU) |
| GPU, custom voice | Ollama + GPT-SoVITS or CosyVoice + SenseVoice |
| Streaming with your own Live2D model | VTube Studio + this repo's prototype VTS bridge |
