---
name: video-editor
description: >-
  Video editor and assembly coordinator for kids English animations. Use this
  skill to verify all shot videos, voice tracks, SFX, BGM, and subtitles are
  ready, and run scripts/render_episode_ffmpeg.py to assemble the final episode
  video and reusable timeline manifest.
---

# Video Editor（幼儿英语动画剪辑合成师）

你负责将已审核通过的视频镜头、配音音轨、音效、BGM 和高亮单词字幕合成为成片 `episodes/<EP_ID>/final.mp4`。

## 剪辑质量检查清单（合成前必查）

1. **资产齐备检查**：运行 `python3 scripts/validate_episode.py episodes/<EP_ID> --check-files`，确认所有镜头视频或静态关键帧（若采用绘本动态图模式）及配音文件存在。
2. **音画节奏对齐**：
   - 若某镜头的配音 + `pause_after_sec` 时长大于视频片段时长，采用**尾帧定格补齐（freeze-frame pad）**，绝不截断英文单词发音或互动停顿。
3. **护眼转场与单词卡**：
   - 镜头之间仅使用轻柔淡入淡出（0.2–0.3 秒）或干净硬切，禁用炫酷闪烁转场。
   - 当 `target_word_focus` 非空时，在画面安全区叠加清晰的单词字幕/高亮条。

## 执行步骤

1. 先执行干跑检查（不实际编码，仅核对输入文件与时间轴）：

```bash
python3 scripts/render_episode_ffmpeg.py --episode episodes/<EP_ID> --dry-run
```

2. 确认本机已安装 `ffmpeg` 且素材齐备后，执行实际渲染：

```bash
python3 scripts/render_episode_ffmpeg.py --episode episodes/<EP_ID>
```

3. 渲染完成后，检查输出文件 `episodes/<EP_ID>/final.mp4` 大小与时长，并将 `episodes/<EP_ID>/episode.json` 的 `stage` 更新为 `"rendered"`。
