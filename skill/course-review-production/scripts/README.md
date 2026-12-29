# scripts

这些脚本已在 2026 年的两门课项目中实际使用。除 `example_build_deliverables.py` 外，其余脚本与课程内容基本无关。

| 脚本 | 用途 |
|---|---|
| `sync_xt_courseware.py` | 用 `xt-cli files list` 逐文件下载全部非视频课件，跳过视频，写脱敏 manifest，校验大小。先用 `--dry-run`。 |
| `prepare_courseware.py` | 从 `materials/<folder>/raw/` 抽取 PDF/PPTX 逐页文本到 `text/`，生成 `INDEX.md` 与 `text_manifest.json`；标注扫描件。 |
| `tts_sections.py` | storyboard.json → 分段 edge-tts MP3/WAV、`narration.wav`、`narration.srt`、`timeline.json`。 |
| `assemble_video.py` | 合并无声 Manim 视频、旁白、烧录字幕，输出 MP4 + SRT。 |
| `md_to_pdf.py` | Pandoc + xelatex 生成带页眉/目录/彩色标题的中文 PDF。 |
| `qa_video.py` | ffprobe/ffmpeg 检查分辨率、帧率、编码、音轨、解码与抽帧，写 `video_checks.json`。 |
| `qa_pdf.py` | 检查 PDF 页数、字体缺字、越界文本和图片，输出报告。 |
| `serve_deliverables.py` | 只读本机 HTTP 服务，支持 Range（视频拖动）与正确 MIME；默认端口 8765。 |
| `example_build_deliverables.py` | 上一个项目的完整交付构造器：复制课程/视频/提纲、生成封面与题目卡、index.html、README 和 manifest。它硬编码了两个课程的数据，使用前改成你的课程结构。 |

运行方式（在项目根）：

```bash
./bin/uv run python scripts/sync_xt_courseware.py --help
./bin/uv run python scripts/prepare_courseware.py --help
./bin/uv run python scripts/tts_sections.py --help
./bin/uv run python scripts/assemble_video.py --help
./bin/uv run python scripts/md_to_pdf.py --help
./bin/uv run python scripts/qa_video.py --help
./bin/uv run python scripts/qa_pdf.py --help
python3 scripts/serve_deliverables.py --help
```

依赖：Python 侧见 `../assets/pyproject.example.toml`；系统侧需要 ffmpeg、xelatex、Noto CJK 字体。

注意：

- `sync_xt_courseware.py` 不调用 `files sync`，不会下载课程视频。
- `serve_deliverables.py` 默认使用项目根的 `deliverables/`；交付另一个目录时传 `--directory`。
- 如果沙盒不能使用默认 xt-cli XDG 状态，按 `../references/tooling-and-sandbox.md` 配置项目 `.xt-cli` 副本和包装器。
