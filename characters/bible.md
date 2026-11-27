# IP 角色视觉与性格档案（Character Bible）

## 一、画风方向提案（供 Gate 1 挑选，当前默认先用方案 A）

1. **方案 A：暖心水彩绘本风（默认推荐）**
   - 质感：柔和手绘水彩肌理、奶油暖光、圆润笔触、背景留白干净，治愈耐看。
   - `style_anchor_en`: `warm children's watercolor picture book 2D illustration, soft pastel colors, gentle hand-painted outlines, rounded cute shapes, clean uncluttered sunny background, cozy joyful vibe`
2. **方案 B：扁平蜡笔剪纸风（类似 Peppa Pig / 绘本拼贴）**
   - 质感：极简扁平色块 + 柔和蜡笔描边，轮廓最清晰，3 岁低龄宝宝一眼识别动物轮廓。
   - `style_anchor_en`: `flat crayon and paper-cut children's picture book 2D animation style, thick soft outlines, bright friendly pastel palette, simple geometric shapes, clean sky and grass background`
3. **方案 C：软萌毛毡定格风（会动的毛绒玩具）**
   - 质感：羊毛毡柔软纤维质感、微缩绘本场景、圆滚滚立体感，小朋友超级喜欢。
   - `style_anchor_en`: `cute needle-felted wool stop-motion children's animation style, soft fuzzy plush texture, rounded chubby proportions, warm soft studio lighting, pastel storybook miniature set`

---

## 二、固定主角团

### 1. 小熊波波（`CHAR_BOBO`）
- **定位**：憨憨好奇宝宝 / 喜剧小乌龙担当
- **性格**：热情冲动、喜欢先猜后看，经常闹出可爱的小误会（比如把大象鼻子认成大水管），但永远乐观爱笑。
- **外观设定（中文）**：两头身圆润暖焦糖色小熊，圆耳朵、豆豆眼、腮红软萌；固定穿**浅蓝色背带裤**，头上戴一顶**鲜红色小鸭舌帽**。
- **英文视觉锁定词（`visual_anchor_en`）**：
  `Bobo, a chubby cute caramel-brown teddy bear toddler with round ears, rosy cheeks, wearing sky-blue overalls and a bright red cap`
- **三视图参考图提示词**：
  `character turnaround sheet of Bobo, a chubby cute caramel-brown teddy bear toddler with round ears, rosy cheeks, wearing sky-blue overalls and a bright red cap, front view, side view, back view, plus 4 cute expressions (curious, laughing, surprised, listening with hand to ear), clean cream background`

### 2. 小兔米米（`CHAR_MIMI`）
- **定位**：机灵温柔小伙伴 / 互动跟读领读员
- **性格**：细心爱观察、语气温柔鼓励，每当发现新动物就会笑眯眯地转向屏幕邀请小朋友一起读英文。
- **外观设定（中文）**：两头身奶油白色长耳朵小兔，左耳戴一朵**黄色向日葵发卡**，穿**浅粉色波点连衣裙**，背着一个小草编挎包。
- **英文视觉锁定词（`visual_anchor_en`）**：
  `Mimi, a sweet creamy-white bunny toddler with long soft ears, a yellow sunflower hair clip on her left ear, wearing a light pink polka-dot dress`
- **三视图参考图提示词**：
  `character turnaround sheet of Mimi, a sweet creamy-white bunny toddler with long soft ears, a yellow sunflower hair clip on her left ear, wearing a light pink polka-dot dress, front view, side view, back view, plus 4 cute expressions (smiling, pointing excitedly, listening with hand to ear, clapping happily), clean cream background`

### 3. 温暖引导姐姐（`NARRATOR_ZH` / `NARRATOR_EN`）
- **定位**：画外音伴学姐姐
- **风格**：中文部分温柔生动、像妈妈讲绘本；英文部分标准美式发音、语速放慢至 `0.8x`、吐字清晰饱满，永远用欢呼和夸奖回应小朋友。
