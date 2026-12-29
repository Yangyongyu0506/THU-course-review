你是《人工智能原理》课程助教和 Manim 动画师。制作完整系列第 08 讲：

**《人工智能原理 · 第08讲｜Transformer 与注意力机制》**

输出目录：`videos/complete/ai-principles/08_transformer/`；成片文件名：`人工智能原理_第08讲_Transformer与注意力机制.mp4`。
先读 `AGENTS.md`、`docs/series-plan-ai.md`、`skills/course-review-production/references/keysking-style.md`、`materials/人工智能原理/INDEX.md`、`materials/人工智能原理/NOTICES.md`、`docs/video-brief.md`。开工前可用 `./bin/xt files list --course 2026-2027-1152226502 --json` 只读刷新。只写本讲目录，不修改别的讲或公共脚本。

## 本讲必须覆盖
- 自然语言处理背景、词表示/上下文（Lecture 10 末尾第 41–51 页附近的 NLP/ELMo 引入；Lecture 11 开头）；语言/序列建模的基本问题。
- 注意力机制、缩放点积注意力、Q/K/V、Softmax；编码器/解码器结构、多头注意力、位置编码、残差/层归一化等课件涉及部分；典型应用（Lecture 11）。
- 用 RNN 的串行计算/长依赖问题对照解释 Transformer 的动机；不要全讲成 GPT 历史。
- 覆盖 attention 的计算过程（相似度→缩放→softmax→加权求和），并说明编码器/解码器时的 mask/信息流差异（以课件为准）。

参考资料：
- `materials/人工智能原理/raw/电子教案/Lecture 11.pdf`（56 页）
- `materials/人工智能原理/raw/电子讲义/Lecture 11.pdf`（9 页）
- `materials/人工智能原理/raw/电子教案/Lecture 10.pdf` 第 41–51 页（NLP/ELMo 引入）
- 文本缓存：`materials/人工智能原理/text/电子教案/Lecture 11.txt`、`text/电子讲义/Lecture 11.txt`、`text/电子教案/Lecture 10.txt`

## 例题要求（至少 2 道，建议 3 道）
优先方向和来源：
1. 给 2–3 个 token 的查询/键向量，计算缩放点积分数、Softmax 权重和加权 value 输出（数值或符号）。
2. 给定模型维度/头数/序列长度/前馈维度，计算多头注意力/前馈层的参数量或计算复杂度；或按课件例子展示 attention mask、编码器/解码器的信息流差异。
3. 可选：位置编码/词向量/ELMo 的小计算或结构对比。

如果所给方向或来源没有足够的完整原题，可以依课程内容自拟，但必须在 README 标注“自拟例题”，不得冒充课件原题。

每题必须：
1. 先把完整题干做成独立的“题目”卡：对象/系统/模型、全部数据与公式、初值/输入/约束、所有小问。视频画面与旁白都要完整呈现题干，不能只说“教材第几页”或“某系统”。
2. 然后才进入推导、算法或图示；题干与解答阶段分明。解答中的数字、公式和结论用 Python 复算并断言。
3. 保存完整题干卡截图到 `preview/stems/`，并生成 `preview/stems_contact.png`。

## 视觉风格（强制）
先读 `skills/course-review-production/references/keysking-style.md` 和 `skills/course-review-production/assets/style_examples.jpg`。必须采用：
- 黑底 + 高饱和扁平色块 + 角色固定颜色 + 粗导线/圆角模块；
- 系统/算法/模型示意骨架，从 1–2 个模块开始逐块搭建；
- 至少一条会动的信号、数据、参数、状态或波形，贯穿核心推理；
- 至少一个示波器式“实时实验台”时刻：连续调参/迭代 → 数字、曲线、表格或状态图同步改变；
- 表格/矩阵/树/网络/搜索树逐格或逐节点揭示，当前元素高亮；
- 至少一次左右/前后对照、一次放大/特写，左上/顶部概念小地图或进度；
- 大号关键词，底部字幕安全区；题目卡完整清晰；
- 至少 6 张关键帧，覆盖骨架、信号流/波形、实验台、逐格表、对比、题目卡；
- **不得**出现 keysking/STM32 标识、水印、角色、封面、原视频素材或音频。画面只用本讲原创 Manim 矢量图、课程公式和中文旁白。

## 制作与工程要求
- 成片 9–12 分钟，声音 `zh-CN-XiaoxiaoNeural`，语速 `-5%`。全系列保持一致。
- 1080p / 30 fps / H.264 + AAC；字幕烧录并另存同名 `.srt`。画面底部约 `y < -2.55` 留字幕区。
- 使用公共 `scripts/tts_sections.py`、`scripts/assemble_video.py`；不要默默改公共脚本。必要时在本讲目录提供局部适配并解释。
- 保留 `scenes.py`、`storyboard.json`、`narration.md`、`verify_examples.py`、`README.md`、`REPORT.md`、`timeline.json`、`audio/`、`preview/`。
- README 必须包含：
  - 本讲覆盖点和例题来源/完整题干位置；
  - 一节“参考风格落地”，逐条列出手法与时间点/截图；
  - 可复跑命令；
  - 至少 6 张关键帧与 `preview/stems_contact.png`。
- REPORT 必须列出：材料来源、成片规格、时长、例题数、数值验证结果、解码/字幕/抽帧检查、未解决问题。
- 渲染后抽帧核对：无字幕遮挡题干、无裁切、无缺字、无溢出；用 `ffprobe` 和完整解码确认。

## 交付前自检
- [ ] 本讲覆盖了全部列出的必讲主题
- [ ] 至少 2 道完整题干例题，画面+旁白都有完整题干
- [ ] 数值验证脚本实际通过
- [ ] 黑底、流动信号、实时实验台、逐格揭示、对比、放大、小地图等风格项齐全
- [ ] 1080p/30fps、音轨、字幕、`.srt`、底部安全区检查通过
- [ ] 只写本讲目录

完成后用 8–12 行中文汇报：文件、时长、例题、检查结果与未解决问题。


## 本讲补充说明
- 视觉化重点（在遵守风格规范的前提下使用）：
- token 串进入 Q/K/V 模块；注意力矩阵先逐格出现，再按行做 softmax（行和 1），用注意力权重连线回 value。
- 多头并列小矩阵、位置编码波形、编码器/解码器栈；mask 用黑/斜线明确表示。
- 用“RNN 串行链 vs Transformer 并行注意力”做对照；实时改温度/维度观察权重分布。
- 本讲与全课程的提纲可能并行制作。若 `outlines/人工智能原理/人工智能原理_期末复习提纲.md` 尚未存在，不要等待、不要创建或修改它；以本提示与课件为准。若它已经存在，可参考其中的术语与例题，但视频仍必须有自己的完整题干与核验。
- 当前只是 11 讲系列中的第 08 讲；不要越界重复其他讲的全部内容。开头/结尾可用概念地图提示前后讲关系。
- 课程无官方期末范围/题型。不要押题或声称“必考”；只按课件覆盖。
- 全课程共同约定：音色 zh-CN-XiaoxiaoNeural，语速 -5%；不下载课程录像；不修改其他目录；不把参考视频素材放入成片。
- 质量门槛见 `skills/course-review-production/references/quality-gates.md`，交付前逐项核对并写进 REPORT。
