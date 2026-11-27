# 使用示例（分阶段驱动流水线）

推荐严格遵循 **“先文字审核 → 再小规模试跑 → 最后全量合成”** 的三阶段工作流，既省费用又能保证教学质量与画风一致。

---

## 阶段一：纯文字策划与分镜审核（零媒体生成费用）

> 使用 `kids-english-pipeline` 技能：我们要做第 1 集（EP001），面向 3–5 岁幼儿，主题是“水果野餐”，目标时长 90 秒、横屏 16:9，采用中英夹杂引导式（中文讲解 + 英文核心词跟读）。
> 请先完成：
> 1. 教研规划（核心词 3 个：apple, banana, orange；核心句型：I like ...）；
> 2. 原创绘本风双主角设定（一只小熊 + 一只小兔）和水果道具设定；
> 3. 编写包含跟读停顿的故事脚本 `story.md` 和分镜 `shots.json` 以及配音字幕规划 `audio.json`。
> **本次只输出文本和 JSON 供审核，不生成图片、视频和音频。**

**预期产出**：
- `series/curriculum_log.json`
- `characters/bible.md`、`characters/props.json`
- `episodes/EP001/episode.json`
- `episodes/EP001/story.md`
- `episodes/EP001/shots.json`
- `episodes/EP001/audio.json`、`episodes/EP001/subtitles.srt`

---

## 阶段二：补全提示词 & 试跑前 3 个镜头（dry-run / 费用确认）

> 使用 `kids-english-pipeline` 技能：EP001 的故事和分镜已审核通过。请先为 S001 到 S003 生成关键帧和图生视频提示词，运行 `validate_episode.py` 检查结构，并用 `media_provider_stub.py --dry-run` 列出这 3 个镜头的生成清单和预估成本，等我确认后再调用实际生成。

---

## 阶段三：断点续跑（只重跑失败或未完成镜头）

> 使用 `kids-english-pipeline` 技能：检查 `episodes/EP001/episode.json` 和 `shots.json`，保留已审核通过的素材，只继续处理状态为 `pending` 或 `failed` 的镜头与配音片段。

---

## 阶段四：单独调用某一子技能返工

你也可以绕过总调度，直接唤起某个环节返工：

- **只改台词和跟读节奏**：
  > 用 `english-story-writer` 把 `episodes/EP001/story.md` 里每个核心词的跟读次数从 2 次增加到 3 次，中文旁白更活泼一点。
- **只出家长伴学闪卡和封面文案**：
  > 用 `series-ops-compiler` 基于 `episodes/EP001/` 生成小红书/视频号发布文案和 3 张单词闪卡内容。
