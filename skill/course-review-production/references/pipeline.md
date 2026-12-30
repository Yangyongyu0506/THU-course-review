# 端到端执行手册

本手册中的命令以项目根为当前目录。把 `<project>`、`<course>`、`<folder>`、`<key>`、`<id>` 替换为实际值。

## 目录约定

```text
bin/xt                      # xt-cli 包装器；沙盒里可检测项目本地认证副本
bin/uv                      # uv 包装器
materials/<folder>/raw/     # 按类别的原始课件，不下载视频
materials/<folder>/text/    # 逐页文本缓存
materials/<folder>/INDEX.md # 课件索引
materials/manifests/        # 脱敏文件清单
docs/series-plan-<key>.md   # 覆盖矩阵与分讲计划
outlines/<course>/          # 提纲 MD/PDF、报告和检查脚本
videos/complete/<course-key>/NN_topic/  # 每讲的源文件、音频、预览和成片
deliverables*/             # 可浏览交付包
logs/<key>/                 # 同步/公告/运行日志
```

`docs/xt-cli-commands.md`、`docs/style-bili.md` 等是可以复用的项目文档；新项目可把本 skill 的 `references/` 和 `scripts/` 复制进去。

## 阶段 0：环境与登录

1. 检查项目根、`AGENTS.md`、Python 环境和磁盘空间。
   ```bash
   pwd
   git rev-parse --show-toplevel 2>/dev/null || true
   free -h; df -h .
   ./bin/uv --version
   ./bin/uv run python -c "import manim, edge_tts, fitz, pypandoc; print('deps ok')"
   ```
2. 检查 xt-cli。登录状态读取可能依赖本机 XDG；在 DSH 沙盒中先按 `references/tooling-and-sandbox.md` 建立项目本地 `.xt-cli` 副本。健康检查以能读到文件清单为准：
   ```bash
   ./bin/xt files list --course <id> --json --no-cache | head -c 500
   ```
   不要用浏览器抓取；不要在命令、日志、manifest 或交付物里放 cookie、密码、验证码、指纹。不要执行作业提交或任何会改变网络学堂状态的命令。
3. 检查 Codex：
   ```bash
   codex --version
   CODEX_HOME="$PWD/.codex-home" codex login status
   ```
   在受限沙盒中按 `references/tooling-and-sandbox.md` 把 `~/.codex/auth.json` 与 `config.toml` 复制到项目 `.codex-home`（权限 `600`，`.gitignore`）。需要时安装 xt-cli 自带 skill，供 Codex 读取。
4. 检查渲染链：`ffmpeg`、`xelatex`、`Noto Sans CJK SC`、`Noto Serif CJK SC`。缺工具先解决环境，不要跳过渲染改用占位图。

## 阶段 1：同步全部非视频课件

先用文件清单摸清课程，不要下载视频，不要用 `files sync`。

```bash
mkdir -p materials/manifests logs/<key>
./bin/xt courses list --json --no-cache > logs/<key>/courses.json
./bin/xt files list --course <id> --json --no-cache > logs/<key>/files_list.json
./bin/xt files categories <id> --json --no-cache > logs/<key>/categories.json || true
./bin/uv run python scripts/sync_xt_courseware.py \
  --course-id <id> --folder <folder> --key <key>
```

`sync_xt_courseware.py` 只调用 `files list` 与逐文件 `files download`，跳过视频，保留类别目录，按 `raw_size` 校验，并写出脱敏 manifest。先跑 `--dry-run` 看将下载哪些文件。

同时保存公告（考试时间、地点、范围、作业与课程变更）：

- 先 `notices list --course <id> --json --no-cache`，把 id/title/时间留下；
- 对每一条用 `notices show <id> --course <id> --json --no-cache` 读取正文，摘录考试事实到 `materials/<folder>/NOTICES.md` 或项目笔记；
- 公告可能没有期末范围。**没有范围时写“未发布范围”，不要把期中范围、课程大纲或猜测当期末范围。**

## 阶段 2：提取文本与建立索引

```bash
./bin/uv run python scripts/prepare_courseware.py --folder <folder>
```

输出 `text/`、`text_manifest.json` 与 `INDEX.md`。文本保留 PAGE/SLIDE 编号；页/幻灯片编号从 1 开始。扫描型 PDF 会被标注；需要时看原始 PDF 的页面图像，不要凭空补字。先通读 `INDEX.md`、公告、每讲的标题与目录/小标题，再决定模块。对公式密集或解码异常的页面，回看 raw PDF 核对。**文件名/首页标题可能只覆盖第一个主题：请检查小节标题和末页，把同一文件里的 RNN、MC、DQN 等跨主题内容按知识归属分到视频和章节，并更新覆盖矩阵与提示词。**

文本缓存是导航，不是权威：引用时回到原始文件与页码核对。

## 阶段 3：覆盖规划

写 `<project>/docs/series-plan-<key>.md`，至少含：

1. 课程材料清单、通知/考试信息（标注日期与“未发布范围”）。
2. 覆盖矩阵：每一讲/每一模块 → 对应提纲章节 → 对应视频分讲（编号与标题）。
3. 分讲表：讲号、标题、必讲主题、至少 2 道例题的方向/来源、视觉化策略。
4. 每讲的声音（全系列一致）、语速（如 `-5%`）、目标时长（通常 6–10 分钟）、片名与成片文件名。
5. 风格要求：完整引用或链接到 `references/keysking-style.md`；若用户指定了参考视频/帧，记录来源与“不可复制素材”的限制。
6. 交付目录与命名。确有不适合做视频的模块（例如纯行政操作手册），写明原因；不能因为它们存在而漏掉考试内容。

集数由模块数决定：16 讲的课通常规划成 9–12 讲视频；小型课程可以 4–8 讲。任何合并都必须保持覆盖矩阵完整，不能只挑好讲的章节。

## 阶段 4：提纲

从 `templates/outline-new-prompt.md`（已有旧版时用 `templates/outline-revision-prompt.md`）生成一份课程专用提示词，保存到 `logs/<key>/prompt-outline.md`。Codex 会话的交付至少包括：

- `outlines/<course>/<course>_期末复习提纲.md`（若修订则加 `_修订版`）；
- 用 `md_to_pdf.py` 生成的同名 `.pdf`；
- `REPORT*.md`：材料来源、章节覆盖、例题清单、数值验证和未解决问题；
- 一个可复跑的题干/占位符检查脚本（例如 `check_stems.py`）和通过的输出；
- 提纲里的“配套 N 讲视频”导航表：讲号、标题、最终文件名。

要求：

- 所有内容有课件依据，使用课程术语和符号；公式结论给出条件。
- 每个一级章标题后紧接「本章关键概念」框（3–4 个概念，术语+定义+作用）；用结构化数据核对章节数，插入后重建 PDF 并查看是否缺字/溢出。完整步骤见 `references/keyconcepts.md`。
- 必要图示不能缺：自动控制按 `references/diagrams.md` 补实际框图；运筹学补图/网络/网络实例；人工智能原理补图、网格世界、卷积/注意力网格和神经网络结构。图必须自绘脚本化、使用本文真实数据、放在正文附近并有编号/题注/引用，不能用“文字描述已足够”或把所有图放附录。图示改造用 `templates/outline-diagrams-prompt.md` 驱动 Codex 实际修改。
- 若用户要求 3D：非线性规划用真实 3D 目标函数曲面叠加迭代点/路径（例 19/例 21），Lyapunov 部分用真实 3D 能量面 $V(x)$ 叠加数值积分状态轨线（例 13/附练 5）；使用项目 venv 的 Matplotlib 3D，检查视角/轴标签/遮挡/数值，不得用平面图或旋转 2D 图冒充。
- 每道例题前有完整 **题干**。例题编号稳定、可定位；需要重排时在报告说明。
- 至少每讲视频对应的主题都在提纲中有章节；典型情况下例题数量应明显多于视频中的两道，覆盖定义/计算/推导/比较题。
- 逐例用 Python 复算数字并构建断言；不能留下“显然”“略”“同上”“见课件”。
- PDF 生成后用 `scripts/qa_pdf.py` 与人工页面抽查：中文、公式、表格、页眉页脚、导航（TOC）和链接。
- 不想让后续视频依赖具体提纲例子时，可以在视频提示词中允许使用课件原题，但必须在视频里给出完整题干，并保持例题与提纲不矛盾。

提纲门禁：

- [ ] 每个例题/练习块（包括自测）前都有“题干”。
- [ ] 章首关键概念框齐全；没有以章末附录、术语表或只在 README 提过来替代。
- [ ] 没有占位符、没有以页码代替题干。
- [ ] 所有模块出现在覆盖矩阵并能在提纲中定位。
- [ ] PDF 能抽取文本，至少抽查 4 页含题干页面。
- [ ] 必要框图/图/网络/网格/神经网络结构已实际插入并有图号、题注、正文引用；PDF 图像数、页数/图片数断言、缺字和溢出检查通过。
- [ ] 报告和检查脚本落盘。

## 关键概念层（提纲章首与视频开头都强制）

这是硬要求，不是加分项。不要只在提纲补文字或只在视频补口头说明：

对**存量课程**补关键概念时，一律全量处理：现有 V 讲和提纲 C 个正式一级章都要覆盖（V/V、C/C），不能只改一讲或一章；原有的主体视频、完整题干、题目卡和数值验证必须保留。视频必须重新合成并真正修改最终 MP4，不能只生成一个旁挂的 intro 文件。

1. **视频概念数据**：每讲从本讲材料抽取 3 个概念，字段 `term` / `screen` / `speak`（见 `references/keyconcepts.md`）。每个概念写清定义、作用和边界，`screen` 约 40 个汉字，`speak` 1–2 句。
2. **提纲概念数据**：每章 3–4 个概念，字段 `term` / `definition` / `role`；标题必须与提纲原文一级标题逐字一致。在章标题后插入「本章关键概念」框，然后重建 PDF、重跑题干/数值/分页检查，更新报告页数。
   - 字段中的数学公式/上下标必须使用行内 LaTeX `$...$`（如 `$f_i(x)\le0$`、`$V=3x_1^2+4x_2^2$`），不能留下裸 `_`、`^`、`\`、Unicode 上下标；插入脚本保护数学片段，只转义数学之外文本。PDF 生成后要抽取/目检关键概念块，确认没有 `f_i`/`x^2` 这类未编译记号。
3. **视频段**：用 `scripts/kc_scene.py` 与 `scripts/build_keyconcept_intros.py` 生成每讲 `intro.mp4`（以及站点的较低码率版本）。开场要包含标题页、概念卡、回顾，音色/语速与主体一致，底部留字幕区。
4. **合并**：用 `scripts/combine_keyconcept_videos.py` 把 `intro.mp4` 与原主体优先用 concat copy 拼接（必须实际解码验证），并为每讲生成按 intro 时长偏移的合并 SRT。网页版用网页 intro + 网页主体，full 版用 full intro + 原主体。
5. **回填**：页面卡片与 manifest 的讲时长、总时长、提纲页数、README、报告、Release 文件与文件清单全部改成这次关键概念版的数字；旧版文档中的主体时码要标明“成片定位需加开场时长”，或直接更新时码。

门禁：每讲开头有实际可播放的关键概念段，每章开头有关键概念框；提纲 108 概念/27 章与视频 81 概念/27 讲的数量和覆盖必须一致；抽帧、完整解码、合并 SRT、页数和页面时长全部更新。

存量改造还要走完发布链：构造本地主交付包与独立页、重建 GitHub Pages、上传 Release 的完整版附件和 `ORIGINALS.md`，逐项核对站点大小、附件数量/大小、manifest 哈希、Range 和 Pages 构建结果；最后把新增的流程性要求写回 skill 及项目/用户安装副本和交付包内的 skill 副本。没有全链路核对时不得报告“已完成”。

## 阶段 5：视频生产

本工作流用**本地 Codex**逐讲生成。每讲建一个会话、一个输出目录，避免多个会话写同一目录。

1. 复制/填写 `templates/episode-prompt.md` 为 `logs/<key>/video-NN.md`，填全课程名、讲号、必讲主题、例题来源、输出目录、文件名、声音/语速、目标时长。**从第一轮就写风格要求**，不要等做完再返工。
2. 创建输出目录，并确保该讲没有另一个活跃写者。不要覆盖别人正在负责的目录。
3. 用已登录的 Codex 启动。示例（在 DSH 中请作为受管后台任务运行，不要同时开 16 个）：
   ```bash
   export PATH="$PWD/bin:$PATH" CODEX_HOME="$PWD/.codex-home"
   timeout 4200 codex exec \
     --ignore-user-config --skip-git-repo-check -C "$PWD" \
     --dangerously-bypass-approvals-and-sandbox \
     -c 'model="<available-model>"' -c 'model_reasoning_effort="high"' \
     -c 'approval_policy="never"' \
     -o "logs/<key>/video-NN-last.txt" \
     "$(cat logs/<key>/video-NN.md)" </dev/null \
     > "logs/<key>/video-NN.log" 2>&1
   echo "CODEX_EXIT:$?" >> "logs/<key>/video-NN.log"
   ```
   日志可能包含音频二进制与长输出，检查时用 `grep -a`/安全尾读，不要整段 `tail` 无过滤。
4. 同时运行的 Codex/Manim 数量控制在本机承受范围内（一般最多 6–8 个；之前 13 个同时渲染导致内存 14GB 用满和反复中断）。一次只启动一波；内存见 `free -h`，等一批退出再开下一批。
5. 每讲的目标产物必须包括：
   - `scenes.py`、`storyboard.json`、`narration.md`、`timeline.json`、`narration.srt`；
   - `audio/`、成片 `<course>_第NN讲_<title>.mp4` 和同名 `.srt`；
   - 关键概念段独立产物与源数据：概念 JSON、开场故事板/时间轴/字幕、intro.mp4 与合并 SRT；
   - `verify_examples.py`、`README.md`、`REPORT.md`；
   - `preview/stems/` 和 `preview/stems_contact.png`、至少 6 张关键帧；
   - README 中的“参考风格落地”一节和本讲完整题干来源。
6. 用项目公共脚本：`scripts/tts_sections.py` 生成分段音频/时间轴，`scripts/assemble_video.py` 合入音轨并烧录字幕。底部 `y < -2.55` 留字幕区。不要默默修改公共脚本；如必须调整编码预设，在讲目录提供适配脚本并在报告解释。最后把关键概念段接到主体开头，不要只生成一个独立 intro 文件。
7. 如果首轮视频已经完成但缺少风格要求，等会话结束后用 `codex exec resume <thread-id> "$(cat templates/style-revision-prompt.md)"` 做重设计，保留完整题干与原数值验证，重新渲染、重做 QA。不要只改色。
8. 如果一轮发现覆盖缺少模块，不把“已生成”当“已完成”；补讲/合并并更新系列计划。

## 阶段 6：质检

先读每讲 `REPORT.md`，再做独立核验。

### 视频

```bash
./bin/uv run python scripts/qa_video.py \
  "<final-1.mp4>" "<final-2.mp4>" ...
```

`qa_video.py` 检查分辨率、帧率、编解码、时长、音轨、完整解码并生成抽帧与 contact sheet。另做：

- [ ] 用 1920×1080 / 30 fps / H.264 + AAC 的实际数值核对，不只看文件扩展名。
- [ ] 成片最前确有关键概念段，3 个概念齐全；合并后 intro 与主体边界无解码错误；合并 SRT 偏移正确。
- [ ] 完整解码无错误；音轨可播放；音视频时长差在脚本允许范围。
- [ ] 字幕烧录且同名 `.srt` 存在；随机抽帧没有遮住题干/公式、没有截断、没有缺字。
- [ ] 打开 `preview/stems_contact.png` 逐题肉眼读题干，确认“条件、数据、初值、输入、所求”齐全；至少 2 道完整例题。
- [ ] 至少 6 张关键帧覆盖：骨架、流动信号/波形、实时实验台、逐格/逐行表、对比、题目卡。
- [ ] README 有“参考风格落地”；没有 keysking/STM32 标识、水印、角色或第三方素材/音频。
- [ ] `verify_examples.py` 通过；抽查数值。

### 提纲

```bash
./bin/uv run python scripts/qa_pdf.py \
  --pdf "outlines/<course>/<file>.pdf" --header "..." --title "..."
```

用脚本并人工抽查。检查每个例题的“题干”和视频导航表，核对覆盖矩阵；检查页码/幻灯片号引用是否能回到原文件。若公告没有范围，要在提纲与交付说明中明确写“未发布期末范围/以课程后续通知为准”。

关键概念检查：每个一级章标题后面是否都有「本章关键概念」框；概念数/章节数与数据一致；PDF 无缺字/溢出/越界；源码中不含被 Pandoc 误解释的未转义 `^`/`{}` 数学片段。

图示检查：按 `references/diagrams.md` 的课程清单检查所有必需图；每个图源文件存在并被 Markdown 引用；图的数据与例题一致，编号/题注/正文引用齐全；用 PyMuPDF 查图像数、页数、缺字、文字越界，并渲染含图页面抽查。3D 图还需确认真实 3D 曲面、真实迭代点/数值积分轨迹、视角/轴标签/遮挡可读。PDF 页数或图片数改变时同步报告、检查断言、页面和交付清单。

### 覆盖与交付

- [ ] 系列计划的每个模块都能在提纲和至少一讲视频里定位。
- [ ] 没有把未完成的讲次算进“已交付”。
- [ ] 文件夹命名、最终文件名和导航表一致。
- [ ] 交付索引中每个本地链接在最终目录存在。

## 阶段 7：交付包与浏览器打开

1. 新建或适配一个**项目级交付构造器**。`scripts/example_build_deliverables.py` 是上一个两门课包的完整实现，复用了 HTML、README、海报、题目卡、manifest 的生成逻辑；不要直接对另一组课程盲目运行它，先检查其中硬编码的课程数据。
2. 输出：
   - 每个课程一个目录：修订版/完整版提纲 PDF+MD、所有视频 MP4+SRT、封面、`第NN讲_题目卡.png`；
   - 根 `README.md`、`index.html`、`manifest.json`；
   - 索引页显示每个课程的 8/9/… 讲、时长、例题覆盖、提纲页数和完整题干块数。
3. 索引必须用相对路径，并在最终目录内通过链接检查；不要使用 DSH 侧栏预览来判断链接是否工作。
4. 启动只读本机服务（支持 Range）：
   ```bash
   python3 scripts/serve_deliverables.py --directory deliverables --port 8765
   ```
   具体端口避免撞车。验证：
   ```bash
   curl -sS -o /dev/null -w '%{http_code} %{content_type}\n' http://127.0.0.1:8765/
   curl -sS -D - -o /dev/null -H 'Range: bytes=0-99' http://127.0.0.1:8765/<urlencoded-video>
   ```
   需要 `200 text/html`、`206 video/mp4` 或 `200 application/pdf`。把实测 URL 放进最终答复。若用后台任务管理服务，任务要一直运行到交付。
5. 更新项目 `AGENTS.md`/`README.md` 的当前交付说明，保留旧版归档。

## 阶段 8：清理与最终答复

- 删除项目内 `.xt-cli/`、`.codex-home/`、临时会话/队列、下载的参考视频和不需要的缓存；保留输出、报告、题干预览和必要音频中间件。
- 最终答复中说明：skill 的名称与安装位置；完整视频/提纲链接；覆盖内容；题干与数值核验；风格落地；实际启动的本地 HTTP 地址；考试范围信息及限制；任何未完成项（不得隐瞒）。
- 不要声称“全部完成”除非完成矩阵与 QA 都通过。
