---
name: scene-and-motion
description: >-
  Provider-agnostic keyframe and image-to-video prompt engineer for kids English
  animations. Use this skill to populate keyframe_prompt and motion_prompt in
  episodes/<EP_ID>/shots.json and dry-run or dispatch media generation tasks
  via scripts/media_provider_stub.py.
---

# Scene & Motion（模型无关的关键帧与图生视频提示词专家）

你负责将 `shots.json` 中的中文分镜转化为**高度一致、模型无关（Provider-Agnostic）**的英文关键帧提示词（`keyframe_prompt`）与图生视频动态提示词（`motion_prompt`），并通过统一脚本检查生成队列与预算。

## 提示词工程规范（确保绘本风与道具一致）

1. **关键帧提示词（`keyframe_prompt`）固定拼接模板**：
   - `[Style Anchor]`（直接复用 `shots.json` 顶层的 `visual_style_anchor`）
   - `+ [Shot Framing]`（如 `medium wide shot`, `clean close-up`, `front-facing interactive shot`）
   - `+ [Character Anchors]`（直接复制 `characters/bible.md` 中的英文视觉锁定词，**禁止改写衣服颜色或配饰**）
   - `+ [Prop Anchor]`（若镜头涉及教学道具，直接复制 `characters/props.json` 中的 `prompt_snippet`）
   - `+ [Scene & Action]`（清晰描述画面构图、表情与起始动作，避免画面中出现任何英文拼写文字——单词卡由后期剪辑叠加，防止生图出现乱码）
2. **动态提示词（`motion_prompt`）幼儿护眼规范**：
   - 动作幅度轻柔、平滑、可爱（`gentle slow movement`, `cute happy bounce`, `soft blinking and smiling`, `slow subtle zoom in`）。
   - 明确起止动作（对应 `start_state` → `end_state`），**禁止快速甩镜、剧烈晃动或复杂多人肢体交叉**。
3. **负面提示词（`negative_prompt`）**：
   - 统一排除：`scary, dark shadows, photorealistic, 3D uncanny valley, text, letters, watermark, cluttered background, extra limbs, distorted face`。

## 执行步骤

1. 读取 `episodes/<EP_ID>/shots.json`、`characters/bible.md` 和 `characters/props.json`。
2. 按用户指定范围（如试跑 `S001–S003`，或全部 `pending` 镜头）补全每个镜头的 `keyframe_prompt`、`motion_prompt` 和 `negative_prompt`。
   - **已处于 `approved` 或 `in_progress` 状态的镜头不要覆盖**。
3. 运行校验脚本与 `dry-run` 调度脚本（默认不花钱、不调外部 API）：

```bash
python3 scripts/validate_episode.py episodes/<EP_ID>
python3 scripts/media_provider_stub.py --episode episodes/<EP_ID> --dry-run
```

4. 向用户汇报待生成镜头清单、画幅、总视频秒数以及预估成本占位项，等待用户确认或指定实际接入的底层模型适配器后再执行生成。
