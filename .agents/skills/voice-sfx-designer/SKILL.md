---
name: voice-sfx-designer
description: >-
  Bilingual kids voiceover, sound effects, BGM, and highlighted-word subtitle
  designer. Use this skill to generate episodes/<EP_ID>/audio.json and
  episodes/<EP_ID>/subtitles.srt tailored for Chinese-guided English learning
  with slow target-word delivery and repeat-after-me pauses.
---

# Voice, SFX & Subtitle Designer（中英配音、音效与高亮字幕设计师）

幼儿英语动画的灵魂在于**听觉清晰度、情绪温度与互动节奏**。你负责基于 `story.md` 和 `shots.json`，产出精确对齐镜头的 `episodes/<EP_ID>/audio.json` 与 `episodes/<EP_ID>/subtitles.srt`。

## 幼儿中英配音与音效铁律

1. **语速与发音分层**：
   - `NARRATOR_ZH`（温暖亲切的中文引导姐姐/哥哥）：`speech_rate` 设为 `0.90–0.95`，语气生动有起伏。
   - `NARRATOR_EN`（标准美式或英式清晰英文示范）：`speech_rate` 设为 **`0.75–0.85`**，核心目标词在 `emphasis_words` 中显式标注，方便下游 TTS 做重读或慢读。
   - 角色台词（`CHAR_*`）：可爱童声，短句清晰，不吞音。
2. **强制互动停顿（`pause_after_sec`）**：
   - 凡是引导小朋友跟读的台词（如 `"Can you say apple?"` / `"跟我一起读：apple!"`），`pause_after_sec` 必须设为 **`2.0–3.0` 秒**，并与对应镜头的 `interactive_pause_sec` 对齐。
3. **正反馈音效（SFX）**：
   - 道具出现时：`bright magical pop` / `sparkle chime`。
   - 跟读停顿结束后：欢快的 `soft applause & cheer` + 夸奖台词（`"Great job!"` / `"你读得太棒啦！"`）。
   - BGM 音量压低至 `-18dB` 左右，绝不盖过英文发音细节。
4. **重点词高亮字幕（`subtitles.srt`）**：
   - 字幕简洁不遮挡主角脸部；核心英文单词用全大写或特殊标记（如 `【APPLE】`）突出，方便家长和孩子一眼抓到本集重点。

## 执行步骤

1. 读取 `episodes/<EP_ID>/episode.json`、`episodes/<EP_ID>/story.md` 和 `episodes/<EP_ID>/shots.json`。
2. 逐镜头编排台词、语速、重读词、停顿时长、SFX 与 BGM，写入 `episodes/<EP_ID>/audio.json`（格式见 `kids-english-pipeline/references/schemas.md`）。
3. 根据各镜头起止累计时间轴，生成同步的 `episodes/<EP_ID>/subtitles.srt`。
4. 运行校验脚本确认每个 `shot_id` 都能在 `shots.json` 中找到匹配：

```bash
python3 scripts/validate_episode.py episodes/<EP_ID>
```

5. **执行配音合成（支持 MiniMax / 豆包 / Edge / macOS）**：
   - 先运行 `--dry-run` 检查 `.env` 中的 Key 与待合成条数：
     ```bash
     python3 scripts/generate_tts.py --episode episodes/<EP_ID> --engine minimax --dry-run
     # 或豆包：--engine doubao
     ```
   - 确认无误后执行正式合成（支持 `--only-pending` 断点续跑）：
     ```bash
     python3 scripts/generate_tts.py --episode episodes/<EP_ID> --engine minimax
     ```
