# 權益聲明與第三方資訊 / Notice

> 本文件不是法律意見。授權條款會變動，商業使用前請直接閱讀各權利人的最新條款，必要時諮詢專業人士。
> This is not legal advice. Terms change; read each rights holder's current terms before commercial use.

## 1. 本專案的授權

| 內容 | 授權 |
| --- | --- |
| 文件（`spec.*.md`、`RESOURCES.*.md`、`README.md`、本文件） | [CC BY 4.0](LICENSE) |
| 程式碼（`prototype/`） | [MIT](prototype/LICENSE) |

轉載或改編文件時，請標註出處並附上本 repo 連結：`https://github.com/Moriasta/ai-vtuber-live2d-memory-spec`

## 2. 內容來源與引用原則

- **只引用、不轉載**：規格中提到的論文、專案與文件，都是作者自己的轉述與摘要，沒有複製原文段落；每處引用都附上原始連結，完整清單見 `spec.*.md` §8。
- **數字以原始來源為準**：引用的數據（例如準確率、速度）都標明出處，可能隨論文改版更新，請回到原文確認。
- **AI 協作**：本專案內容是和 AI 助理（Claude，Anthropic）協作整理，作者負責審閱與發布，未經同儕審查。

## 3. 第三方軟體（原型的相依套件）

原型**沒有**內含任何第三方原始碼；以下套件需由使用者自行安裝，各自依其授權使用。

| 套件 | 用途 | 授權 | 連結 |
| --- | --- | --- | --- |
| openai（openai-python） | 呼叫 OpenAI 相容 API | Apache-2.0 | https://github.com/openai/openai-python |
| websockets | 連線 VTube Studio API（選用） | BSD-3-Clause | https://github.com/python-websockets/websockets |

## 4. 商標

- **Live2D** 與 **Cubism** 是 Live2D Inc. 的商標。使用 Live2D 標誌或商標須遵守官方規範：https://www.live2d.jp/en/brand/
- **VTube Studio** 是 DenchiSoft 的產品。本專案與 VTube Studio 和 DenchiSoft 沒有官方關係，也未獲其背書。
- 其他提到的產品名稱屬於各自權利人，僅用於說明用途。
- 本專案與上述任何公司**沒有合作或授權關係**。

## 5. 使用前須注意的第三方條款

本 repo 只提供規格與原型，**不包含** Live2D 模型、Cubism SDK 或 VTube Studio。你自行取得並使用它們時，須遵守各自的條款：

### Live2D Cubism SDK
- 開發與試用階段不需簽約，但下載 SDK 時須同意 Live2D Proprietary Software License 與 Live2D Open Software License。
- **正式發布**使用 Cubism SDK 的內容時，須簽訂 SDK 發行授權（出版許可協議）並付費，且至少要在發布前一個月完成。直近會計年度營收達 1000 萬日圓以上的事業須簽約。
- 頭像系統等「可擴充應用程式」另有特別審查與授權。
- 只要在使用條款範圍內，Live2D 原則上不限制 AI 頭像、聊天介面等使用 AI 技術的內容。
- 來源：[SDK 發行授權](https://www.live2d.com/en/sdk/license/)、[需要簽約的情況（FAQ）](https://help.live2d.com/en/?p=2558)、[AI 相關使用（FAQ）](https://help.live2d.com/en/other/other_33/)

### Live2D 官方範例模型（如 Hiyori）
- 一般使用者與小型事業可免費使用，但須同意 Free Material License Agreement 與範例資料使用條款；部分角色不得修改設計。
- 來源：[範例資料使用條款](https://www.live2d.com/en/learn/sample/model-terms/)

### VTube Studio
- 個人商業使用（Superchat、YouTube 營利等）須購買至少一個付費版本或付費 DLC。
- 開發外掛應使用官方 Public API；DenchiSoft 允許自由散布和販售外掛。
- 公司使用須另購公司授權。
- 來源：[VTube Studio EULA](https://denchisoft.com/wp-content/uploads/2024/04/denchisoft_eula_vts_2024_04_15.pdf)、[Public API](https://github.com/DenchiSoft/VTubeStudio)

### 其他模型與服務
- `RESOURCES.*.md` 列出的 TTS、ASR、LLM 等各有授權，部分模型權重的授權與程式碼不同；edge-tts 使用的是微軟線上服務的非官方介面，商業使用前請評估風險或改用官方服務。
- 使用語音複製（如 GPT-SoVITS）時，只能使用你**有權使用**的聲音樣本，並遵守當地法律。
- 許多開源 TTS 的程式碼可商用、**模型權重卻不可商用**（例如 F5-TTS、XTTS-v2），比較表見 `MODELS.zh-TW.md` §9.2。
- 雲端語音服務各有條款，例如火山引擎的「聲音複刻協議」與生成式模型服務專用條款（[文件中心](https://www.volcengine.com/docs/6561/79824)），阿里雲的複刻音色須經審核（[說明](https://help.aliyun.com/zh/ims/user-guide/create-custom-timbre-based-on-the-refined-cosyvoice)）。
- 使用的 Live2D 模型若非自製，須遵守模型作者的授權（商用、改作、直播等範圍）。

## 6. 使用者資料

原型會把對話與記憶存在本機 `data/` 資料夾。若提供給他人使用，請告知對方會儲存哪些內容，並提供刪除方式；`.gitignore` 已排除 `data/`，避免誤傳到 GitHub。
