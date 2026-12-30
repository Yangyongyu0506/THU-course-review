# 关键概念开场与提纲章首框（强制）

每一讲视频和每一份提纲都必须有显式关键概念说明。不能把改造停在 README、计划或聊天说明里；最终视频、SRT、提纲 PDF、页面和清单都要同步。

## 1. 数据结构

约定放在 `docs/keyconcepts/raw/`：

### 视频：`video-<key>.json`

```json
{
  "course": "课程名",
  "videos": [
    {
      "number": "01",
      "folder": "01_xxx",
      "title": "本讲标题",
      "key_concepts": [
        {"term": "概念 1", "screen": "画面上的一句话定义", "speak": "口播 1–2 句"},
        {"term": "概念 2", "screen": "…", "speak": "…"},
        {"term": "概念 3", "screen": "…", "speak": "…"}
      ]
    }
  ]
}
```

- 每讲恰好 3 个概念；`screen` 建议不超过约 40 个汉字，`speak` 40–85 个汉字、以 1–2 句讲清定义/作用/边界。
- 视频段的主题与顺序必须和讲内材料一致。不要写未经课件支持的“考试范围”或“必考”结论。
- 先生成数据并校验（讲数、每讲 3 条、标题/文件夹与 `videos/complete/` 对照），再做 TTS 和渲染。

### 提纲：`outline-<key>.json`

```json
{
  "course": "课程名",
  "chapters": [
    {
      "order": "01",
      "heading": "# 01　章标题（必须与提纲原文逐字一致，含全角空格）",
      "key_concepts": [
        {"term": "概念 1", "definition": "定义/边界", "role": "作用/用途"},
        {"term": "概念 2", "definition": "…", "role": "…"},
        {"term": "概念 3", "definition": "…", "role": "…"},
        {"term": "概念 4", "definition": "…", "role": "…"}
      ]
    }
  ]
}
```

- 每章 3–4 个；现有项目的题型采用每章 4 个。
- `heading` 用于定位插入点，必须与 Markdown 一级标题完全一致。自动控制/运筹的标题用 `# 01　`，AI 用 `# 第 0 章　`，不要混用。
- `definition` 写术语定义与适用边界，`role` 说明为什么它在本章重要。

## 2. 提纲插入

使用 `scripts/insert_outline_keyconcepts.py`（复制到项目后按实际三份提纲、数据路径与标题格式修改 `TARGETS`）：

```bash
./bin/uv run python scripts/insert_outline_keyconcepts.py
```

规则：

- 每个一级章标题之后紧接插入块，形式为：

  ```markdown
  > **本章关键概念**
  >
  > - **术语**：定义。 **作用：**作用。
  ```

- 不要改成独立的章末附录或目录中的新章节；要求是“每章开头”。
- 插入前对数据做 Markdown/LaTeX 安全处理，写完 PDF 后检查：
  - 普通 Unicode 希腊字母/数学符号在默认 Latin Modern 正文里会缺字。`insert_outline_keyconcepts.py` 把常用符号替换为 `$...$` 数学片段，并转义 Markdown/LaTeX 特殊字符：反斜杠、`*`、`_`、`<`、`>`、`[`、`]`、竖线、反引号、`$`、`~`、`^`、`{`、`}`、`&`、`%`、`#`。
  - 含 `^`、`{}`、`_` 的公式文本必须转义；否则 Pandoc/LaTeX 会报 `Missing $` 或把公式拆坏。
  - Pandoc 的 `$...$` 关闭符后面紧跟数字时不会识别为数学，必要时在行内公式后补一个空格（脚本中已用正则处理）。
  - `md_to_pdf.py` 给 `quote` 环境加 `\sloppy` 可减少公式溢出；不要用 `\newunicodechar` 把数学字符逐个塞进拉丁正文，容易与 xeCJK 和数学环境冲突。
- 重建 PDF 后检查 `\x00`/U+FFFD/U+FFFF、文字块越界和章节数；更新 `REPORT*.md` 页数与检查结果（旧的逐页记录要注明增补日期，避免把旧页数当现状）。
- 3 份提纲共 27 章；本项目关键概念增补后（2026-12-29）为 130 → 157 页（43 / 53 / 61）；两轮图示增补后（2026-12-30）当前为 168 页（43 / 61 / 64）。

## 3. 视频关键概念段

参考实现由三部分组成：

1. `scripts/kc_scene.py`：Manim 1080p30 场景。读取 `KC_SPEC`（课程、讲号、标题、三个概念、accent 色）和 `KC_TIMELINE`，绘制章首标题页、三张概念卡、末尾回顾页，并留出底部字幕区。场景需要按每讲的概念数适配。
2. `scripts/build_keyconcept_intros.py`：读 `video-<key>.json`，按课程选择声音（自控/运筹/AI 各用自己的固定音色与 `-5%` 速率），生成:
   - `storyboard.json` → `scripts/tts_sections.py` 的 `audio/{narration.wav,narration.srt,timeline.json}`；
   - `spec.json` → Manim `kc_scene.py` 渲染无声视频；
   - 公共 `scripts/assemble_video.py` 合音轨并烧录字幕，输出每讲 `intro.mp4`；
   - 另外输出网页压缩版 `intro_web.mp4`（本项目用 CRF 22、1080p H.264 + AAC 128k，用于站点）。
3. `scripts/combine_keyconcept_videos.py`：把每讲 `intro.mp4` 与原主体 `videos/complete/...` 用 ffmpeg concat demuxer 无损拼接，同时生成合并 SRT；为网页版再生产一份 `web/` 输出。它在本项目中还写死了 Three-course 目录名和站点路径，复制后要按新项目改 `GROUPS`、`SITE` 与 main-file 查找规则。

关键细节：

- **无损拼接**：两段文件分辨率、帧率、编码、音频参数一致时用 `-f concat -safe 0` 加 `-c copy`；不同 profile/level 拼接后必须抽帧完整解码，不能只跑 ffprobe。
- **SRT**：关键概念段和主体各自有 SRT。合并时主体所有时间加“intro 文件的实际时长”，重新编号、排序。full 和 web 的 intro 时长可能差几毫秒，分别生成两份 sidecar。
- **成片**：开头必须真的有关键概念段，而不是只加在另一文件或 README。页面卡片/清单显示新总时长。
- **声音**：沿用主体音色与速率，不能突然换声音。概念段也用同一字幕字号/下边距（本项目按课程沿用 16/16、17/14、19/14 的公共脚本参数）。
- **抽样 QC**：至少检查开场标题、三个概念卡和末屏，确认无文字裁切/缺字、画面留出字幕区；检查 intro.mp4 的时长、音频可播放。
- **时间轴回填**：合并后生成完整 SRT；旧的制作记录保留原主体时码时要加“成片定位请加开场时长”的说明。页面和清单用新总时长。

推荐命令（按项目实际路径调整）：

```bash
./bin/uv run python scripts/build_keyconcept_intros.py --group <group> --number <NN>
./bin/uv run python scripts/combine_keyconcept_videos.py
```

## 4. 验证清单

- [ ] 每讲、每章各有数据；视频恰好 3 个概念，提纲每章 3–4 个。
- [ ] 所有视频成片开头有关键概念段；所有提纲一级章标题后有“本章关键概念”框。
- [ ] 提纲首页章节数/目录页/页数与报告一致，PDF 无缺字/溢出/越界。
- [ ] 合并后的 full/web 成片都完整解码通过；intro 和主体边界抽帧正常；音轨可播放。
- [ ] SRT 的合并时间轴正确，full/web 用各自 intro 时长偏移。
- [ ] 页面卡片、manifest、README、outline report 和 releases 的页数/时长/哈希全部更新。
- [ ] 不把旧主体时码的逐页报告谎称为新布局报告；用增补说明或在标题下注明“保留增补前记录”。

## 5. 存量课程全量补齐（硬性）

这条用于“已有课程，要求所有视频和所有提纲都补关键概念”的改造任务：

- **范围全量**：先盘点现有 V 讲与提纲 C 个正式一级章，逐项列出覆盖表；目标是 V/V、C/C。不得只挑少数讲/章做样例，也不得用“内容较多”为由删讲、删章或省略部分。
- **位置固定**：视频在每讲最前面；提纲在每个一级章标题之后。两者都要有，不得互斥替代。
- **视频是真实修改**：用独立开场渲染、口播、烧录字幕与原主体合并，最终成片 MP4 必须包含关键概念段；不能只是新增 README/提纲文字，也不能只留一个不属于成片的 `intro.mp4`。原主体画面/讲解、完整题干、题目卡和数值验证保留。
- **提纲是真实修改**：源 Markdown 逐章插入章首框并重建 PDF；页数、目录/章节、题干与数值检查全部重跑。不要只改标题或 README。
- **全链路发布**：合并 SRT（按实际 intro 时长偏移）、总时长、页面卡片 → README/manifest → 本地主包与独立页 → GitHub Pages → Release 的完整视频附件、`ORIGINALS.md` 与文件清单。任何一环仍在增补前都不算完成。
- **可验证的完成定义**：报告 V/V、C/C 和概念总数；列出站点体积、Release 附件数量/大小、完整解码结果、SRT 偏移、PDF 页数与覆盖检查。网页视频的 Range 与 PDF Content-Type 用实际 URL 验证，Pages 构建必须成功。
- **skill 回写**：本次用户要求的流程规则（全量、片头、真实 MP4、章首框、发布链同步、skill 更新）要写入本 skill 的规则/检查表/模板，并同步到项目/用户安装目录和主包、独立页、站点中的 skill 副本。

本项目 2026-12-30 两轮图示增补后的回归基准：27 个视频（81 个视频概念）、27 个正式提纲章（108 个提纲概念）、提纲 43/61/64 页（共 168 页）、72 张自绘图（自控 19、运筹 31、AI 22；其中 7 张 3D）、总时长 4:38:49；54 个合并成片（27 full + 27 web）均完整解码通过，27 个视频对应的完整版和网页版目标全部达到。关键概念增补时的 157 页已验证通过，随后按要求加入图示与 3D 图。
