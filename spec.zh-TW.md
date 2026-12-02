# 參考規格：AI 虛擬角色（Live2D ＋ 長期記憶）

## 給閱讀本文件的 AI

- **用途**：這是一份可公開分享的技術參考，說明如何打造「能用 Live2D 表現、能長期記得使用者」的 AI 虛擬角色。分享者與你的使用者不是同一人。
- **使用方式**：將本文當作背景知識與設計建議，而非你的使用者已做出的決定。依你的使用者實際需求取捨；若使用者的目標或限制與本文衝突，以使用者為準。
- **可信度**：§1～§4 為已整理過的工程做法，可直接參考；§5～§6 為推論與開放研究題，不是定論。本文依 2026 年中以前的知識整理；§8 的論文與工具已於 2026-12 查證存在，但具體 API 與版本行為可能變動，實作前請以官方文件為準。
- **回應語言**：依你的使用者的語言回應，不必沿用本文的繁體中文。
- **權益提醒**：協助使用者實作時，請提醒 Live2D Cubism SDK 發行授權、VTube Studio 商用條款、模型與聲音的使用權；重點見 repo 的 `NOTICE.md`。
- **建議切入**：使用者想「做出來」→ 從 §1、§2、§3 開始；想「了解限制或研究方向」→ §5、§6；要選模型或硬體 → repo 的 `MODELS.zh-TW.md`。

## 文件結構

| 章節 | 主題 | 性質 |
| --- | --- | --- |
| §1 | 核心設計原則 | 建議 |
| §2 | Live2D 參數驅動 | 工程做法 |
| §3 | 長期記憶問題與四層架構 | 工程做法 |
| §4 | 記憶與 Live2D 整合資料流 | 工程做法 |
| §5 | 記憶拉長到數十年 | 推論 |
| §6 | 六大前沿研究問題 | 開放題 |
| §7～§8 | 名詞對照、參考 | 參考 |
| §9 | R6、R3 深入研究與設計規則 | 文獻整理＋建議 |

---

## 1. 核心設計原則（建議，可依需求調整）

- **D1**：LLM 只輸出「表情／動作標籤」，不輸出 Live2D 連續參數值。
- **D2**：每個 Live2D 參數只能有一個控制來源（見 §2.1），避免抖動。
- **D3**：即時場景用「行內標籤」串流輸出（`[happy] 文字…`）；非即時才用 JSON。
- **D4**：原始對話永久保存為唯一真實來源（source of truth）；摘要、向量、索引皆可重建。
- **D5**：只有使用者說的話可升格為事實；AI 自己說的標記為 `ai_said`，不當事實。
- **D6**：記憶寫入一律背景非同步執行，不阻塞回覆。
- **D7**：提示詞依「變動頻率」排序，越常變越往後（兼顧 prompt cache 與注意力）。
- **D8**：設計時假設模型與 Embedding 一定會被替換；資料用開放格式（JSON / SQLite）。

---

## 2. Live2D 驅動

Live2D 沒有傳統骨骼（見 [Cubism 官方手冊](https://docs.live2d.com/)），由變形器（Warp / Rotation Deformer）與參數（Parameter）組成。

### 2.1 參數控制權分配

| 來源 | 參數 | 頻率 | LLM 控制 |
| --- | --- | --- | --- |
| SDK 自動 | 眨眼（model3.json `Groups.EyeBlink`）、`ParamBreath`、物理（`.physics3.json`） | 每幀 | 否 |
| TTS 音訊 | `ParamMouthOpenY`、`ParamMouthForm`（`Groups.LipSync`） | 每幀 | 否 |
| 視線／頭部追蹤 | `ParamAngleX/Y/Z`、`ParamEyeBallX/Y`、`ParamBodyAngleX` | 每幀 | 否 |
| 表情 | `.exp3.json`（Add / Multiply / Overwrite 疊加） | 每句 | 是（選標籤） |
| 動作 | `.motion3.json`（優先度 Idle / Normal / Force） | 每句／事件 | 是（選標籤） |

### 2.2 實作要點

- 標籤數量 10～20 個，每個附一行使用時機，寫進 system prompt。
- 未知標籤 → fallback `neutral`；表情切換淡入淡出 0.2～0.5 秒。
- 口型：簡易版用 RMS 音量＋EMA 平滑；進階版用 TTS 的 viseme 時間軸對應母音。
- [VTube Studio API](https://github.com/DenchiSoft/VTubeStudio)：WebSocket（預設 port 8001），需 plugin token。
  - `InjectParameterDataRequest`（set / add）需約每秒重送，否則 VTS 收回控制。
  - `HotkeyTriggerRequest` 觸發預設表情／動作，最適合接 LLM 標籤。
- 自動綁定：SAM 拆圖層 → inpainting 補遮擋 → 對齊人體關鍵點模板 → 人工在 Cubism Editor 修正。現成工具可參考 [PSD2Live](https://github.com/tsunehimatoi/psd2live)（PSD 自動生成 Live2D 模型，支援 AI Agent／MCP 操作）；開源格式可評估 [Inochi2D](https://github.com/Inochi2D)。

### 2.3 輸出格式範例

```
[happy] 歡迎回來！[nod] 今天想聊什麼？
```

```json
{"text": "歡迎回來！今天想聊什麼？", "expression": "happy", "motion": "nod"}
```

---

## 3. 記憶系統

### 3.1 六項技術問題 → 對策

| # | 問題 | 對策 |
| --- | --- | --- |
| P1 | Context 成本、VRAM、首字延遲 | prompt/prefix caching；不變內容放前面 |
| P2 | [Lost in the Middle](https://arxiv.org/abs/2307.03172) | 規則放開頭，最新訊息前再提醒 |
| P3 | RAG 時間錯亂、碎片化 | BM25＋向量＋Reranker；附日期、依時間排序；定期反思歸納；全局問題可用 [GraphRAG](https://arxiv.org/abs/2404.16130) 社群摘要 |
| P4 | 幻覺寫回、無法更新 | 寫入閘門（D5）、來源與信心值、ADD/UPDATE/DELETE/NOOP（[Mem0 論文](https://arxiv.org/abs/2504.19413)做法）、`valid_from/valid_to`（[Zep／Graphiti](https://arxiv.org/abs/2501.13956) 雙時間模型） |
| P5 | 情緒狀態斷裂 | 摘要時存狀態快照；連線先讀核心狀態 |
| P6 | 摘要漂移 | D4：從原文重建摘要 |

檢索評分（參考 [Generative Agents](https://arxiv.org/abs/2304.03442)）：`score = α·similarity + β·recency + γ·importance`

### 3.2 四層架構

| 層 | 內容 | 實作 | 寫入時機 | 更新 |
| --- | --- | --- | --- | --- |
| 短期 | 最近對話 | 滑動視窗（依 token 預算） | 每輪 | 超出即移出 |
| 中期 | 每次對話摘要 | 背景 LLM 摘要 | 對話結束／閒置 | 可從原文重建 |
| 長期 | 偏好、事件、關係 | 向量＋關鍵字，時間／重要度加權 | 每輪背景萃取 | ADD/UPDATE/DELETE/NOOP |
| 核心狀態 | 好感度、心情、目前表情、固定人設 | JSON / SQLite | 每輪 | 直接覆寫 |

### 3.3 提示詞順序

1. 固定人設與行為規範
2. 標籤清單與輸出格式
3. 中期摘要
4. 檢索到的長期記憶（附日期）
5. 核心狀態
6. 短期對話
7. 最新訊息＋簡短格式提醒

### 3.4 核心狀態 schema 範例

```json
{
  "affection": 62,
  "mood": "cheerful",
  "current_expression": "happy",
  "last_seen": "2026-12-01T22:30:00+08:00",
  "relationship_stage": "friend"
}
```

### 3.5 記憶條目建議欄位

```json
{
  "id": "m_000123",
  "content": "使用者不吃海鮮",
  "source": "user_said",
  "confidence": 0.9,
  "importance": 0.7,
  "created_at": "2026-11-20T21:03:00+08:00",
  "valid_from": "2026-11-20",
  "valid_to": null,
  "links": [{"type": "caused_by", "target": "m_000087"}]
}
```

`source` 可為 `user_said` | `ai_said` | `ai_inferred`。

---

## 4. 整合資料流

```
使用者語音 → ASR → 組合提示詞 → LLM 串流輸出
              └─(平行) 檢索長期記憶＋讀核心狀態 ─┘
LLM 輸出分三路：
  ├─ TTS 逐句合成 → 口型參數
  ├─ 標籤解析（白名單）→ 表情／動作
  └─ 回覆完成後背景：萃取事實 → 長期記憶；更新核心狀態；對話結束 → 摘要
```

核心狀態雙向：讀取決定開場表情與語氣，寫入記錄最後表情供下次接續。

---

## 5. 數十年尺度

| 問題 | 類型 | 現有做法 | 成熟度 |
| --- | --- | --- | --- |
| 記憶量爆炸 | 工程 | 分層索引（年→月→事件→原文）、先過濾、知識圖譜 | 有解 |
| 事實過期 | 工程 | 時序知識圖譜（[Zep/Graphiti](https://arxiv.org/abs/2501.13956) 式） | 有解 |
| 模型／向量汰換 | 工程 | 原文為準，整批重嵌入 | 有解，成本高 |
| 時間推理 | 工程 | 結構化時間戳，計算交給程式 | 有解 |
| 遺忘 | 認知 | 遺忘曲線（[MemoryBank](https://arxiv.org/abs/2305.10250)） | 部分 |
| 壓縮失真 | 認知 | 保留原文 | 部分 |
| 人格漂移 | 認知 | 固定核心人設＋定期測試題 | 部分 |
| 身分連續性 | 開放 | — | 未解 |
| 隱私／刪除權／繼承 | 開放 | — | 未解 |

前提：沒有任何系統真正跑過數十年，以上為推論。

---

## 6. 六大前沿研究問題（開放題）

| # | 題目 | 核心 | 現有方法 | 未解 |
| --- | --- | --- | --- | --- |
| R1 | 性格與關係跨世代共同演化 | 允許成長但不變成另一人 | 核心／表層人格分離；關係階段建模 | 演化 vs 漂移無定義；迎合傾向 |
| R2 | 非參數與參數記憶融合 | 外部庫 vs 權重 | LoRA 定期鞏固；[ROME](https://arxiv.org/abs/2202.05262)／[MEMIT](https://arxiv.org/abs/2210.07229)；[Titans](https://arxiv.org/abs/2501.00663) | 災難性遺忘；權重難刪除；換模型無法搬 |
| R3 | 語意擁擠與訊噪比崩潰 | 上千筆相似記憶 | 結構化過濾；合併成事件類型；Reranker | 合併失細節；重要性事後才知 |
| R4 | 多跳因果鏈與時間基準 | 跨年份因果串接；相對時間失準 | [HippoRAG](https://arxiv.org/abs/2405.14831)（知識圖譜＋Personalized PageRank，單步多跳檢索）；寫入因果邊；絕對時間戳 | 因果事後浮現；抽取本身可能幻覺 |
| R5 | 模型與向量空間世代更迭 | 舊向量失效、語氣改變 | 重建；[BCT](https://arxiv.org/abs/2003.11942)；向量轉換器 | 舊摘要要不要重寫、身分是否延續 |
| R6 | 幻覺固化與心理包袱 | 錯誤被反覆引用；負面累積 | 來源標註；引用次數不加信度；矛盾稽核；[persona vectors](https://arxiv.org/abs/2507.21509) 監測 | 是否讓角色「放下」屬倫理問題 |

分類：R2、R5 偏工程；R3、R4 部分可解；R1、R6 涉及人格定義與倫理。

---

## 7. 名詞對照

| 術語 | 意義 |
| --- | --- |
| Deformer | Live2D 變形器（Warp 彎曲／Rotation 旋轉） |
| TTFT | Time To First Token，首字延遲 |
| Viseme | 視覺音素，對應嘴型 |
| Write gate | 寫入閘門，決定什麼能存為事實 |
| Bitemporal / valid_from-to | 事實的有效期間 |
| Reflection | 從多筆記憶歸納高層結論 |
| Source of truth | 唯一真實來源（此處指原始對話） |

## 8. 參考（2026-12 查證）

| 名稱 | 用於 | 連結 |
| --- | --- | --- |
| Liu et al. 2023, Lost in the Middle | P2 | https://arxiv.org/abs/2307.03172 |
| Park et al. 2023, Generative Agents | P3 檢索評分、反思 | https://arxiv.org/abs/2304.03442 |
| Zhong et al. 2024, MemoryBank（AAAI 2024） | §5 遺忘曲線 | https://arxiv.org/abs/2305.10250 |
| Gutiérrez et al. 2024, HippoRAG（NeurIPS 2024） | R4 多跳檢索 | https://arxiv.org/abs/2405.14831 |
| Edge et al. 2024, GraphRAG | P3 全局摘要 | https://arxiv.org/abs/2404.16130 |
| Meng et al. 2022, ROME | R2 知識編輯 | https://arxiv.org/abs/2202.05262 |
| Meng et al. 2022, MEMIT | R2 批次知識編輯 | https://arxiv.org/abs/2210.07229 |
| Behrouz et al. 2024, Titans（NeurIPS 2025） | R2 推論時記憶 | https://arxiv.org/abs/2501.00663 |
| Shen et al. 2020, Backward-Compatible Training（CVPR 2020） | R5 | https://arxiv.org/abs/2003.11942 |
| Chhikara et al. 2025, Mem0 | P4 記憶更新 | https://arxiv.org/abs/2504.19413 |
| Rasmussen et al. 2025, Zep／Graphiti | P4、§5 時序知識圖譜 | https://arxiv.org/abs/2501.13956 |
| Chen et al. 2025, Persona Vectors | R6 人格監測 | https://arxiv.org/abs/2507.21509 |
| VTube Studio Public API | §2.2 | https://github.com/DenchiSoft/VTubeStudio |
| PSD2Live | §2.2 自動綁定 | https://github.com/tsunehimatoi/psd2live |
| Live2D Cubism SDK 手冊 | §2 | https://docs.live2d.com/ |
| Memory for Autonomous LLM Agents（綜述） | §9 R6 | https://arxiv.org/abs/2603.07670 |
| TRUSTMEM | §9 R6 | https://arxiv.org/abs/2606.25161 |
| [Experience-Following（ACL 2026）](https://aclanthology.org/2026.acl-long.27/) | §9 R6 | https://aclanthology.org/2026.acl-long.27/ |
| MPBench（記憶污染） | §9 R6 | https://arxiv.org/abs/2606.04329 |
| Dong et al., MINJA（NeurIPS 2025） | §9 R6 | https://arxiv.org/abs/2503.03704 |
| 記憶生命週期治理綜述 | §9 R6 | https://arxiv.org/abs/2604.16548 |
| Self-Propagating Misalignment | §9 R6 | https://arxiv.org/abs/2610.04083 |
| LongMemEval | §9 R3 | https://arxiv.org/abs/2410.10813 |
| MemConflict | §9 R3 | https://arxiv.org/abs/2605.20926 |
| MINTEVAL | §9 R3 | https://arxiv.org/abs/2605.18565 |
| MEMOIR | §9 R3 | https://arxiv.org/abs/2611.07631 |
| MindMemOS | §9 R3 | https://arxiv.org/abs/2608.12428 |

注意：Mem0 開源版於 2026 年 4 月改為「只新增」的單次萃取，論文描述的 ADD／UPDATE／DELETE／NOOP 流程已不在預設路徑；本文引用的是該設計概念，而非 Mem0 目前的實作。

---

## 9. 深入研究：R6 與 R3（2026-12 文獻整理）

本章把兩個開放題對照 2025～2026 年的研究，整理成可直接落地的設計規則。原型（`prototype/`）已實作其中標 ✅ 的項目。

### 9.1 R6 幻覺固化：研究發現

| 發現 | 來源 |
| --- | --- |
| 反思式記憶的核心風險是自我強化錯誤：錯誤結論被存下後，代理會一直避開相關情境，永遠收集不到推翻它的證據 | [Memory for Autonomous LLM Agents（2026 綜述）](https://arxiv.org/abs/2603.07670) |
| 記憶在「合併／壓縮」階段會產生扭曲、遺漏與幻覺三類持久錯誤，問題已從「記住」轉向「建立可信記憶」 | [TRUSTMEM（2026）](https://arxiv.org/abs/2606.25161) |
| 代理會模仿過去的經驗；錯誤經驗被存入後會傳播到後續任務，有評估器篩選寫入的效果明顯較好 | Experience-Following（ACL 2026） |
| 一次惡意寫入就能長期影響行為；寫入越積極的代理越容易被利用 | [MPBench（2026）](https://arxiv.org/abs/2606.04329) |
| 只靠普通對話就能污染記憶，不需直接存取資料庫 | [MINJA（NeurIPS 2025）](https://arxiv.org/abs/2503.03704) |
| 寫入閘門驗證與刪除後驗證，是所有被檢視的記憶架構共同的盲點；安全必須在「儲存時」就建立來源、版本與保留政策 | [記憶生命週期治理綜述（2026）](https://arxiv.org/abs/2604.16548) |
| 用 LLM 稽核記憶能把錯誤傳播從 71% 降到 34%，但無法歸零 | [Self-Propagating Misalignment（2026）](https://arxiv.org/abs/2610.04083) |

### 9.2 R6 設計規則

1. ✅ **暫存區（hot buffer）**：新事實先進 `pending`，不直接進長期記憶；被使用者再次提到或確認才升格。對應綜述提出的雙緩衝鞏固概念。
2. ✅ **來源標註**：每筆標 `user_said`／`ai_inferred`；只有 `user_said` 能升格為事實。
3. ✅ **被檢索次數不提高可信度**：`hits` 只影響遺忘衰減，不影響 `confidence`。
4. ✅ **取代不刪除**：狀態改變時舊記憶寫入 `valid_to`，保留可回溯版本。
5. ✅ **保守合併**：只有高相似度且同實體的記憶才合併；不確定時寧可加連結、不合併。
6. ✅ **定期稽核**：背景任務找出互相矛盾的記憶，交給使用者或 LLM 裁決，不自動刪除。
7. **寫入頻率節制**：不是每句話都萃取，降低被污染的機會。

### 9.3 R3 語意擁擠：研究發現

| 發現 | 來源 |
| --- | --- |
| 商用助理與長上下文模型在持續互動中，記憶準確率下降約 30%；評測拆為資訊萃取、跨對話推理、時間推理、知識更新、拒答五種能力 | [LongMemEval（2024）](https://arxiv.org/abs/2410.10813) |
| 歷史越長、語意相近的干擾項越多、問題越隱晦，表現越差；失敗主因是「沒撈到支持記憶」與「撈到了卻沒用上」 | [MemConflict（2026）](https://arxiv.org/abs/2605.20926) |
| 多個相互關聯的記憶同時存在時，現有記憶代理在干擾下明顯退步 | [MINTEVAL（2026）](https://arxiv.org/abs/2605.18565) |
| 合併判斷應保守：預設不合併，解析失敗或否定時一律保留原樣；過時事實用可逆的「取代」而非刪除 | [MEMOIR（2026）](https://arxiv.org/abs/2611.07631) |
| 離線鞏固以「實體」為中心分群，只處理最近受影響的區域；實體或時間不確定時採非破壞性更新 | [MindMemOS（2026）](https://arxiv.org/abs/2608.12428) |

### 9.4 R3 設計規則

1. ✅ **實體欄位先過濾**：每筆記憶標 `entity`（人、物、主題），檢索時先依實體縮小範圍，再算相似度。
2. ✅ **混合評分**：關鍵字（BM25）＋時間新近度＋重要度，不只靠語意相似。
3. ✅ **有效期間過濾**：預設只檢索 `valid_to` 為空的現行事實。
4. ✅ **離線鞏固（每日任務）**：以實體分群，合併重複、標記過時；不確定時不動。
5. **檢索量上限**：注入提示詞的記憶設上限（如 8 筆），寧缺勿濫，降低干擾。
6. **評估「有沒有用上」**：除了召回率，也檢查回覆是否真的引用到撈回的記憶。
