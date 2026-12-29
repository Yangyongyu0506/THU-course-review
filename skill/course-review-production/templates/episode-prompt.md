你是《{{COURSE_NAME}}》课程助教和 Manim 动画师。制作完整系列第 {{EPISODE_NUMBER}} 讲：

**《{{COURSE_NAME}} · 第{{EPISODE_NUMBER}}讲｜{{EPISODE_TITLE}}》**

输出目录：`{{OUTPUT_DIR}}`；成片文件名：`{{FINAL_FILENAME}}`。
先读 `AGENTS.md`、`docs/series-plan-{{COURSE_KEY}}.md`、`{{STYLE_GUIDE_PATH}}`、`materials/{{COURSE_FOLDER}}/INDEX.md`、`materials/{{COURSE_FOLDER}}/NOTICES.md`、`docs/video-brief.md`。开工前可用 `./bin/xt files list --course {{COURSE_ID}} --json` 只读刷新。只写本讲目录，不修改别的讲或公共脚本。

## 本讲必须覆盖
{{TOPICS}}

参考资料：
{{SOURCE_FILES}}

## 例题要求（至少 2 道，建议 3 道）
优先方向和来源：
{{EXAMPLE_DIRECTIONS}}

如果所给方向或来源没有足够的完整原题，可以依课程内容自拟，但必须在 README 标注“自拟例题”，不得冒充课件原题。

每题必须：
1. 先把完整题干做成独立的“题目”卡：对象/系统/模型、全部数据与公式、初值/输入/约束、所有小问。视频画面与旁白都要完整呈现题干，不能只说“教材第几页”或“某系统”。
2. 然后才进入推导、算法或图示；题干与解答阶段分明。解答中的数字、公式和结论用 Python 复算并断言。
3. 保存完整题干卡截图到 `preview/stems/`，并生成 `preview/stems_contact.png`。

## 视觉风格（强制）
先读 `{{STYLE_GUIDE_PATH}}` 和 `{{STYLE_EXAMPLES}}`。必须采用：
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
- 成片 {{TARGET_DURATION}}，声音 `{{VOICE}}`，语速 `{{RATE}}`。全系列保持一致。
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
