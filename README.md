# Kids English Animation Skills（3–5 岁幼儿英语启蒙动画技能包）

参考 [`weibo-job/guagua-animation-skills`](https://github.com/weibo-job/guagua-animation-skills) 的模块化 Agent Skills 工程架构，专为 **3–5 岁幼儿英语启蒙情境小故事（绘本风 / Peppa Pig 节奏）** 与 **中英夹杂引导式（中文讲解 + 英文核心词跟读）** 打造的 Antigravity Skills 套件。

## 核心特点（博采众长）

本套件融合了社区多个高口碑 AI 动画/短剧 Agent Skills 的核心工程优点，并针对 **“让 3–5 岁小娃娃在快乐中自然学英语”** 深度定制：

| 借鉴来源 | 吸收的核心优点 | 在本套件中的落地方式 |
| :--- | :--- | :--- |
| `weibo-job/guagua-animation-skills` | 1+8 模块化流水线、JSON 状态契约、阶段门禁、断点续跑、视觉喜剧基因 | `episode.json` / `shots.json` 契约 + 每集强制 1–2 个可爱幼儿小乌龙笑点 |
| 花叔 `huashu-art-motion` & `huashu-design` | 多套美学风格先选后做、视觉解说语法（Visual Grammar） | 首次建 IP 先出 3 套绘本画风提案；分镜引入 5 种幼儿视觉教学语法 |
| `Micro-Drama-Skills` & `Seedance` Skills | 6 宫格低成本分镜总览预览、`@参考图` 多模态一致性绑定 | `grid_storyboard_prompt` 6 宫格预演 + 每镜 `ref_assets` 角色/道具绑定 |
| 3–5 岁幼教启蒙专项设计 | 螺旋复习词库、中英夹杂引导、TPR 跟读停顿、家长伴学闪卡 | `curriculum_log.json` + 2.5 秒互动跟读留白 + 重点词高亮字幕 + 亲子闪卡 |

- **模型无关（Provider-Agnostic）**：所有生图、图生视频、TTS 均以标准提示词与 JSON 队列输出，并通过 `scripts/media_provider_stub.py` 预留统一适配器接口，后续可无缝接入即梦/Seedance、可灵、Veo、Flux、Edge-TTS、豆包、ElevenLabs 等任意平台。

## 技能列表（1 总调度 + 8 子技能）

| 序号 | Skill 名称 | 职责 | 主要产出 |
| :--- | :--- | :--- | :--- |
| 0 | `kids-english-pipeline` | 总调度、状态检查、预算门禁、断点续跑 | `episode.json` |
| 1 | `curriculum-planner` | 3–5 岁教研主题、词库与螺旋复习规划 | `curriculum_log.json`、`episode.json` 教学字段 |
| 2 | `ip-character-bible` | 固定主角团、教学道具库与绘本画风锁定 | `characters/bible.md`、`characters/props.json` |
| 3 | `english-story-writer` | 中英夹杂情境小故事、跟读停顿与重复结构 | `episodes/<ep>/story.md` |
| 4 | `kids-storyboard-director` | 幼儿慢节奏分镜（3–6s/镜）、道具特写、互动镜头 | `episodes/<ep>/shots.json` |
| 5 | `scene-and-motion` | 模型无关的关键帧与图生视频提示词及任务队列 | `episodes/<ep>/shots.json`（补全 prompts/tasks） |
| 6 | `voice-sfx-designer` | 中英配音脚本、停顿标记、音效与高亮单词字幕 | `episodes/<ep>/audio.json`、`subtitles.srt` |
| 7 | `video-editor` | 音画拼接、单词卡片叠加、成片导出 | `episodes/<ep>/final.mp4` |
| 8 | `series-ops-compiler` | 主题合集、封面文案、家长伴学单词闪卡 | `series/compilation.md`、`flashcards.md` |

## 快速开始

1. 将本目录设为 Antigravity 的 **当前工作区（Active Workspace）**，`.agents/skills/` 下的 9 个技能会自动生效。
2. 参考 [examples/README.md](./examples/README.md) 中的指令直接开始试跑第一集（推荐先走“阶段一：纯文字策划与分镜”）。
3. 调试稳定后，可运行以下命令安装到全局 `~/.gemini/config/skills/`，供所有项目随时调用：

```bash
bash scripts/install_global.sh
```

## 辅助脚本

- `scripts/validate_episode.py`：校验 `episode.json` / `shots.json` / `audio.json` 结构完整性，并输出待执行/失败镜头清单（支持断点续跑）。
- `scripts/media_provider_stub.py`：模型无关的媒体生成调度骨架，默认 `--dry-run` 仅核算任务与预估耗时/费用，不调用付费 API。
- `scripts/render_episode_ffmpeg.py`：基于 `shots.json` 和 `audio.json` 的 `ffmpeg` 粗剪与字幕烧录脚本。
