你是《人工智能原理》课程助教和 Manim 动画师。制作完整系列第 10 讲：

**《人工智能原理 · 第10讲｜蒙特卡洛与时序差分》**

输出目录：`videos/complete/ai-principles/10_mc_td/`；成片文件名：`人工智能原理_第10讲_蒙特卡洛与时序差分.mp4`。
先读 `AGENTS.md`、`docs/series-plan-ai.md`、`skills/course-review-production/references/keysking-style.md`、`materials/人工智能原理/INDEX.md`、`materials/人工智能原理/NOTICES.md`、`docs/video-brief.md`。开工前可用 `./bin/xt files list --course 2026-2027-1152226502 --json` 只读刷新。只写本讲目录，不修改别的讲或公共脚本。

## 本讲必须覆盖
- 蒙特卡洛积分/样本均值、大数定律、首次访问/每次访问 MC 预测、增量估计与 Robbins-Monro、MC 控制、探索/ε-贪心（Lecture 13 第 38–58 页 + Lecture 14）。
- 时序差分预测 TD(0)、TD 目标/误差；TD 控制（SARSA、Q-learning 等，以课件为准）。
- 比较 MC 与 TD：采样更新/在线更新、偏差/方差、是否需要完整 episode、是否利用马尔可夫性。
- 不要把 SARSA 与 Q-learning 混淆；用课件定义解释 on-policy/off-policy。
- 范围提示：Lecture 14 第 30–56 页讲价值近似/DQN，按系列计划归第 11 讲；本讲不要把它展开成主体。

参考资料：
- `materials/人工智能原理/raw/电子教案/Lecture 13.pdf` 第 38–58 页（蒙特卡洛引入）
- `materials/人工智能原理/raw/电子教案/Lecture 14.pdf`（57 页，含 MC/TD 控制）
- `materials/人工智能原理/raw/电子讲义/Lecture 14.pdf`（8 页）
- 文本缓存：`materials/人工智能原理/text/电子教案/Lecture 14.txt`、`text/电子讲义/Lecture 14.txt`

## 例题要求（至少 2 道，建议 3 道）
优先方向和来源：
1. 一个小马尔可夫链/固定策略，给出若干采样轨迹，计算首次/每次访问 MC 平均值，并与理论 V^π 对比。
2. 给定转移 (s,a,r,s') 与当前 Q/V，分别完成一步 TD(0) 预测、SARSA 与 Q-learning 更新；解释 target 与 on/off-policy 区别。
3. 可选：ε-贪心探索的小实验或 TD(λ)/n-step 的直觉对照。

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
- 成片 8–11 分钟，声音 `zh-CN-XiaoxiaoNeural`，语速 `-5%`。全系列保持一致。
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
- 轨迹像多条 token/小蛇从起点采样到终点；每完成一条 episode，MC 均值计数器更新；TD 则在每一步用“预测 vs 目标”的误差脉冲更新。
- 表格逐格写入 Q/V，更新项高亮；ε-贪心用探索旋钮与动作概率条。
- 左右对照 MC vs TD 的更新时机/方差，或 SARSA vs Q-learning 的 target 差异。
- 本讲与全课程的提纲可能并行制作。若 `outlines/人工智能原理/人工智能原理_期末复习提纲.md` 尚未存在，不要等待、不要创建或修改它；以本提示与课件为准。若它已经存在，可参考其中的术语与例题，但视频仍必须有自己的完整题干与核验。
- 当前只是 11 讲系列中的第 10 讲；不要越界重复其他讲的全部内容。开头/结尾可用概念地图提示前后讲关系。
- 课程无官方期末范围/题型。不要押题或声称“必考”；只按课件覆盖。
- 全课程共同约定：音色 zh-CN-XiaoxiaoNeural，语速 -5%；不下载课程录像；不修改其他目录；不把参考视频素材放入成片。
- 质量门槛见 `skills/course-review-production/references/quality-gates.md`，交付前逐项核对并写进 REPORT。
