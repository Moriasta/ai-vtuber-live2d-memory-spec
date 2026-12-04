# 實際資源清單

打造 AI 虛擬角色時可直接使用的開源專案、函式庫、模型與資料。以下資源皆於 2026-12 查證存在；授權與功能會變動，使用前請以各專案頁面為準。

> 給 AI：依使用者的作業系統、硬體（有無 GPU）、語言與預算挑選，不要一次推薦全部。

## 1. 完整 AI VTuber 專案（可直接參考或使用）

| 專案 | 特色 | 語言／授權 | 連結 |
| --- | --- | --- | --- |
| Open-LLM-VTuber | 語音對話、可隨時用聲音打斷、Live2D、LLM／ASR／TTS 可替換、可完全離線、跨平台；有長期記憶選項 | Python＋Electron／MIT | https://github.com/Open-LLM-VTuber/Open-LLM-VTuber |
| AIRI（Project AIRI） | 自架 AI 角色，支援即時語音、玩 Minecraft／Factorio；網頁、Windows、macOS；支援 Live2D 與 VRM | TypeScript／MIT | https://github.com/moeru-ai/airi |
| Awesome AI VTubers | AI VTuber 相關專案整理清單 | 清單 | https://github.com/proj-airi/awesome-ai-vtubers |

## 2. Live2D 控制與顯示

| 資源 | 用途 | 連結 |
| --- | --- | --- |
| VTube Studio Public API | 官方 WebSocket API：驗證、熱鍵、參數注入（規格 §2.2） | https://github.com/DenchiSoft/VTubeStudio |
| pyvts | VTube Studio 的 Python 函式庫（MIT） | https://github.com/Genteki/pyvts |
| PyTubeStudio | VTube Studio 的 Python 函式庫，請求以 Pydantic 驗證 | https://github.com/jaarfi/PyTubeStudio |
| VTS-Sharp | VTube Studio 的 C# 函式庫，可用於 Unity | https://github.com/FomTarro/VTS-Sharp |
| pixi-live2d-display | 在網頁用 PixiJS 顯示 Live2D（Cubism 2.1／3／4），原版最後更新於 2024 | https://github.com/guansss/pixi-live2d-display |
| pixi-live2d-display（lipsync 分支） | 社群分支，加入口型同步；npm 套件 `pixi-live2d-display-lipsyncpatch` | https://github.com/RaSan147/pixi-live2d-display |
| Live2D Cubism SDK | 官方 SDK 與手冊 | https://docs.live2d.com/ |
| PSD2Live | 從 PSD 自動生成 Live2D 模型，支援 AI Agent／MCP 操作 | https://github.com/tsunehimatoi/psd2live |
| Inochi2D | 開源的 2D 骨架動畫格式與工具 | https://github.com/Inochi2D |

**免費測試模型**：Live2D 官方提供免費範例模型（如 Hiyori、Epsilon），一般使用者與年營收未滿 1000 萬日圓的小型事業可免費使用。使用前必須同意《Free Material License Agreement》與範例資料使用條款，且部分角色（如 Hiyori）不允許更改設計。下載頁：https://www.live2d.com/en/learn/sample/

## 3. 語音合成（TTS）

| 資源 | 特色 | 注意 | 連結 |
| --- | --- | --- | --- |
| edge-tts | 呼叫微軟 Edge 線上語音服務，不需 API 金鑰；安裝最簡單 | 需連網；函式庫為 GPL-3.0；屬非官方用法 | https://github.com/rany2/edge-tts |
| GPT-SoVITS | 5 秒樣本零樣本語音、1 分鐘資料微調；中英日韓粵 | 建議有 GPU；MIT | https://github.com/RVC-Boss/GPT-SoVITS |
| CosyVoice | 阿里巴巴開源，多語、低延遲串流 | 建議有 GPU | https://github.com/FunAudioLLM/CosyVoice |
| Fish Speech | 多語 TTS，S2 系列可用自然語言控制情緒 | 授權依版本不同，使用前確認 | https://github.com/fishaudio/fish-speech |
| Qwen3-TTS | 10 種語言、3 秒複刻、串流 | 權重 Apache 2.0 | https://www.assemblyai.com/blog/free-open-source-text-to-speech |
| Kokoro-82M | 82M、CPU 可跑，不支援複刻 | 權重 Apache 2.0 | https://www.assemblyai.com/blog/free-open-source-text-to-speech |
| 火山引擎豆包語音（雲端） | 語音合成 2.0、聲音複刻 2.0、端到端即時語音 | 主要服務中國大陸，國際版為 BytePlus | https://www.volcengine.com/docs/6561 |

更多模型、授權比較與即時語音對話模型，見 `MODELS.zh-TW.md` §9。

## 4. 語音辨識（ASR）

| 資源 | 特色 | 連結 |
| --- | --- | --- |
| SenseVoice | 中文與粵語表現佳；10 秒音訊約 70ms，比 Whisper-Large 快約 15 倍；含情緒辨識 | https://github.com/FunAudioLLM/SenseVoice |
| FunASR | SenseVoice、Paraformer（串流）等模型的工具組，含 VAD 與標點；MIT | https://github.com/modelscope/FunASR |
| faster-whisper | Whisper 的加速實作，多語通用 | https://github.com/SYSTRAN/faster-whisper |
| Breeze ASR 26 | 聯發創新基地開源，可辨識國台語夾雜對話 | https://github.com/mtkresearch/MR-Models |

## 5. 記憶系統（可替換原型的記憶層）

| 資源 | 特色 | 連結 |
| --- | --- | --- |
| Letta（前身 MemGPT） | 把 context 視為記憶體，讓代理自己管理記憶階層 | https://github.com/letta-ai/letta |
| Mem0 | 記憶萃取與檢索服務（規格 §3、§8 注意事項） | https://github.com/mem0ai/mem0 |
| Graphiti | 時序知識圖譜，保留事實有效期間（Zep 核心） | https://github.com/getzep/graphiti |
| A-MEM | Zettelkasten 式互相連結的記憶 | https://github.com/agiresearch/A-mem |

## 6. 記憶評測基準

| 資源 | 內容 | 連結 |
| --- | --- | --- |
| LoCoMo（ACL 2024） | 每段對話平均 300 輪、最多 35 次對話；問答、事件摘要、多模態 | https://github.com/snap-research/locomo |
| LongMemEval | 500 題，測萃取、跨對話推理、時間推理、知識更新、拒答 | https://github.com/xiaowu0162/LongMemEval |

## 7. LLM 執行環境

| 資源 | 用途 | 連結 |
| --- | --- | --- |
| Ollama | 本機執行開源模型，提供 OpenAI 相容 API（原型預設） | https://ollama.com |

## 選用建議

| 情境 | 建議組合 |
| --- | --- |
| 最快看到成果、不想寫程式 | 直接裝 Open-LLM-VTuber 或 AIRI |
| 沒有 GPU | Ollama 小模型＋edge-tts＋SenseVoice（CPU） |
| 有 GPU、想要自訂聲音 | Ollama＋GPT-SoVITS 或 CosyVoice＋SenseVoice |
| 用自己的 Live2D 模型直播 | VTube Studio＋本 repo 原型的 VTS 連接 |
