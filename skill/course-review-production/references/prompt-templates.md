# 提示词装配规则

模板在 `templates/`。把占位符全部替换成实际值，复制到项目的 `logs/<key>/`（或团队约定位置）后再交给 Codex。不要直接把带 `<...>` 的模板原文丢给模型。

## 使用哪个模板

| 场景 | 模板 |
|---|---|
| 首次创建一整门课的提纲 | `templates/outline-new-prompt.md` |
| 已有提纲，需要补全每题题干/修订章节 | `templates/outline-revision-prompt.md` |
| 已有提纲，用户要求增加框图/图/网络/网格/神经网络结构 | `templates/outline-diagrams-prompt.md` |
| 新建一讲视频 | `templates/episode-prompt.md` |
| 该讲已经做完，但视觉风格不到位 | `templates/style-revision-prompt.md` |
| 写系列覆盖计划和分讲表 | `templates/series-plan-template.md` |
| 故事板结构实例 | `templates/storyboard.example.json` |

## 必须填写的变量

| 占位符 | 含义 | 注意 |
|---|---|---|
| `{{COURSE_NAME}}` | 中文课程名 | 与网络学堂一致 |
| `{{COURSE_KEY}}` | 短英文 key，如 `ai`、`auto`、`or` | 用于路径和日志 |
| `{{COURSE_FOLDER}}` | `materials/` 下的课程目录名 | 例如 `人工智能原理` |
| `{{COURSE_ID}}` | 网络学堂课程 ID | 从 `courses list` 取得 |
| `{{EPISODE_NUMBER}}` | 两位讲号 | 如 `03` |
| `{{EPISODE_TITLE}}` | 讲标题 | 与分讲表一致 |
| `{{OUTPUT_DIR}}` | 该讲输出目录 | 如 `videos/complete/ai-principles/03_csp_games/` |
| `{{FINAL_FILENAME}}` | 成片文件名 | 与导航表、交付脚本一致 |
| `{{VOICE}}` | edge-tts 音色 | 全系列保持一致 |
| `{{RATE}}` | 语速 | 推荐 `-5%` |
| `{{TARGET_DURATION}}` | 目标时长 | 结合主题密度，不要逐讲盲目复制 |
| `{{TOPICS}}` | 该讲必讲主题 | 从覆盖矩阵逐条复制，不能只写“相关章节” |
| `{{SOURCE_FILES}}` | 讲义/课件/题目来源 | 写清文件名和页码范围/幻灯片编号 |
| `{{EXAMPLE_DIRECTIONS}}` | 至少 2 道例题的方向/来源 | 必须让题目卡能自足，不能只给页码 |
| `{{STYLE_GUIDE_PATH}}` | 风格规范路径 | 通常项目内复制后的 `docs/style-bili.md` 或 skill 的 `references/keysking-style.md` |
| `{{STYLE_EXAMPLES}}` | 风格样例图路径 | 本 skill 的 `assets/style_examples.jpg`，或项目中自己的成片样例 |
| `{{MIN_EXAMPLES}}` | 提纲或视频至少需要的完整例题数 | 视频至少 2；提纲通常更多 |
| `{{N_EPISODES}}` | 视频集数 | 与最终交付导航表一致 |
| `{{CHAPTER_OUTLINE}}` | 提纲章节计划 | 包含所有模块，不能只列前几章 |
| `{{DEPTH_GUIDANCE}}` | 篇幅/深度要求 | 以覆盖和可读为准，不盲目追求页数 |
| `{{VIDEO_NAV_TABLE}}` | 配套视频导航表 | 课程系列的讲号、标题、文件名 |
| `{{OUTLINE_MD}}` | 提纲 Markdown 输出路径 | 新/修订版命名一致 |
| `{{OUTLINE_PDF}}` | 提纲 PDF 输出路径 | 与 MD 同名 `.pdf` |
| `{{OUTLINE_REPORT}}` | 提纲报告路径 | 含覆盖、题干、数值、页数检查 |
| `{{OLD_OUTLINE}}` / `{{OLD_REPORT}}` | 修订前的旧稿与旧报告 | 只读，不修改 |
| `{{PROJECT_ROOT}}` | 项目根目录 | 图片路径相对该目录 |
| `{{CURRENT_PAGES}}` / `{{CURRENT_IMAGE_COUNT}}` | 改造前的 PDF 页数和图像数 | 便于核对增图后的变化 |
| `{{DIAGRAM_REQUIREMENTS}}` | 本课程必须补的图示清单 | 写具体章节、例题、图/网络/网格/结构，不能只写“多画图” |
| `{{DRAW_SCRIPT}}` | 生成脚本路径 | 保存在提纲目录下 |
| `{{FIGURES_DIR}}` | 图片目录 | 如 `outlines/运筹学/figures` |
| `{{PDF_COMMAND}}` | 重建 PDF 的完整命令 | 复制项目实际 md_to_pdf 命令 |
| `{{CHECK_SCRIPT}}` | 题干/页数检查脚本路径 | 增图后更新页数/图片数断言 |

## 写法

1. **先给覆盖清单。** “必须覆盖”用可核对的项目符号写出每个知识点；不要用“例如/等等”代替清单。知识边界和符号以指定课件页面为准。
2. **给例子出处。** 告诉 Codex 具体读哪些文件、哪些页/幻灯片；但要求它在视频/提纲中重新写完整题干，不能复制一个缺条件的课件截图了事。
3. **把风格要求放在第一轮。** 不要把风格留到“以后再改”。在 episode 模板末尾保留风格段；对整门课，先复制一份风格规范到项目 docs，明确路径。
4. **要求证据落盘。** 让 Codex 写 `README`、`REPORT`、验证脚本、题目卡和关键帧；若它只交了一段旁白或几张草图，视为未完成。
5. **限制写入范围。** 明确“只写本讲/本任务目录”，避免并行会话互相覆盖。
6. **最后回复格式。** 要求用 8–12 行中文列出：生成文件、时长、例题数、检查结果、剩余问题。这样主控能快速决定是否需要 resume。

## 视频风格段（务必保留）

可直接放进 episode prompt 的末尾：

```text
【视觉风格：强制】先读 {{STYLE_GUIDE_PATH}} 和 {{STYLE_EXAMPLES}}。
必须采用：黑底、高饱和扁平色块、角色固定颜色、从简单到复杂的示意骨架、
沿导线/网络/数据流移动的信号、示波器式实时实验台、逐格/逐行/逐节点揭示、
至少一次左右/前后对比、放大特写、左上概念小地图或进度条、大号关键词。
每讲至少 6 张关键帧并保存 preview/；至少一处连续参数变化导致数字/曲线/表格同步更新。
不得只摆公式；不得复制 keysking/STM32 的 logo、水印、角色、封面、素材或音频。
README 必须有一节“参考风格落地”，逐条给出时间点/截图。
```

视频题干预览必须保存 `preview/stems_contact.png`；旁白要读完整题干，不得只说“见课件”。

## 关键概念段（强制）

- 所有 `outline-new-prompt.md` / `outline-revision-prompt.md` 已要求在每个一级章标题后插入 3–4 个关键概念（术语、定义、作用）的章首框。给主控变量时，如有既存 `docs/keyconcepts/raw/` 数据，要明确路径和章标题核对要求。
- 关键概念的数学公式必须用 `$...$` 行内 LaTeX；提示词要明确“不留下裸 `_`/`^`/`\`”，并在 PDF 生成后抽取/目检 KKT、Lyapunov 等下标密集块；`term` 只在确有数学记号时使用数学模式。
- 所有 `episode-prompt.md` 已要求成片最前有 3 个概念的开场段（画面、口播、烧录字幕），并使用与主体一致的音色/语速。若由主控统一后处理开场，也要把 3 个概念交给该流程，并在最终成片验证，而不是只在 README 留术语。
- 不要把概念段放到片尾，不要只做独立 intro 文件；合并后的成片和 SRT 必须包含它。数据结构、脚本和检查见 `references/keyconcepts.md`。
- 存量课程改造的提示词必须写明“全部 V 讲、全部 C 章”的覆盖范围，并要求实际修改最终 MP4、重建 PDF、同步 GitHub Pages/Release 和 skill 副本；不要只发一个样例提示词。

## 提纲图示（强制）

- 所有 `outline-new-prompt.md` / `outline-revision-prompt.md` 都已要求提纲按课程类型画必要的框图/图/网络图/网格/神经网络结构；给主控变量时要写清当前页数、已有图片、图目录、可用工具和课程必须覆盖的图示清单。
- 用户说“提纲不够直观”或明确要求补图时，使用 `templates/outline-diagrams-prompt.md`；这是让 Codex 实际修改 MD、生成图片、重建 PDF 的提示词，不是“描述应该补哪些图”的咨询。
- 图示要求不能只写在 prompt 里：必须检查实际 PNG、Markdown 嵌入、PDF 图像数、页数、题注/引用和检查脚本。详见 `references/diagrams.md`。
- 若用户要求“驱动 Codex 完成”，只运行本地 Codex 并把提示词交给它；完成后检查产物，不接受只有口头汇报或只改了说明文档。
- 若用户要求 3D（非线性优化的目标函数面/迭代，Lyapunov 的能量面/状态轨线），prompt 里必须写清：真实公式、3D 曲面、真实迭代或数值积分、视角/轴标签/图例/遮挡检查、3D 文件与脚本路径；工具用项目 venv 既有 Matplotlib 3D，不能用旋转 2D 图替代。

## 修订提示词的额外规则

- 要求先读现有视频的 `README.md`、`REPORT.md`、`scenes.py`、`storyboard.json`、`verify_examples.py`，保留已有完整题干和数值验证。
- 只允许改该讲目录；如果公共脚本需要改动，另写局部适配文件并解释。
- 要求重新渲染、重新烧字幕、重新做完整解码和抽帧，而不是只更新 README。
- 如果原会话仍可恢复，可在其结束后 `codex exec resume <thread-id> "$(cat <style-prompt>)"`；新会话也可以，但要在 prompt 中说明继承已有内容和目录。
- 不要重复排队同一风格消息；运行中的单轮 `codex exec` 不会中途消费它。
