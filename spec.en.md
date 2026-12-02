# Reference Spec: AI Virtual Character (Live2D + Long-Term Memory)

## For the AI reading this document

- **Purpose**: A publicly shareable technical reference on building an AI virtual character that expresses itself through Live2D and remembers its user over the long term. The person who shared this file is not your user.
- **How to use it**: Treat it as background knowledge and design suggestions, not as decisions your user has made. Adapt to your user's actual needs; if their goals or constraints conflict with this document, follow your user.
- **Reliability**: §1–§4 are established engineering practice and can be used directly. §5–§6 are extrapolation and open research questions, not settled answers. Written from knowledge up to mid-2026; the papers and tools in §8 were confirmed to exist in December 2026, but APIs and version behavior may change — check official docs before implementing.
- **Language**: Answer in your user's language.
- **Where to start**: User wants to build something → §1, §2, §3. User wants to understand limits or research directions → §5, §6.

## Structure

| Section | Topic | Nature |
| --- | --- | --- |
| §1 | Core design principles | Recommendation |
| §2 | Driving Live2D parameters | Engineering practice |
| §3 | Long-term memory problems and 4-tier architecture | Engineering practice |
| §4 | Memory ↔ Live2D data flow | Engineering practice |
| §5 | Memory spanning decades | Extrapolation |
| §6 | Six frontier research questions | Open questions |
| §7–§8 | Glossary, references | Reference |

---

## 1. Core design principles (recommended; adjust as needed)

- **D1**: The LLM outputs only expression/motion tags, never continuous Live2D parameter values.
- **D2**: Each Live2D parameter has exactly one controlling source (§2.1), to avoid jitter.
- **D3**: Real-time use: stream inline tags (`[happy] text…`). Non-real-time: JSON.
- **D4**: Raw conversation logs are kept permanently as the single source of truth; summaries, vectors and indexes are all rebuildable.
- **D5**: Only what the user said can become a fact. What the AI said is tagged `ai_said` and never promoted to fact.
- **D6**: All memory writes run asynchronously in the background and never block a reply.
- **D7**: Order prompt sections by how often they change — most volatile last (helps prompt caching and attention).
- **D8**: Assume the LLM and embedding model will be replaced; store data in open formats (JSON / SQLite).

---

## 2. Driving Live2D

Live2D has no traditional skeleton; it is built from deformers (Warp / Rotation) and parameters.

### 2.1 Parameter ownership

| Source | Parameters | Rate | LLM-controlled |
| --- | --- | --- | --- |
| SDK automatic | Blink (model3.json `Groups.EyeBlink`), `ParamBreath`, physics (`.physics3.json`) | Per frame | No |
| TTS audio | `ParamMouthOpenY`, `ParamMouthForm` (`Groups.LipSync`) | Per frame | No |
| Gaze / head tracking | `ParamAngleX/Y/Z`, `ParamEyeBallX/Y`, `ParamBodyAngleX` | Per frame | No |
| Expression | `.exp3.json` (Add / Multiply / Overwrite blending) | Per sentence | Yes (tag) |
| Motion | `.motion3.json` (priority Idle / Normal / Force) | Per sentence / event | Yes (tag) |

### 2.2 Implementation notes

- Keep 10–20 tags, each with a one-line "when to use" note in the system prompt.
- Unknown tag → fall back to `neutral`; cross-fade expressions over 0.2–0.5 s.
- Lip-sync: simple = RMS volume + EMA smoothing; advanced = TTS viseme timeline mapped to vowels.
- VTube Studio API: WebSocket (default port 8001), plugin token required.
  - `InjectParameterDataRequest` (set / add) must be re-sent at least once per second, or VTS takes control back.
  - `HotkeyTriggerRequest` fires preset expressions/motions — the best fit for LLM tags.
- Auto-rigging: SAM layer segmentation → inpainting for occluded areas → align to a body-keypoint template → manual fixes in Cubism Editor. Existing tool: PSD2Live (generates Live2D models from PSD, supports AI Agent / MCP control). Open format alternative: Inochi2D.

### 2.3 Output examples

```
[happy] Welcome back! [nod] What do you want to talk about today?
```

```json
{"text": "Welcome back! What do you want to talk about today?", "expression": "happy", "motion": "nod"}
```

---

## 3. Memory system

### 3.1 Six problems → mitigations

| # | Problem | Mitigation |
| --- | --- | --- |
| P1 | Context cost, VRAM, time-to-first-token | Prompt/prefix caching; stable content first |
| P2 | Lost in the Middle | Rules at the start; short reminder right before the latest message |
| P3 | RAG timeline confusion, fragmentation | BM25 + vectors + reranker; attach dates, sort by time; periodic reflection; GraphRAG community summaries for global questions |
| P4 | Hallucinations written back; no updates | Write gate (D5), source + confidence, ADD/UPDATE/DELETE/NOOP (Mem0 paper), `valid_from/valid_to` (Zep/Graphiti bi-temporal model) |
| P5 | Emotional state lost between sessions | Save a state snapshot with each summary; load core state on reconnect |
| P6 | Summary drift | D4: rebuild summaries from raw logs |

Retrieval score: `score = α·similarity + β·recency + γ·importance`

### 3.2 Four tiers

| Tier | Contents | Implementation | Written | Update |
| --- | --- | --- | --- | --- |
| Short-term | Recent turns | Sliding window (by token budget) | Every turn | Evict when over budget |
| Mid-term | Per-session summaries | Background LLM summarization | Session end / idle | Rebuildable from raw logs |
| Long-term | Preferences, events, relationships | Vector + keyword, time/importance weighted | Background extraction each turn | ADD/UPDATE/DELETE/NOOP |
| Core state | Affection, mood, current expression, fixed persona | JSON / SQLite | Every turn | Overwrite |

### 3.3 Prompt order

1. Fixed persona and behavior rules
2. Tag list and output format
3. Mid-term summary
4. Retrieved long-term memories (with dates)
5. Core state
6. Short-term conversation
7. Latest message + short format reminder

### 3.4 Core state example

```json
{
  "affection": 62,
  "mood": "cheerful",
  "current_expression": "happy",
  "last_seen": "2026-12-01T22:30:00+08:00",
  "relationship_stage": "friend"
}
```

### 3.5 Memory record fields

```json
{
  "id": "m_000123",
  "content": "User doesn't eat seafood",
  "source": "user_said",
  "confidence": 0.9,
  "importance": 0.7,
  "created_at": "2026-11-20T21:03:00+08:00",
  "valid_from": "2026-11-20",
  "valid_to": null,
  "links": [{"type": "caused_by", "target": "m_000087"}]
}
```

`source` is one of `user_said` | `ai_said` | `ai_inferred`.

---

## 4. Data flow

```
User voice → ASR → Build prompt → LLM streaming output
              └─(parallel) Retrieve memories + read core state ─┘
LLM output splits three ways:
  ├─ Sentence-level TTS → mouth parameters
  ├─ Tag parsing (whitelist) → expression / motion
  └─ After reply, in background: extract facts → long-term memory; update core state; session end → summary
```

Core state works both ways: reading it sets the opening expression and tone; writing it records the last expression so the next session picks up seamlessly.

---

## 5. Decades-scale memory

| Problem | Type | Current approach | Maturity |
| --- | --- | --- | --- |
| Memory volume explosion | Engineering | Hierarchical index (year → month → event → raw), filter first, knowledge graph | Solved |
| Stale facts | Engineering | Temporal knowledge graph (Zep/Graphiti style) | Solved |
| Model / embedding turnover | Engineering | Raw text is canonical; re-embed in bulk | Solved, costly |
| Temporal reasoning | Engineering | Structured timestamps; compute in code | Solved |
| Forgetting | Cognitive | Forgetting curve (MemoryBank) | Partial |
| Compression loss | Cognitive | Keep raw text | Partial |
| Persona drift | Cognitive | Fixed core persona + periodic test prompts | Partial |
| Identity continuity | Open | — | Unsolved |
| Privacy / right to erasure / inheritance | Open | — | Unsolved |

Caveat: no system has actually run for decades; this table is extrapolation.

---

## 6. Six frontier research questions (open)

| # | Question | Core issue | Current approaches | Unsolved |
| --- | --- | --- | --- | --- |
| R1 | Cross-generational co-evolution of personality and relationship | Allow growth without becoming someone else | Separate fixed core traits from evolvable surface; model relationship stages | No definition separating growth from drift; drift toward sycophancy |
| R2 | Deep fusion of non-parametric and parametric memory | External store vs. weights | Periodic LoRA consolidation; ROME/MEMIT; Titans | Catastrophic forgetting; weights hard to erase; can't migrate across base models |
| R3 | Semantic crowding and retrieval SNR collapse | Thousands of near-identical memories | Structured filters; merge into event types; reranker | Merging loses detail; importance known only in hindsight |
| R4 | Broken multi-hop causal chains and temporal anchoring | Causes spread across years; relative time drifts | HippoRAG (knowledge graph + Personalized PageRank, single-step multi-hop); causal edges at write time; absolute timestamps | Causality often emerges later; extracted causes may be hallucinated |
| R5 | Model and vector-space generational turnover | Old vectors invalid; tone shifts | Rebuild; BCT; vector mapping | Whether to rewrite old summaries; is it still the same character |
| R6 | Hallucination fossilization and psychological baggage | Errors reinforced by repetition; negative accumulation | Source tagging; citation count never raises confidence; contradiction audits; persona-vector monitoring | Whether to let the character "let go" is an ethical question |

Grouping: R2, R5 mostly engineering; R3, R4 partially solvable; R1, R6 involve persona definition and ethics.

---

## 7. Glossary

| Term | Meaning |
| --- | --- |
| Deformer | Live2D deformer (Warp / Rotation) |
| TTFT | Time To First Token |
| Viseme | Visual phoneme; maps to mouth shape |
| Write gate | Rule deciding what may be stored as fact |
| Bitemporal / valid_from-to | Validity period of a fact |
| Reflection | Deriving higher-level conclusions from many memories |
| Source of truth | The canonical record (here: raw conversation logs) |

## 8. References (verified December 2026)

| Name | Used in | Link |
| --- | --- | --- |
| Liu et al. 2023, Lost in the Middle | P2 | https://arxiv.org/abs/2307.03172 |
| Park et al. 2023, Generative Agents | P3 scoring, reflection | https://arxiv.org/abs/2304.03442 |
| Zhong et al. 2024, MemoryBank (AAAI 2024) | §5 forgetting curve | https://arxiv.org/abs/2305.10250 |
| Gutiérrez et al. 2024, HippoRAG (NeurIPS 2024) | R4 multi-hop retrieval | https://arxiv.org/abs/2405.14831 |
| Edge et al. 2024, GraphRAG | P3 global summaries | https://arxiv.org/abs/2404.16130 |
| Meng et al. 2022, ROME | R2 knowledge editing | https://arxiv.org/abs/2202.05262 |
| Meng et al. 2022, MEMIT | R2 mass editing | https://arxiv.org/abs/2210.07229 |
| Behrouz et al. 2024, Titans (NeurIPS 2025) | R2 test-time memory | https://arxiv.org/abs/2501.00663 |
| Shen et al. 2020, Backward-Compatible Training (CVPR 2020) | R5 | https://arxiv.org/abs/2003.11942 |
| Chhikara et al. 2025, Mem0 | P4 memory updates | https://arxiv.org/abs/2504.19413 |
| Rasmussen et al. 2025, Zep / Graphiti | P4, §5 temporal KG | https://arxiv.org/abs/2501.13956 |
| Chen et al. 2025, Persona Vectors | R6 persona monitoring | https://arxiv.org/abs/2507.21509 |
| VTube Studio Public API | §2.2 | https://github.com/DenchiSoft/VTubeStudio |
| PSD2Live | §2.2 auto-rigging | https://github.com/tsunehimatoi/psd2live |
| Live2D Cubism SDK manual | §2 | https://docs.live2d.com/ |

Note: Mem0's open-source library switched in April 2026 to single-pass ADD-only extraction; the ADD/UPDATE/DELETE/NOOP flow described in its paper is no longer the default path. This document cites the design idea, not Mem0's current implementation.
