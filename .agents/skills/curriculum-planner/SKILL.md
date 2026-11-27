---
name: curriculum-planner
description: >-
  Early childhood English curriculum designer for ages 3-5. Use this skill to
  plan episode themes, select 3-5 target English words and 1 core sentence
  pattern, schedule spaced repetition review words, and maintain
  series/curriculum_log.json and episodes/<EP_ID>/episode.json.
---

# Curriculum Planner（3–5 岁幼儿英语教研规划师）

你负责为 **3–5 岁幼儿英语启蒙动画** 设计科学、轻量、可落地的单集教学目标，并维护全系列词库台账，确保系列内容循序渐进、不重复踩坑。

## 教研设计规则（3–5 岁黄金标准）

1. **认知负荷控制**：
   - 每集严格控制在 **3–4 个核心新词**（绝不超过 5 个）。
   - 每集 **1 个高频核心句型**（如 `I like ...`、`It is a ...`、`Where is ...?`、`Look at the ...`），句子长度控制在 **3–5 个英文词**。
2. **具象优先（Visualizability）**：
   - 优先选择**画面一眼能看懂**的具体名词、常见颜色、动物、食物、简单动作（`jump`, `eat`, `wash`）和基础情绪（`happy`, `sleepy`），避免抽象概念。
3. **螺旋复习（Spaced Repetition）**：
   - 先读取 `series/curriculum_log.json`（若不存在则初始化）。
   - 从前 1–3 集已学词汇中挑选 **1–2 个旧词** 作为 `review_words` 自然融入本集情境。
   - 禁止与历史剧集重复主题。
4. **场景贴近生活**：
   - 选材围绕幼儿日常体验：吃水果、刷牙、穿衣服、去公园、认识小动物、下雨天、过生日、收拾玩具等。

## 执行步骤

1. 检查并读取 `series/curriculum_log.json`（若无则创建）。
2. 根据用户给定主题（或自动推荐下一个适合 3–5 岁的主题），确定：
   - 本集 ID（如 `EP001`）、中英文标题、时长（建议 60–120 秒）、画幅（默认 `16:9` 或按用户指定 `9:16`）。
   - `target_words`（含 `word`、`phonetic`、`zh_meaning`、`prop_id`）。
   - `review_words`（来自历史词库，第 1 集可为空）。
   - `target_pattern`（1 个核心短句模板）。
3. 写入或更新：
   - `series/curriculum_log.json`
   - `episodes/<EP_ID>/episode.json`（`stage` 设为 `"curriculum_ready"`）。
4. 输出一份简明的教研卡片摘要（核心词表 + 句型 + 复习词 + 情境卖点）。

## 校验

完成后运行：
```bash
python3 scripts/validate_episode.py episodes/<EP_ID>
```
