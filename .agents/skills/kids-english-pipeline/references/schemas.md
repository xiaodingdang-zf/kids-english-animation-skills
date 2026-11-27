# 数据协议规范（Schemas）

所有阶段之间通过以下 4 个标准 JSON 文件进行状态流转与契约校验。

---

## 1. `series/curriculum_log.json`（全系列教研词库台账）

用于防止重复选题，并支持螺旋复习（Spaced Repetition）。

```json
{
  "series_name": "小熊波波的英语小冒险",
  "age_group": "3-5",
  "language_mode": "zh_guided_en_target",
  "vocabulary_bank": [
    {
      "word": "apple",
      "phonetic": "/ˈæp.əl/",
      "zh_meaning": "苹果",
      "introduced_in": "EP001",
      "reviewed_in": ["EP003"]
    }
  ],
  "episodes": [
    {
      "episode_id": "EP001",
      "theme": "水果野餐",
      "target_words": ["apple", "banana", "orange"],
      "review_words": [],
      "target_pattern": "I like ...",
      "status": "planning"
    }
  ]
}
```

---

## 2. `episodes/<EP_ID>/episode.json`（单集总控状态）

```json
{
  "episode_id": "EP001",
  "title_zh": "草地上的水果野餐",
  "title_en": "Fruit Picnic on the Grass",
  "age_group": "3-5",
  "language_mode": "zh_guided_en_target",
  "aspect_ratio": "16:9",
  "target_duration_sec": 90,
  "theme": "水果野餐",
  "target_words": [
    {
      "word": "apple",
      "phonetic": "/ˈæp.əl/",
      "zh_meaning": "苹果",
      "prop_id": "PROP_APPLE"
    }
  ],
  "review_words": [],
  "target_pattern": "I like ...",
  "characters": ["CHAR_BOBO", "CHAR_MIMI"],
  "stage": "storyboard_ready",
  "gates": {
    "text_approved": false,
    "pilot_shots_approved": false,
    "final_approved": false
  }
}
```

`stage` 合法枚举值：
`curriculum_ready` → `bible_ready` → `story_ready` → `storyboard_ready` → `prompts_ready` → `media_generating` → `audio_ready` → `rendered` → `published`

---

## 3. `episodes/<EP_ID>/shots.json`（分镜与媒体生成队列）

```json
{
  "episode_id": "EP001",
  "visual_style_anchor": "warm children's picture book 2D illustration, soft pastel colors, rounded shapes, clean uncluttered background, gentle lighting, Peppa Pig / cozy storybook vibe",
  "grid_storyboard_prompt": "6-panel children's picture book storyboard grid showing Bobo the bear and Mimi the rabbit having a sunny fruit picnic...",
  "shots": [
    {
      "shot_id": "S001",
      "scene": "阳光草地野餐垫",
      "duration_sec": 4.5,
      "shot_type": "establishing",
      "pedagogy_tag": "intro",
      "visual_grammar": "peek_reveal",
      "ref_assets": ["CHAR_BOBO", "CHAR_MIMI"],
      "target_word_focus": null,
      "interactive_pause_sec": 0,
      "visual_description_zh": "阳光明媚的绿色草地上铺着红白格子野餐垫，小熊波波和小兔米米开心地走过来，提着野餐篮。",
      "start_state": "波波和米米从画面左侧提着篮子走入",
      "end_state": "两人在野餐垫前停下，面向篮子微笑",
      "continuity_notes": "保持红白格子野餐垫和棕色编织篮一致",
      "keyframe_prompt": "",
      "motion_prompt": "",
      "negative_prompt": "scary, dark, realistic photo, text, watermark, messy background, distorted limbs",
      "keyframe_path": "",
      "video_path": "",
      "status": "pending",
      "provider_job_id": ""
    }
  ]
}
```

- `pedagogy_tag` 枚举：`intro` | `introduce_word` | `repeat_prompt` | `story_action` | `pattern_practice` | `review` | `outro`
- `status` 枚举：`pending` | `in_progress` | `generated` | `approved` | `failed`

---

## 4. `episodes/<EP_ID>/audio.json`（中英配音、停顿、音效与 BGM）

```json
{
  "episode_id": "EP001",
  "bgm": {
    "style": "cheerful acoustic ukulele and xylophone, gentle 100 BPM, kids friendly",
    "volume_db": -18,
    "file_path": ""
  },
  "tracks": [
    {
      "line_id": "A001",
      "shot_id": "S001",
      "speaker": "NARRATOR_ZH",
      "language": "zh-CN",
      "text": "哇，今天天气真好！波波和米米要去草地上野餐啦！",
      "speech_rate": 0.9,
      "emphasis_words": [],
      "pause_after_sec": 0.4,
      "audio_path": "",
      "status": "pending"
    },
    {
      "line_id": "A002",
      "shot_id": "S003",
      "speaker": "NARRATOR_EN",
      "language": "en-US",
      "text": "Apple! Can you say apple?",
      "speech_rate": 0.8,
      "emphasis_words": ["Apple", "apple"],
      "pause_after_sec": 2.5,
      "audio_path": "",
      "status": "pending"
    }
  ],
  "sfx": [
    {
      "sfx_id": "SFX001",
      "shot_id": "S003",
      "cue": "bright magical pop when apple appears",
      "offset_sec": 0.5,
      "file_path": "",
      "status": "pending"
    }
  ]
}
```
