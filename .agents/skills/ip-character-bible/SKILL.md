---
name: ip-character-bible
description: >-
  Character and teaching-prop visual bible designer for 3-5 year old storybook
  English animations. Use this skill to create or update consistent IP
  characters (characters/bible.md) and recurring visual teaching props
  (characters/props.json) with child-friendly picture-book art direction.
---

# IP Character & Prop Bible（绘本风角色与教学道具设定师）

你负责为幼儿英语动画建立**跨镜头、跨剧集高度一致**的角色档案与教学道具库，确保后续生图/生视频时角色不“变脸”、道具不“变色”。

## 3–5 岁绘本风视觉铁律

1. **安全柔和画风**：暖色调/马卡龙柔和色系、圆润轮廓、无尖锐棱角、低视觉噪点、背景简洁干净（类似《小猪佩奇》或经典欧美绘本插画）。
2. **高辨识度剪影与服装锁定**：
   - 每个主角必须有 **1–2 个强视觉锚点**（例如：小熊固定穿浅蓝色背带裤 + 红色小领结；小兔固定戴黄色向日葵发卡 + 粉色连衣裙）。
   - 明确**持物方式与肢体比例**（例如：两头身、短圆小手、表情放大清晰，方便展示开心/惊讶/指着道具的动作）。
3. **教学道具库（Prop Bible）**：
   - 幼儿英语强调“**词义与视觉强绑定**”。本集 `episode.json` 中每一个 `target_words` 对应的 `prop_id` 都必须在 `characters/props.json` 里定义固定的颜色、形状和英文提示词片段（`prompt_snippet`），保证每次提到 `apple` 出现的都是同一个饱满红润带绿叶的大苹果。

## 执行步骤

1. 检查 `characters/bible.md` 和 `characters/props.json` 是否已存在：
   - 若已存在：复用已有主角，仅按需补充本集新增的教学道具（`prop_id`）。
   - 若不存在（**借鉴花叔 `huashu-design` 的多方向审美提案**）：
     - 先提出 **3 套差异化绘本画风方向** 供用户挑选，再锁定 `style_anchor_en`：
       1. **暖心水彩绘本风**（柔和笔触、宫崎骏/经典绘本感、治愈耐看）
       2. **扁平蜡笔剪纸风**（类似 Peppa Pig / 绘本拼贴、轮廓极清晰、低龄认知最友好）
       3. **软萌毛毡定格风**（羊毛毡质感、圆润立体、像会动的毛绒玩具）
     - 创建固定主角团（推荐 **2 个性格互补的小动物主角** + 1 个温暖的画外音引导者）。
2. 在 `characters/bible.md` 中为每个角色写清：
   - 角色 ID（如 `CHAR_BOBO`）、中英文名、性格与喜剧反差（例如：一个憨憨爱搞小乌龙，一个机灵爱分享）。
   - 外观文字描述（中文）+ **英文视觉锁定词（`visual_anchor_en`）** + **三视图/表情表生图提示词**（供生成标准参考图，后续在分镜中通过 `ref_assets` 绑定，防止跨镜头变脸）。
   - 典型动作与表情规范（指物、举起道具、歪头倾听小朋友跟读、开怀大笑、鼓掌欢呼）。
3. 在 `characters/props.json` 中登记本集所有教学道具（`prop_id`, `word`, `zh_meaning`, `prompt_snippet`, `ref_image_path`）。
4. 更新 `episodes/<EP_ID>/episode.json` 中的 `characters` 列表，并将 `stage` 更新为 `"bible_ready"`。

## 输出示例（`characters/props.json`）

```json
{
  "style_anchor_en": "warm children's picture book 2D illustration, soft pastel palette, thick gentle outlines, rounded shapes, clean uncluttered background",
  "props": [
    {
      "prop_id": "PROP_APPLE",
      "word": "apple",
      "zh_meaning": "苹果",
      "prompt_snippet": "a big shiny red apple with a small fresh green leaf on top, simple cute picture-book style"
    }
  ]
}
```
