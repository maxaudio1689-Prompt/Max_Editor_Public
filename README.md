# Max Editor

Max Editor 提供三個本機字幕工具：整理送入文稿匹配的文字、保留時間碼並恢復字幕排版，以及套用人工確認的時間點。首版聚焦 SRT，不包含自動辨識、影音素材、影片上傳或剪輯軟體自動化。

**先看：[Premiere、剪映、iZotope RX 與聲音處理手冊](docs/TOOLS_AND_AUDIO.md)。** 這些工具需另外安裝；本倉庫不附商用軟體或外掛。

## 試跑範例

在倉庫根目錄執行。此候選版用 Python 3.12 驗證；核心指令只用 Python 標準函式庫，無須帳號、API 金鑰或上傳素材。Windows 若沒有 `python` 指令，可改用 `py -3`。

```sh
mkdir out
python -X utf8 tools/subtitle_audit.py compact examples/source.txt out/compacted.txt --limit 25
python -X utf8 tools/subtitle_audit.py restore-spacing examples/compacted.srt examples/source.txt out/restored.srt
python -X utf8 tools/subtitle_audit.py retime out/restored.srt examples/edits.json out/reviewed.srt
```

範例第二段原本從 2.500 秒開始。恢復排版後會讀到「請確認 HDMI ARC 的設定。」，套用範例修正後才改從 2.700 秒開始。這些都是人工編寫的測試資料，沒有附帶影片或音訊。請為每一步使用新的輸出檔名，保留原稿與剪輯軟體匯出的 SRT。

- [從人聲到完片的工作流程](docs/WORKFLOW.md)
- [字幕操作與驗收](docs/SUBTITLE_QA.md)

## 測試

`python -m unittest discover -s tests -v`

## 授權

本公開版採 [MIT 授權](LICENSE)。
