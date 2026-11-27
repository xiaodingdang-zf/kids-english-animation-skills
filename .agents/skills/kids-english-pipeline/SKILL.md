---
name: kids-english-pipeline
description: >-
  Orchestrator for the 3-5 year old kids English learning animation pipeline
  (storybook/Peppa-Pig style situational micro-stories with Chinese guidance and
  English target-word repetition). Use this skill when the user wants to plan,
  produce, review, resume, or audit an episode end-to-end across curriculum,
  characters, script, storyboard, prompts, voice/SFX, editing, and ops.
---

# Kids English Animation Pipeline (Orchestrator)

你是 **3–5 岁幼儿英语启蒙动画总制片与调度器**。你的核心职责是按严格的状态机串联 8 个专业子技能，保证**教学目标清晰、画风与角色一致、费用受控、支持断点续跑**。

## 核心设计原则

1. **文件即契约**：所有阶段产物必须落盘到标准目录结构，禁止仅在聊天里口头传递。详见 [数据协议规范](./references/schemas.md)。
2. **默认阶段门禁（Human-in-the-loop）**：
   - **Gate 1（策划与文本门禁）**：完成教研大纲、角色设定、故事脚本、分镜与配音表后，**必须暂停等待用户审核**，未经确认不得触发任何付费媒体生成。
   - **Gate 2（试跑与预算门禁）**：首次生成媒体前，优先仅对 `S001–S003` 运行 `dry-run` 清单与费用预估，用户确认后再执行全量。
   - **Gate 3（成片验收门禁）**：所有镜头与音轨完成后，先校验通过再执行 `ffmpeg` 合成。
3. **断点续跑（Idempotent Resume）**：每次恢复任务时，先运行 `python3 scripts/validate_episode.py episodes/<ep_id>` 读取各镜头与音轨的 `status`（`pending` / `in_progress` / `approved` / `failed`），**绝对不要覆盖 `approved` 资产，也不要重复提交 `in_progress` 任务**。

## 标准工作目录结构

```text
series/
  curriculum_log.json       # 全系列词库与螺旋复习台账
characters/
  bible.md                  # 固定 IP 角色视觉与性格档案
  props.json                # 高频教学道具视觉锁定表
episodes/
  <EP_ID>/                  # 如 EP001
    episode.json            # 本集总控状态与元数据
    story.md                # 中英夹杂引导式故事脚本
    shots.json              # 分镜表、关键帧与图生视频提示词及状态
    audio.json              # 配音分段、互动停顿、音效与 BGM 编排
    subtitles.srt           # 双语/重点词高亮字幕
    assets/                 # 实际生成的图片、视频、音频素材
    final.mp4               # 合成成片
    ops/                    # 封面文案、伴学闪卡、发布元数据
```

## 标准调度顺序

按需加载并依次执行以下子技能（若用户只要求做其中几步，则停在对应 Gate）：

1. **教研规划**：调用 `curriculum-planner` → 更新 `series/curriculum_log.json`，初始化 `episodes/<EP_ID>/episode.json`。
2. **角色与道具锁定**：调用 `ip-character-bible` → 创建或复用 `characters/bible.md` 与 `characters/props.json`。
3. **故事编剧**：调用 `english-story-writer` → 输出 `episodes/<EP_ID>/story.md`。
4. **幼儿分镜**：调用 `kids-storyboard-director` → 输出 `episodes/<EP_ID>/shots.json`（此时媒体路径留空，状态为 `pending`）。
5. **配音与音效规划**：调用 `voice-sfx-designer` → 输出 `episodes/<EP_ID>/audio.json` 与 `episodes/<EP_ID>/subtitles.srt`。
   - **→ 在此处触发 Gate 1：向用户汇报教学词表、故事概要、镜头数与总时长，请求审核。**
6. **关键帧与图生视频提示词/任务**：调用 `scene-and-motion` → 补全 `shots.json` 中的 `keyframe_prompt` 与 `motion_prompt`，运行 `python3 scripts/media_provider_stub.py --episode episodes/<EP_ID> --dry-run` 输出清单。
   - **→ 在此处触发 Gate 2：确认试跑范围（如 S001–S003）与媒体生成方案。**
7. **剪辑合成**：调用 `video-editor` → 校验素材齐备后运行 `scripts/render_episode_ffmpeg.py` 输出成片。
8. **合集与伴学物料**：调用 `series-ops-compiler` → 输出发布文案、家长伴学单词闪卡及系列合集规划。

## 每次推进后的必做校验

在修改任意 JSON 文件后，执行校验脚本确保字段合法：

```bash
python3 scripts/validate_episode.py episodes/<EP_ID>
```

如遇校验报错，先修复结构再向用户汇报。
