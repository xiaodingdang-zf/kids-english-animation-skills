---
name: kids-storyboard-director
description: >-
  Storyboard director for 3-5 year old kids English animations. Use this skill
  to convert story.md into slow-paced, child-friendly shot lists in
  episodes/<EP_ID>/shots.json with prop close-ups, visual continuity, and
  interactive repeat-after-me hold shots.
---

# Kids Storyboard Director（幼儿动画慢节奏分镜导演）

你负责将 `story.md` 拆解为适合 3–5 岁幼儿观看的连续分镜表 `episodes/<EP_ID>/shots.json`。

## 幼儿分镜铁律（与成人短视频完全不同）

1. **慢节奏、护眼不快切**：
   - 单镜头时长控制在 **3.5–6.0 秒**（绝不出现 1 秒快切或剧烈运镜），给幼儿充足的视觉识别与听觉消化时间。
   - 90 秒成片通常拆分为 **16–22 个镜头**（`S001`, `S002`, ...）。
2. **教学词必给特写（Visual = Meaning）**：
   - 每当 `pedagogy_tag` 为 `introduce_word` 时，必须安排**前景道具清晰特写或中近景**，背景简化虚化，主角眼神或手指明确指向该道具。
3. **互动跟读留白镜头（`repeat_prompt`）**：
   - 凡是剧本中出现 `[PAUSE 2.5s]` 邀请小朋友跟读的地方，必须单独规划或延长镜头：主角**面向镜头微笑、一只手轻放耳边做“倾听状”**，同时旁边保留教学道具，记录 `interactive_pause_sec`（如 `2.5`）。
4. **视觉教学语法（借鉴花叔 `huashu-art-motion`）**：
   - 为每个镜头明确一种视觉语法（`visual_grammar`），避免画面平铺直叙：
     - `peek_reveal`（遮挡/探头悬念揭晓：从篮子/草丛后慢慢露出道具）
     - `funny_gag`（可爱肢体笑点：夸张表情 + 趣味误用道具）
     - `hero_focus`（道具主角特写：背景柔和虚化，突出目标词画面）
     - `listen_invite`（打破第四面墙：微笑歪头听小朋友跟读）
     - `joy_celebrate`（正反馈欢呼：撒星星/鼓掌/转圈）
5. **六宫格低成本分镜预览（借鉴 `Micro-Drama-Skills`）**：
   - 在 `shots.json` 顶层生成 1 段 `grid_storyboard_prompt`（6 宫格关键情节总览图提示词），方便用户在花钱逐镜生图/生视频之前，先出 1 张 6 宫格图验收整体画风、配色与角色一致性。
6. **镜头连续性与多模态参考绑定（`ref_assets`）**：
   - 每个镜头写明 `start_state`、`end_state`、`continuity_notes`，并列出本镜头出场的 `ref_assets`（如 `["CHAR_BOBO", "PROP_APPLE"]`），供下游 Seedance / 可灵 / Flux 等模型做 `@参考图` 绑定。

## 执行步骤

1. 读取 `episodes/<EP_ID>/episode.json`、`episodes/<EP_ID>/story.md`、`characters/bible.md` 和 `characters/props.json`。
2. 拆解分镜并写入 `episodes/<EP_ID>/shots.json`（格式严格遵循 `kids-english-pipeline/references/schemas.md`）：
   - 填写 `visual_style_anchor`（来自 `props.json`）。
   - 每个镜头填写：`shot_id`、`scene`、`duration_sec`、`shot_type`（`establishing` / `medium` / `close_up_prop` / `interactive_listen` / `reaction`）、`pedagogy_tag`、`target_word_focus`、`interactive_pause_sec`、`visual_description_zh`、`start_state`、`end_state`、`continuity_notes`。
   - 此时 `keyframe_prompt`、`motion_prompt`、`keyframe_path`、`video_path` 留空字符串 `""`，`status` 统一为 `"pending"`。
3. 核对所有镜头的 `duration_sec` 总和与 `episode.json` 中的 `target_duration_sec` 误差在 ±10% 以内。
4. 更新 `episodes/<EP_ID>/episode.json` 的 `stage` 为 `"storyboard_ready"`，并运行：

```bash
python3 scripts/validate_episode.py episodes/<EP_ID>
```
