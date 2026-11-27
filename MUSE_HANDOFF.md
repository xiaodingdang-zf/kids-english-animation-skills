# 交接给 Muse（暮色）的独立生产与小红书运营指南

本项目是一套**完全跨平台、标准 `SKILL.md` 格式**的 3–5 岁幼儿英语启蒙绘本动画技能包，已自带完整的：
- **9 个模块化 Skills**（位于 `.agents/skills/`）
- **固定 IP 角色与画风锁定**（`characters/bible.md`、`characters/props.json`）
- **系列词库与螺旋复习台账**（`series/curriculum_log.json`，已记录 EP001–EP005 共 15 个核心词）
- **一键豆包语音 2.0 配音脚本**（`scripts/generate_tts.py`，默认音色 `zh_female_xiaohe_uranus_bigtts`）
- **一键动态绘本成片渲染脚本**（`scripts/build_storybook_sample.py`，自动生成 1280×720 带推拉动效、高亮单词卡、2.5 秒互动跟读提示条、护眼双语字幕、叮咚音效与木琴 BGM 的 `final.mp4`）

---

## 一、如何让 Muse 自己独立制作新的一集（如 EP006）

直接把本项目目录交给 Muse（或将 `.agents/skills/` 导入 Muse 的技能目录），并确保运行环境中配置了：
1. `.env` 文件（填入 `VOLC_API_KEY` 用于豆包 `seed-tts-2.0` 配音；本目录的 `.env.example` 为模板）
2. 系统依赖：`python3`、`Pillow`（`pip install pillow`）、`ffmpeg` / `ffprobe`

然后直接向 Muse 发送如下指令即可全自动生产新集：

> 请阅读 `.agents/skills/kids-english-pipeline/SKILL.md` 与 `series/curriculum_log.json`，制作下一集 **EP006**（主题：例如“下雨天的彩虹伞”，核心词 3 个：`rain`、`umbrella`、`rainbow`，复习 1 个旧词）：
> 1. 保持 `characters/bible.md` 中的水彩绘本画风和主角小熊波波（浅蓝背带裤+小红帽）、小兔米米（黄色向日葵发卡+粉波点裙）完全一致；
> 2. 写入 `episodes/EP006/` 的 `episode.json`、`story.md`、`shots.json`、`audio.json`、`subtitles.srt`、`ops/publish_copy.md`、`ops/parent_flashcards.md` 并更新 `series/curriculum_log.json`；
> 3. 使用你内置的生图能力生成 6 张 16:9 无文字水彩绘本场景图，保存到 `episodes/EP006/assets/scenes/` 并在 `shots.json` 填写 `keyframe_path`；
> 4. 运行 `python3 scripts/generate_tts.py --episode episodes/EP006 --engine doubao` 合成豆包小何配音与 BGM；
> 5. 运行 `python3 scripts/build_storybook_sample.py --episode episodes/EP006` 渲染最终成片 `episodes/EP006/final.mp4`；
> 6. 最后运行 `python3 scripts/validate_episode.py episodes/EP006 --check-files` 校验通过后，把成片、封面图与 `ops/publish_copy.md` 准备好用于小红书发布。

---

## 二、已制作完成的 5 集首发库存（可直接用于小红书运营）

详见 `series/xiaohongshu_launch_pack.md`：
- `episodes/EP001/final.mp4`：《动物园里的捉迷藏》（`elephant`, `monkey`, `lion`）
- `episodes/EP002/final.mp4`：《草地上的水果野餐》（`apple`, `banana`, `orange`）
- `episodes/EP003/final.mp4`：《会变魔术的彩虹气球》（`red`, `blue`, `yellow`）
- `episodes/EP004/final.mp4`：《泡泡怪兽爱刷牙》（`brush`, `wash`, `clean`）
- `episodes/EP005/final.mp4`：《叮咚！数字小火车》（`one`, `two`, `three`）
