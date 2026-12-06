# 剪輯工具操作：從原始人聲到 Premiere 輸出

建議順序：**保留原音 → RX 修復對白 → 逐字稿 → 剪映對齊 → Premiere 同步、剪輯和混音 → 驗收。** 本倉庫只含離線字幕程式與合成範例。Premiere Pro、剪映、iZotope RX、AI Studio 與 FFmpeg 是外部工具，請各自安裝或登入；沒有附商用軟體、外掛、內部預設或實際影片素材。

| 工具 | 怎麼操作 | 產物 |
| --- | --- | --- |
| iZotope RX | 開啟完整的獨立人聲 WAV，保留未處理副本。先在短段試聽 Dialogue Isolate；有明顯齒音再用 De-ess。按需要修正 EQ、壓縮，並做響度控制。用相同音量比較原音和處理版，再輸出整軌。 | 48 kHz／24-bit PCM WAV 對白素材，保留同一零點和長度 |
| FFmpeg／FFprobe | 需要從相機檔抽音時，先用 FFprobe 確認哪個音訊串流真的是人聲，再抽取；可另做單聲道 FLAC 提供轉錄。不要把不同聲道無條件混成單聲道。 | 原聲副本、轉錄用副本 |
| Google AI Studio／本機語音辨識 | 用同一整軌處理後素材產出繁中逐字稿。保留原始轉錄；品牌、型號、數字、漏字和聽不清的位置回聽修正。未經授權的錄音不送雲端，可改用本機辨識。 | 人工校對的 UTF-8 逐字稿 |
| 剪映 | 匯入同一整軌 WAV，音軌從 00:00 開始。在支援的版本用「文本 → 智能文本 → 文稿匹配」，貼入每段一行的逐字稿，開始匹配，匯出 SRT。選單與字數限制以使用中的版本為準。 | 原聲時間基準 SRT |
| 本倉庫 Python 工具 | [依 README 合成範例](../README.md)依序試跑 `compact`（整理稿件）、`restore-spacing`（保留時間碼、還原空格）、`retime`（依人工確認的 JSON 修時間碼）。三個指令不做語音辨識或自動對齊。 | 可檢查的文字稿及修訂 SRT |
| Premiere Pro | 匯入影片與完整 WAV，把相機參考聲和獨立人聲分軌。選取並執行「同步（Synchronize）→ 音訊（Audio）」，指定有清楚說話的參考聲道。抽查頭、中、尾的嘴型，再靜音參考聲。剪去片頭後，按實際素材入點和序列入點換算字幕，再匯入；多段跳剪、變速不能整批平移。 | 可編輯序列、剪後 SRT、審片輸出 |

## 聲音怎麼分軌與驗收

1. **人聲先單獨處理。** 麥士既有工作流依序使用工作增益、Dialogue Isolate、EQ、De-ess、壓縮、最終響度控制。這是已記錄的處理順序，不是每支麥克風都該套相同參數；先聽有沒有水聲、齒音變鈍、尾字被吃掉或呼吸突然變大。
2. **人聲、配樂、音效分軌。** 先把人聲調清楚，再加入配樂和音效。Premiere 的 Essential Sound 可把音樂設定為 Music、人聲設定為 Dialogue，對音樂使用 Ducking；也可手動放音量關鍵幀。逐段回聽，別讓音樂在每個換氣點突然浮起。
3. **成片再量一次。** 對白 WAV 與最終混音不是同一個交付。檢查峰值與整片響度，目標按發布平台與專案決定；沒有單一固定值適合所有影片。片頭、片中、片尾及跳剪點至少各查一次，再用手機喇叭和耳機聽字幕是否對口、音樂有沒有遮住字。輸出前留原音、修復 WAV、剪後 SRT 與可編輯 Premiere 工程。
4. **不要為轉錄裁掉靜音。** 轉錄副本可以降取樣、減少聲道，但應保留零點與全長；若刪了片頭、換了錄音或改了播放速度，就回到實際音訊重新對齊字幕。

外部文件：[Premiere 時間軸同步](https://helpx.adobe.com/premiere/desktop/add-audio-effects/basic-audio-editing/synchronize-clips-in-the-timeline-panel.html)、[Premiere 音樂閃避](https://helpx.adobe.com/premiere/desktop/add-audio-effects/adjust-volume-and-levels/automatically-duck-audio.html)、[iZotope RX 功能與版本](https://www.izotope.com/pages/rx-compare)。本文整理已記錄的流程，未重新執行商用軟體的完整剪輯驗收。
