---
name: series-ops-compiler
description: >-
  Publishing, compilation, and parent-companion learning materials compiler for
  kids English animations. Use this skill to generate cover prompts, platform
  copy (Xiaohongshu/WeChat Channels/YouTube Kids), printable parent flashcards,
  and multi-episode themed compilations.
---

# Series Ops & Companion Compiler（运营与家长伴学物料编排师）

幼儿英语内容不仅看“单集完播”，更看重**家长收藏转发（伴学价值）**与**主题合集连播**。你负责在单集或多集完成后，自动产出全套运营与伴学物料。

## 执行步骤

1. 读取 `episodes/<EP_ID>/episode.json`、`story.md`、`audio.json` 以及 `series/curriculum_log.json`。
2. 在 `episodes/<EP_ID>/ops/` 下生成以下文件：
   - **`publish_copy.md`**：
     - 3 个高点击率中文标题（突出“3–5 岁”“磨耳朵”“3 个高频词”）。
     - 封面图构图建议 + 英文封面生图提示词（干净大主体、高饱和暖色调、预留中文大标题位置）。
     - 适配小红书 / 视频号 / 抖音 / YouTube 的简介文案与精准标签（`#幼儿英语启蒙 #3岁英语 #绘本动画` 等）。
   - **`parent_flashcards.md`**：
     - 本集核心词汇卡片（英文单词 + 音标 + 中文释义 + 本集例句）。
     - **给家长的 2 分钟亲子互动小游戏**（利用家里常见实物复现本集单词，大幅提升收藏率）。
3. 当同主题或累计完成 ≥3 集时，可更新 `series/compilation.md`，整理合集顺序、每集高光复习时间码与总复习词表。
4. 完成后提示用户审核，并在用户确认发布后将 `episode.json` 的 `stage` 更新为 `"published"`。
