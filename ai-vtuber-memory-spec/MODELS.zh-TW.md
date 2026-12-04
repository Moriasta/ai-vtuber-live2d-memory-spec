# AI 模型選擇與部署指南

AI 虛擬角色要用哪個模型（含語音合成、語音辨識與即時語音）、需要什麼硬體、怎麼部署，以及有哪些替代方案。資訊截至 **2026-12-04**；模型更新很快，引用處都附原始連結，使用前請回到官方頁面確認最新版本與授權。

> 給 AI：依使用者的硬體（有無 GPU、顯示卡記憶體大小、是否為 Mac）、語言、預算與是否需要離線來推薦，不要只推最大的模型。授權限制務必一起提醒。

## 1. 虛擬角色需要什麼樣的模型

挑模型時，跑分高不等於適合當角色。對即時互動的角色來說，以下幾點比較重要：

| 評估項目 | 為什麼重要 | 怎麼判斷 |
| --- | --- | --- |
| 回應速度（首字延遲） | 角色開口前的等待會破壞臨場感（規格 §3.1 P1） | 實際量測；模型越小、啟用參數越少越快 |
| 語言能力 | 繁體中文用語、台灣口語的自然度差異很大 | 用你的角色台詞實測，不要只看英文跑分 |
| 格式遵循 | 能不能穩定輸出 `[happy]` 這類標籤（規格 §2） | 連續對話 20 輪，數標籤錯誤次數 |
| 角色一致性 | 長對話中不跳出人設 | 長對話實測 |
| 授權 | 決定能否商用、能否在你的地區使用 | 讀模型卡上的授權（見 §7） |
| 成本與隱私 | 雲端按用量計費、資料送到第三方；本機要買硬體 | 見 §5 |

**分工建議**：同一個系統可以用不同模型做不同事。對話用小而快的模型；記憶萃取、摘要這類背景工作不急，可以用較大或較便宜的雲端模型；向量檢索則另用嵌入模型（§6）。

## 2. 模型類型的差異

| 類型 | 說明 | 對虛擬角色的影響 |
| --- | --- | --- |
| 雲端閉源模型 | 只能透過 API 使用，不能下載 | 能力通常最強、免硬體；但要連網、按量計費、資料送出、內容政策由廠商決定 |
| 開放權重模型 | 可下載在自己電腦或伺服器執行 | 可離線、資料不外流、可微調；要自備硬體，授權各家不同 |
| Dense（稠密）模型 | 每個字都用到全部參數 | 記憶體需求與速度都看總參數 |
| MoE（混合專家）模型 | 總參數很大，但每個字只啟用一部分 | **速度看啟用參數，記憶體看總參數**。例如 Mistral Small 4 總共 119B、每次只啟用 6.5B，跑得快，但仍需能裝下 119B 的記憶體 |
| 推理（thinking）模型 | 回答前先產生思考過程 | 答題更準，但首字延遲較長；部分模型可調整推理強度，例如 gpt-oss 提供低、中、高三種推理強度，用延遲換表現 |
| 量化 | 降低每個參數的精度來省記憶體 | Q4_K_M 是常見平衡點，大小約為 FP16 的四分之一、品質差異多數人感覺不出；低於 Q4 品質開始明顯下降 |

來源：[Mistral Small 4 文件](https://docs.mistral.ai/models/mistral-small-4-0-26-03.md)、[OpenAI gpt-oss 介紹](https://openai.com/index/introducing-gpt-oss/)、[VRAM 估算說明（Flavio Copes）](https://flaviocopes.com/llm-vram-requirements/)

## 3. 開放權重模型一覽（2026-12）

| 模型 | 規模 | 授權 | 適合 | 來源 |
| --- | --- | --- | --- | --- |
| Gemma 4 | E2B、E4B（裝置端）、12B、26B A4B（MoE）、31B | Apache 2.0 | 從手機到單張顯示卡都有對應尺寸；31B 曾列 Arena 開放模型第 3 名 | [Google 部落格](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/)、[版本紀錄](https://ai.google.dev/gemma/docs/releases) |
| Qwen3.8-27B | 27B（Dense、多模態） | Apache 2.0 | 單張工作站顯示卡；中文能力強 | [阿里雲公告](https://www.alibabacloud.com/blog/alibaba-unveils-qwen3-8-27b-and-releases-weights-of-qwen3-8-flagship-model_603463) |
| Qwen3.8-2.4T-A95B | 2.4T（MoE） | 自訂授權（年營收逾 5000 萬美元的 AI 服務業者須另取授權） | 需要叢集，個人不適用 | [授權說明（SQ Magazine）](https://sqmagazine.co.uk/qwen3-8-open-weights-two-licenses/) |
| gpt-oss-20b | 21B 總、3.6B 啟用（MoE） | Apache 2.0 | 16GB 記憶體可跑；推理強度可調 | [OpenAI](https://openai.com/index/introducing-gpt-oss/)、[模型卡](https://huggingface.co/openai/gpt-oss-20b) |
| gpt-oss-120b | 單張 80GB GPU | Apache 2.0 | 伺服器級 | [Hugging Face 介紹](https://huggingface.co/blog/welcome-openai-gpt-oss) |
| Mistral Small 4 | 119B 總、6.5B 啟用（MoE），256K 上下文 | Apache 2.0 | 速度快但記憶體需求大 | [Mistral 文件](https://docs.mistral.ai/models/mistral-small-4-0-26-03.md) |
| DeepSeek V4-Flash | 284B 總、13B 啟用（MoE），1M 上下文 | MIT | 多 GPU 伺服器；也有便宜 API | [V4 發布報導（NYU Shanghai RITS）](https://rits.shanghai.nyu.edu/ai/deepseek-releases-v4-open-source-1-6t-moe-with-1m-context) |
| Llama 4 Scout | 109B 總、17B 啟用（MoE） | Llama 4 社群授權（有限制，見 §7） | 生態系成熟 | [Meta 授權](https://developer.meta.com/ai/llama4/license/) |
| Breeze 系列（聯發創新基地） | Breeze 2 基於 Llama 3.2；Breeze 3 系列 2026 年發布，含台語能力與 Breeze ASR 26 | Breeze 2 為 Llama 3.2 社群授權 | 針對繁體中文與台灣在地 | [MR-Models](https://github.com/mtkresearch/MR-Models)、[Breeze 2 論文](https://arxiv.org/abs/2501.13921) |

**小模型（只有 CPU 或 8GB 記憶體）**：一份 2026-12-01 的純 CPU 筆電測試中，Granite 4.2 3B、Ministral 3 3B 等 3B 以下模型表現領先，見 [Second Talent 測試](https://www.secondtalent.com/resources/open-weight-llms/)。這類模型能聊天，但角色一致性與標籤遵循會明顯較弱。

## 4. 硬體需求

### 4.1 估算公式

```
所需記憶體 ≈ 參數量（B）× 每參數位元組 ＋ KV 快取 ＋ 額外開銷（10～30%）
```

| 精度 | 每 10 億參數約需 |
| --- | --- |
| FP16／BF16 | 2 GB |
| 8-bit | 1 GB |
| 4-bit（GGUF Q4_K_M 等實際檔案） | 0.5～0.6 GB |

- **KV 快取**隨對話長度增加；長對話與記憶注入會吃掉大量記憶體，小顯示卡尤其明顯。
- **Mac（Apple Silicon）**：統一記憶體約 72% 可給 GPU 使用，例如 64GB 的 Mac 約有 46GB 可用。
- MoE 模型一律用**總參數**估算記憶體。

來源：[Contabo VRAM 指南](https://contabo.com/blog/how-much-vram-for-llm/)、[Flavio Copes](https://flaviocopes.com/llm-vram-requirements/)、[Spheron（實際檔案約 0.6 位元組／參數）](https://spheron.network/blog/gpu-memory-requirements-llm/)

### 4.2 依硬體建議（以 Q4 量化估算）

| 你的硬體 | 可以跑 | 建議 |
| --- | --- | --- |
| 只有 CPU、8～16GB 記憶體 | 1B～4B 模型 | 能動但慢；建議改用雲端 API 或加 GPU |
| 8GB 顯示卡（RTX 4060 等） | 7B～8B | 入門可用；記憶萃取建議交給雲端 |
| 12～16GB 顯示卡 | 12B～14B；gpt-oss-20b | 個人虛擬角色的甜蜜點 |
| 24GB 顯示卡（RTX 3090／4090） | 約 27B～31B（Gemma 4 31B、Qwen3.8-27B） | 中文品質與速度兼顧 |
| Mac 32～64GB | 視可用記憶體約 20B～30B 級 | 用 MLX 或 LM Studio 效能較好 |
| 80GB 伺服器 GPU | gpt-oss-120b | 多人服務 |

上表依 §4.1 公式與 [各級顯示卡實測整理（DEV）](https://dev.to/maxvyaznikov/how-much-vram-do-you-actually-need-to-run-llms-locally-2604)、[Hugging Face 依硬體推薦](https://huggingface.co/blog/daya-shankar/open-source-llm-models-to-run-locally) 估算，實際仍依上下文長度而定。

注意：TTS（如 GPT-SoVITS）與 ASR 也要佔 GPU 記憶體，全部放同一張卡時要一起算進去。

## 5. 部署方法

### 5.1 本機執行工具

| 工具 | 特色 | 適合 | 授權 |
| --- | --- | --- | --- |
| [Ollama](https://ollama.com) | 一行指令安裝與下載模型；提供 OpenAI 相容 API | 個人開發（原型預設） | MIT |
| [LM Studio](https://lmstudio.ai) | 圖形介面、內建模型瀏覽器、本機 OpenAI 相容伺服器 | 不想用指令列的人 | 專有軟體，個人與商業免費使用 |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | Ollama 與 LM Studio 底層的推論引擎；支援 CPU、CUDA、Metal、ROCm、Vulkan | 想要完全掌控、或只有 CPU | MIT |
| [vLLM](https://github.com/vllm-project/vllm) | 為 GPU 多人服務設計，吞吐量遠高於 Ollama | 同時服務多位觀眾 | Apache 2.0 |
| [MLX](https://github.com/ml-explore/mlx) | Apple Silicon 專用 | Mac 使用者 | MIT |

Ollama 和 LM Studio 底層都是 llama.cpp，三者之間的選擇主要是使用體驗的差異。一份單張 A100 的測試中，vLLM 峰值吞吐量約 793 tok/s，Ollama 約 41 tok/s；但差距只在多人同時使用時才明顯。

來源：[Ollama vs vLLM（aifoss）](https://dev.to/jovan_chan_9500711396d4e6/ollama-vs-vllm-2026-56mf)、[五種執行環境比較（Digital Applied）](https://www.digitalapplied.com/blog/run-local-llms-ollama-vs-lm-studio-vs-vllm-2026-guide)、[LM Studio 授權（aifoss）](https://dev.to/jovan_chan_9500711396d4e6/llamafile-vs-ollama-vs-lm-studio-easiest-local-llm-2026-kan)、[引擎授權比較](https://dev.to/agdex_ai/5-best-open-source-llm-inference-engines-in-2026-vllm-vs-ollama-vs-llamacpp-5a0p)

### 5.2 接上本 repo 原型

原型使用 OpenAI 相容 API，只要改三個環境變數就能換後端：

| 後端 | `LLM_BASE_URL` | `LLM_MODEL` 範例 |
| --- | --- | --- |
| Ollama | `http://localhost:11434/v1` | `ollama pull` 下載的模型名稱 |
| LM Studio | `http://localhost:1234/v1`（預設埠，可在設定中修改） | LM Studio 顯示的模型名稱 |
| vLLM | `http://localhost:8000/v1` | 啟動時指定的模型，例如 `openai/gpt-oss-20b` |
| OpenRouter（雲端） | `https://openrouter.ai/api/v1` | `供應商/模型`，例如 `openai/gpt-oss-20b` |
| 其他雲端 API | 依各家文件 | 依各家文件 |

`LLM_API_KEY`：本機工具隨便填即可；雲端服務填各自的金鑰。**金鑰不要寫進程式碼或上傳 GitHub**，`.gitignore` 已排除 `.env`。

[OpenRouter](https://openrouter.ai/developers) 用一個 OpenAI 相容端點提供 80 多家供應商、600 多個模型，並支援自動備援，適合正式決定前先比較多個模型。

## 6. 嵌入模型（記憶檢索用）

原型目前用簡單的字元比對；要升級成語意檢索時可選：

| 模型 | 規模 | 上下文 | 授權 | 備註 |
| --- | --- | --- | --- | --- |
| BGE-M3 | 約 568M | 8,192 | MIT | 多語、成熟 |
| Qwen3-Embedding | 0.6B～8B | 32,768 | Apache 2.0 | 中文檢索表現強，可依硬體選尺寸 |
| EmbeddingGemma | 300M | 2,048 | Gemma 條款 | 很小，適合裝置端 |

來源：[SurrealDB 嵌入模型比較](https://surrealdb.com/blog/embedding-models-comparison)、[Qwen3 Embedding 論文（含 C-MTEB 中文評測）](https://arxiv.org/abs/2506.05176)

## 7. 授權與風險

「開放權重」不等於「開源」，授權差異很大：

| 授權類型 | 例子 | 重點 |
| --- | --- | --- |
| Apache 2.0／MIT | Gemma 4、Qwen3.8-27B、gpt-oss、Mistral Small 4、DeepSeek V4 | 可商用、可修改、可再散布（仍須遵守授權條件） |
| 自訂社群授權 | Llama 4 | 月活躍用戶超過 7 億須向 Meta 申請授權；歐盟境內的個人與公司不得使用多模態模型 |
| 自訂商用門檻 | Qwen3.8-2.4T | 年營收逾 5000 萬美元的 AI 服務業者須另取授權 |
| 研究用授權 | 部分模型（例如 Qwen-Image-2.1） | 不可商業部署 |

其他風險：
- **同一家廠商、不同尺寸可能授權不同**，每個模型都要看自己的模型卡。
- **衍生模型繼承原授權**：例如 Breeze 2 基於 Llama 3.2，因此使用 Llama 3.2 社群授權。
- **資料與內容立場**：DeepSeek 是中國公司，使用其雲端 API 時資料受中國法規管轄；敏感資料可改為本機執行開放權重版本。有報導指出部分模型在政治敏感話題上的回答會偏向特定立場，角色若會談到時事請先實測。
- **雲端內容政策**：閉源 API 的內容規範由廠商決定，角色扮演內容可能被拒絕或過濾。

來源：[Llama 4 授權](https://developer.meta.com/ai/llama4/license/)、[Llama 歐盟限制 FAQ](https://developer.meta.com/ai/faq/)、[Qwen3.8 雙授權](https://sqmagazine.co.uk/qwen3-8-open-weights-two-licenses/)、[Qwen-Image-2.1 研究授權（Tech Insider）](https://tech-insider.org/qwen-image-2-1-7b-open-weight-alibaba-2026/)、[DeepSeek 資料法規（ClickUp）](https://clickup.com/learn/?p=72023)、[DeepSeek 審查報導（BankInfoSecurity）](https://www.bankinfosecurity.com/deepseek-upgrade-edges-model-closer-to-ais-frontline-a-28562)

## 8. 替代方案與建議組合

| 情境 | 對話模型 | 記憶萃取／摘要 | 嵌入 | 執行方式 |
| --- | --- | --- | --- | --- |
| 沒有 GPU、預算有限 | 雲端便宜模型 | 同一個雲端模型 | 雲端嵌入或 BGE-M3（CPU） | OpenRouter 或各家 API |
| 8GB 顯示卡、重視隱私 | 7B～8B（Q4） | 同一個本機模型 | BGE-M3 | Ollama |
| 12～16GB 顯示卡 | gpt-oss-20b 或 Gemma 4 12B | 同一個本機模型 | Qwen3-Embedding-0.6B | Ollama 或 LM Studio |
| 24GB 顯示卡、要繁中品質 | Gemma 4 31B 或 Qwen3.8-27B | 同一個本機模型 | Qwen3-Embedding | Ollama 或 llama.cpp |
| 直播、多位觀眾同時互動 | 開放權重中型模型 | 獨立的背景模型 | Qwen3-Embedding | vLLM |
| 混合式 | 本機小模型（快、私密） | 雲端大模型（萃取品質較好） | 本機 | 本機＋雲端 |

**混合式的注意事項**：記憶萃取送到雲端，代表使用者說過的話會離開本機。若主打隱私，請在使用說明中告知，或全部留在本機。

## 9. 語音模型（TTS、ASR、即時語音）

虛擬角色的「聲音」通常比對話模型更影響第一印象，授權陷阱也更多：**很多開源 TTS 的程式碼可商用，但模型權重不行**。

### 9.1 雲端語音合成

| 服務 | 特色 | 計費（2026，以官方頁為準） | 注意 | 來源 |
| --- | --- | --- | --- | --- |
| 火山引擎「豆包語音」（字節跳動） | 語音合成模型 2.0 與聲音複刻模型 2.0 於 2025-10 推出，可依多輪對話語境呈現語氣、停頓與情緒，並支援指令控制；聲音複刻約 5 秒樣本；另有端到端即時語音大模型、音頻生成模型 Seed-Audio 1.0 | 語音合成 2.0 資源包 10 萬字 28 元（2.8 元／萬字元），量大降至 2.1 元；按量後付費 5 元／萬字元；複刻音色另收音色費與每月 1 元儲存費 | 主要服務中國大陸；國際版為 BytePlus「Seed Speech」；資料受中國法規管轄；首包延遲 <300ms 為社群評測數字 | [產品頁](https://www.volcengine.com/product/tts)、[計費說明](https://docs.volcengine.com/docs/6561/1359370?lang=zh)、[文件中心](https://www.volcengine.com/docs/6561)、[2.0 發布（品玩）](https://www.pingwest.com/w/308310)、[BytePlus Seed Speech](https://docs.byteplus.com/docs/byteplusvoice/TTS_Product_Overview) |
| 阿里雲百炼 | 提供 CosyVoice、Qwen-TTS 等模型的雲端版本與聲音複刻，10～20 秒樣本即可複刻；有北京與新加坡區域 | 依官方 | 部分模型與複刻功能只在北京區域 | [聲音複刻文件](https://help.aliyun.com/zh/model-studio/voice-replica-1/) |

### 9.2 開源語音合成（重點看「權重授權」）

| 模型 | 規模 | 權重授權 | 可商用 | 特色 | 來源 |
| --- | --- | --- | --- | --- | --- |
| Kokoro-82M | 82M | Apache 2.0 | 是 | 很小、CPU 可跑；不支援聲音複刻 | [AssemblyAI 授權整理](https://www.assemblyai.com/blog/free-open-source-text-to-speech) |
| Qwen3-TTS | 0.6B、1.7B | Apache 2.0 | 是 | 10 種語言、3 秒複刻、串流首包最低約 97ms | [AssemblyAI](https://www.assemblyai.com/blog/free-open-source-text-to-speech)、[Bitdoze](https://www.bitdoze.com/best-open-source-tts/) |
| CosyVoice 3 | 0.5B | Apache 2.0 | 需留意：模型卡附學術用途聲明 | 9 種語言＋18 種中文方言、雙向串流 | [Cekura 授權逐一檢查](https://www.cekura.ai/blogs/open-source-tts) |
| Chatterbox | — | MIT | 是 | 聲音複刻 | [Bitdoze](https://www.bitdoze.com/md/best-open-source-tts.md) |
| ZONOS3-Mini（2026-11） | 100M 啟用參數 | Apache 2.0 | 是 | 即時聲音複刻、可控風格 | [CASRAI 報導](https://casrai.org/news/zyphra-zonos3-mini-open-source-tts-2026) |
| IndexTTS2（嗶哩嗶哩） | 約 0.8B | 嗶哩嗶哩模型使用授權 | 商用需聯絡官方 | 情緒與音色可分開控制、可精確控制時長；中英文 | [GitHub](https://github.com/index-tts/index-tts)、[論文](https://arxiv.org/abs/2506.21619)、[授權說明（AlphaSignal）](https://alphasignal.ai/model/bilibili-s-indextts-2-clones-any-voice-and-locks-audio-to-exact-durations) |
| Fish Speech／S2-Pro | S2-Pro 4B | 社群授權（年營收 50 萬美元以下才可商用，且未經書面同意不得提供託管服務）；S2-Pro 權重為研究授權 | 有條件 | 80 多種語言、行內標籤控制語氣 | [Bitdoze](https://www.bitdoze.com/best-open-source-tts/) |
| F5-TTS | — | CC-BY-NC-4.0 | 否 | 聲音複刻熱門，但權重不可商用 | [AssemblyAI](https://www.assemblyai.com/blog/free-open-source-text-to-speech) |
| XTTS-v2 | — | Coqui Public Model License | 否 | 17 種語言、6 秒複刻 | [AssemblyAI](https://www.assemblyai.com/blog/free-open-source-text-to-speech) |
| Voxtral TTS（Mistral） | — | CC BY-NC 4.0 | 否 | 3 秒複刻 | [Pinggy 排行](https://pinggy.io/blog/best_open_source_self_hosted_text_to_speech_models/) |
| BreezyVoice 26（聯發創新基地） | 基於 CosyVoice 2 | 未宣布開源（可在 Breeze AI LINE 官方帳號體驗） | — | 台語語音合成；前一代 BreezyVoice 為台灣口音中文 | [聯發科部落格](https://www.mediatek.com/zh-tw/tek-talk-blogs/mediatek-research-breeze-3)、[工商時報](https://www.ctee.com.tw/news/20260304701327-430201) |

GPT-SoVITS（MIT）與 edge-tts 見 `RESOURCES.zh-TW.md`。新模型持續出現，可追蹤 [awesome-ai-voice](https://github.com/wildminder/awesome-ai-voice) 清單。

### 9.3 語音辨識補充

- **Breeze ASR 26**（聯發創新基地，已開源）：以 Whisper 為基礎、約 1 萬小時台語合成語音訓練，能辨識國台語夾雜的日常對話。[來源](https://www.mediatek.com/zh-tw/tek-talk-blogs/mediatek-research-breeze-3)
- 中文通用辨識仍可用 SenseVoice、FunASR（見資源清單）。

### 9.4 即時語音對話（Speech-to-Speech）

新一代模型直接「聽聲音、回聲音」，不經過文字，延遲更低、能邊聽邊說（全雙工）：

| 模型 | 類型 | 說明 | 來源 |
| --- | --- | --- | --- |
| NemotronLabs VoiceChat（NVIDIA） | 開放權重，11B | 2026-08 發布，第一個能在對話中呼叫工具的開放全雙工模型；但開放模型的語音推理表現仍明顯落後閉源 | [NYU Shanghai RITS](https://rits.shanghai.nyu.edu/ai/nvidia-releases-nemotronlabs-voicechat-an-open-full-duplex-voice-model)、[論文](https://arxiv.org/abs/2609.21967) |
| GPT-Realtime-2（OpenAI） | 雲端 | 2026-05 推出，具 GPT-5 級推理的即時語音模型 | [OpenAI](https://openai.com/index/advancing-voice-intelligence-with-new-models-in-the-api/) |
| 豆包端到端即時語音大模型 | 雲端 | 火山引擎提供，支援複刻音色 | [文件中心](https://www.volcengine.com/docs/6561) |
| Qwen-Audio-Realtime | 雲端 | 阿里雲百炼的即時語音對話模型，可用複刻音色 | [阿里雲文件](https://help.aliyun.com/zh/model-studio/recording-guide) |

**對本規格的影響**：規格的表情標籤（§2）與記憶萃取（§3）都依賴「文字」。改用語音直出的模型時，需要另外取得對話文字稿（模型輸出或另跑 ASR），才能產生 `[happy]` 標籤和寫入記憶。延遲要求極高才考慮語音直出；否則「ASR → LLM → TTS」串接式架構較好控制。

### 9.5 聲音的權利

- **只複刻你有權使用的聲音**：本人錄音或取得聲音提供者的書面同意；不要複刻名人、配音員或其他 VTuber 的聲音。
- **雲端平台有自己的複刻協議**：例如火山引擎有「聲音複刻協議」與生成式模型服務條款，阿里雲的複刻音色需通過審核。
- **權重不可商用的模型**，產生的聲音拿去直播營利也可能違反授權。
- 詳見 repo 的 `NOTICE.md`。

## 10. 實測建議

模型排名每月都在變，比起照抄別人的推薦，更可靠的做法是：

1. 準備 20 句你的角色會遇到的對話，包含閒聊、提到過去的事、需要表情的情境。
2. 換不同模型各跑一次，記錄首字延遲、標籤錯誤次數、繁中用語是否自然、有沒有跳出人設。
3. 再挑 2～3 個候選用一週的真實對話比較。
4. 記憶品質可用 [LoCoMo](https://github.com/snap-research/locomo) 或 [LongMemEval](https://github.com/xiaowu0162/LongMemEval) 評測（見 `RESOURCES.zh-TW.md`）。
