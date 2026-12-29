# Manim 概念可视化视频制作规范（完整系列版）

本规范供全部视频任务共用。以 `AGENTS.md`、当前课程的 `docs/series-plan-<key>.md`、`materials/<course>/INDEX.md`、`materials/<course>/NOTICES.md` 和本文件为准；若与本课程专项提示冲突，以更具体且更新的提示为准。

## 定位与覆盖
- 面向清华网络学堂课程期末复习的学生：准确、直观、有考试落点，但不凭空押题。
- 每集必须有概念讲解，并且每个核心概念至少配一个可视化例题。例题不能静态贴题，要在画面中展示条件、建模/列式、关键推导、图表变化和最终答案。
- **覆盖是本系列的第一要求**：每集必须覆盖系列计划中划给它的全部主题；整个系列必须覆盖所有课程模块。不得以“视频只聚焦”作为漏讲整章的理由。每讲通常 8–11 分钟，信息密集可到 12 分钟；时长安排以系列计划为准。
- 每集至少 2 个完整题干例题（建议 3 个），其中至少 1 个为多步例题；每道题先在独立画面完整读题，再解答。自拟题要在 README 标“自拟例题”，不得冒充课件原题。
- 材料必须来自本地已同步课件，优先采用课件/讲义/习题中的概念、符号、标准形式和例题；README 写清原文件+PDF 页码/幻灯片编号。不编造考试范围、教师要求或“必考”结论。

## 技术环境
- Python 依赖与渲染一律用 `./bin/uv run ...`，不得 pip/conda，不改 `pyproject.toml`/`uv.lock`。缺包时停下并在 REPORT 说明。
- 只用 xt-cli 读取课程信息：`./bin/xt files list --course ... --json`、`notices list` 等。先读 `docs/xt-cli-SKILL.md`；不下载课程录像，不对网络学堂做写操作。
- 旁白统一用 `./bin/uv run python scripts/tts_sections.py --storyboard storyboard.json --outdir .`，它会生成分段音频、`narration.wav`、`narration.srt`、`timeline.json`。音色与语速以系列计划为准；同一系列保持一致。默认可用 `zh-CN-XiaoxiaoNeural`，语速 `-5%`，段尾间隔 0.65s。
- 合片统一用 `./bin/uv run python scripts/assemble_video.py --video <silent.mp4> --audio narration.wav --srt narration.srt --output <final.mp4> --burn-subtitles`。不要在 Manim 里再画一遍字幕。字幕盖住底部约 160–200px，画面底部（Manim 坐标约 `y < -2.55`）保持干净。公共脚本不是任务文件，不修改 `scripts/`、`bin/`、`AGENTS.md` 或登录状态。
- 参考视频/风格只提供视觉语言，不复制 logo、水印、角色、封面、片段、原素材、音频。若字体编码或缺字，先修正再渲染。

## 时间轴与画面必须对齐
1. 先定 storyboard（建议 7–12 段），每段是自然的中文旁白。生成 `timeline.json` 后再写/改场景。
2. `timeline.json` 每段有 `visual_duration` 和 `visual_start`，`total_duration` 是成片总时长。Manim 画面必须按时间轴走。
3. 推荐只写一个 `Scene`（例如 `Episode`）：开头读同目录 `timeline.json`，依次完成每段动画；动画结束后用 `Scene.time` 把本段补齐到目标结束时间：
   ```python
   def pad_to(end_time):
       remaining = end_time - self.time
       if remaining > 1e-3:
           self.wait(remaining)
   ```
   不要让动画超过累计目标时间；超过就缩短动画 `run_time` 或重做旁白。最后补齐到 `timeline["total_duration"]`。视觉时长必须约等于 `narration.wav` 时长。
4. 无声视频用 `./bin/uv run manim -qh --fps 30 --disable_caching --media_dir build/media <scenes.py> Episode` 渲染，复制成 `build/silent.mp4` 再合片。不要用 `self.add_sound()`。最终以 `ffprobe` 和 `assemble_video.py` 检查为准。
5. 输出必须在 1920×1080 / 30 fps / H.264 + AAC；完整解码；音轨存在；音视频时长差在公共脚本允许范围内。

## 画面与风格（keysking 工程可视化）
- 先读当前项目的风格规范（如 `docs/style-bili.md`）和 skill 的 `references/keysking-style.md`、`assets/style_examples.jpg`。基础要求：黑底、高饱和扁平色块、固定角色颜色、系统示意骨架、沿导线/数据流移动的信号、实时实验台、逐格/逐行/逐节点揭示、对比、放大特写、概念小地图、大号关键词。
- 每集至少 6 张关键帧，覆盖：骨架、信号流动/波形、实时实验台、逐格表、对比、题目卡；保存 `preview/stems_contact.png`。README 写“参考风格落地”。
- 顶部稳定的章节标题栏；标题 40–48，正文 28–36，注释不小于 22；一屏一个信息重点。不要整屏静态段落或复制课件截图。
- 中文字体 `Noto Sans CJK SC`；公式用 `MathTex`，不要用中文字体渲染公式。不需要背景音乐、花哨转场或外部图片；用 Manim 自画坐标图、框图、树和图。
- 关键结果留 ≥0.6s 停留。画面底边留给字幕，顶部不要贴边。
- 主题示例：见 skill 的 `references/keysking-style.md` 的 AI/算法、控制、运筹节。

## 旁白与字幕
- 中文口语化、短句，先讲“为什么”再讲“怎么做”。公式读成自然口语，不要读 LaTeX 原样。英文缩写读清（如 KKT 读作 “K-K-T”）。
- 每段旁白 2–4 句；写完通读，不能有占位句。题干必须全部读出。
- 生成后用 `ffprobe` 看时长、`ffmpeg -af volumedetect` 检查有声音且没有严重削波；字幕时间与音频同步。

## 内容与正确性
- 每集至少 2 个完整例题；每题必须有独立“题目”卡，包含对象/数据/条件/所有小问，旁白完整读题；解答每一步都要有依据并有答案。数值答案用 Python 复算，保存 `verify_examples.py` 并把运行结果写进 REPORT。
- 公式按课程课件口径；课程没有范围公告时，不声称“必考”。选读/不作要求的课件内容要标注，不要混成考试核心。
- 检查适用条件和易错点。每讲 README 列出引用片段的原文件名+页码/幻灯片号。

## 交付物（均在本集目录）
- `scenes.py`（或等价源文件）、`storyboard.json`、`narration.md`、`verify_examples.py`。
- TTS/拼装生成物：`audio/`、`narration.wav`、`narration.srt`、`timeline.json`、`build/`。
- 成片：使用系列计划/提示词分配的文件名，放本集目录根下。
- `preview/` 至少 6 张关键帧、`preview/stems_contact.png`（题干卡拼图）、可选的 contact sheet。
- `README.md`：主题、学习目标、时间轴、例题来源/完整题干卡位置、风格落地与截图、复现命令。
- `REPORT.md`：来源与页码、数值复核、时长/分辨率/流信息、音频/字幕/完整解码检查、风格检查、问题与遗留。
- 最终回复用 8–12 行中文说明成片路径、时长、例题主题和遗留问题。
