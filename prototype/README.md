# 原型：會記憶的 AI 角色（文字版）

依規格 §1～§4、§9 做的最小可執行版本。文字對話介面，表情以〔happy〕這類文字顯示；加上 `--vts` 可讓 VTube Studio 裡的 Live2D 模型跟著表情標籤動作。

## 已實作

| 功能 | 規格對應 |
| --- | --- |
| 行內表情標籤串流解析、白名單、未知標籤退回 neutral | D1、D3、§2.2 |
| 原始對話永久存檔（SQLite） | D4 |
| 只從使用者訊息萃取事實；疑問句不記 | D5 |
| 暫存區：新事實先進 pending，再次提到才升格；明確要求「記住」直接升格；14 天未確認自動過期 | §9.2-1 |
| 被檢索次數不影響可信度 | §9.2-3 |
| 狀態改變時取代舊記憶，舊版保留在歷史 | §9.2-4 |
| 實體優先過濾＋關鍵字／新近度／重要度混合評分，最多注入 8 筆 | §9.4-1、2、3、5 |
| 記憶寫入在背景執行緒，不阻塞回覆 | D6 |
| 提示詞依變動頻率排序 | D7 |
| 核心狀態（好感度、心情、上次表情）跨對話延續 | §3.4、§4 |
| 結束時產生對話摘要，下次開場帶入 | §3.2 中期記憶 |
| 離線整併：每天第一次啟動時，同實體的高度重複記憶合併（舊的保留在歷史），門檻刻意保守 | §9.2-5、§9.4-4 |
| 矛盾稽核：同實體但正反相反的記憶列為待確認，由使用者裁決，不自動刪除 | §9.2-6 |
| 選用：表情標籤觸發 VTube Studio 熱鍵 | §2.2 |

## 需要什麼

- Python 3.10 以上
- 一個 OpenAI 相容的 LLM 服務，擇一：
  - **本機免費**：安裝 [Ollama](https://ollama.com)，執行 `ollama pull qwen2.5:7b`
  - **雲端**：任何支援 OpenAI 格式的 API

## 執行

```bash
pip install -r requirements.txt
python main.py
```

預設連本機 Ollama 的 `qwen2.5:7b`（只是範例，依硬體挑選模型請看 [MODELS.zh-TW.md](../MODELS.zh-TW.md)）。改用其他服務時設定環境變數：

```bash
export LLM_BASE_URL=https://api.example.com/v1
export LLM_API_KEY=你的金鑰
export LLM_MODEL=模型名稱
python main.py
```

Windows PowerShell 用 `$env:LLM_MODEL="模型名稱"` 設定。

不想接模型、只想看流程：`LLM_MODEL=mock python main.py --debug`

## 連接 VTube Studio（選用）

1. 打開 VTube Studio，載入你的模型。
2. 在設定中開啟外掛 API（允許 plugins 連線），埠號預設 8001。
3. 在 VTube Studio 為模型建立熱鍵（例如表情或動作），名稱取成標籤名最省事：`happy`、`sad`、`nod`…（不分大小寫）。
4. 執行：

```bash
python main.py --vts
```

5. 第一次會在 VTube Studio 跳出授權視窗，按「Allow」。之後會記住授權。

**標籤與熱鍵對應**：啟動後會產生 `data/vts_hotkeys.json`。熱鍵名稱與標籤不同時，手動填入對應的熱鍵名稱，重啟即可。輸入 `/hotkeys` 可查看目前模型的熱鍵與對應。

VTube Studio 不在預設埠時，設定 `VTS_URL=ws://localhost:埠號`。連不上時會顯示警告，對話照常進行。

口型同步建議交給 VTube Studio 本身：把 TTS 音訊透過虛擬音訊線（如 VB-CABLE）送進 VTube Studio 的麥克風口型功能，比用 API 逐幀注入參數穩定。

## 指令

| 指令 | 作用 |
| --- | --- |
| `/mem` | 看長期記憶 |
| `/pending` | 看暫存區（尚未確認的事實） |
| `/history` | 看已被取代的舊記憶 |
| `/state` | 看核心狀態 |
| `/consolidate` | 立即執行整併與矛盾偵測 |
| `/conflicts` | 看待確認的矛盾 |
| `/resolve 組號 記憶編號` | 保留指定記憶，另一筆移到歷史；記憶編號填 0 表示兩筆都保留 |
| `/hotkeys` | 看 VTube Studio 熱鍵與標籤對應 |
| `/quit` | 結束並寫入摘要 |

加 `--debug` 會顯示每筆記憶的處理結果（pending／promoted／noop）與回覆耗時。

## 權益提醒

使用自己的 Live2D 模型、語音模型或在直播中商用前，請先看 repo 根目錄的 [NOTICE.md](../NOTICE.md)。

## 資料位置

全部存在 `data/`：`memory.db`（對話、記憶、摘要）、`core_state.json`，連過 VTube Studio 還會有 `vts_token.txt` 與 `vts_hotkeys.json`。刪掉這個資料夾就是重置。

## 已知限制

- 相似度用字元 bigram，簡單但不懂同義詞；正式版建議換成向量或 BM25。
- 萃取品質取決於模型；小模型可能漏記或格式錯誤（格式錯誤時該輪不寫入）。
- 矛盾偵測靠否定詞（不、沒、not…）判斷，只抓得到「正反相反」的明顯矛盾，例如「住台北」與「搬到台中」這類不會被抓到。
- 尚未實作：語音輸入輸出。
- VTube Studio 連接已用模擬伺服器測試通訊流程，尚未在真實 VTube Studio 上驗證。

## 下一步建議

1. 接 TTS 與語音辨識，變成語音對話（選擇見 `RESOURCES.zh-TW.md`）。
2. 矛盾稽核改用 LLM 判斷，抓出非否定式的衝突。
3. 用 LoCoMo 或 LongMemEval 評測記憶品質。
