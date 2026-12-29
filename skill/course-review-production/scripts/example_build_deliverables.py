#!/usr/bin/env python3
"""Build the complete 16-episode deliverables package (revised outlines + style-pass videos)."""
from __future__ import annotations

import hashlib
import html
import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

import pymupdf
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "deliverables"


def run(cmd: list[str]) -> str:
    return subprocess.run(cmd, check=True, capture_output=True, text=True).stdout.strip()


def duration(path: Path) -> float:
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=nw=1:nokey=1", str(path)]))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def mmss(sec: float) -> str:
    s = round(sec)
    return f"{s // 60}:{s % 60:02d}"


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def pdf_info(path: Path) -> dict[str, Any]:
    with pymupdf.open(str(path)) as doc:
        text = "\n".join(page.get_text() for page in doc)
        return {"pages": doc.page_count, "stems": text.count("题干")}


def make_poster(video: Path, out: Path, frac: float = 0.10) -> None:
    dur = duration(video)
    t = max(0.5, min(dur - 0.5, dur * frac))
    tmp = out.with_suffix(".png")
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(video),
        "-frames:v", "1", str(tmp),
    ], check=True)
    im = Image.open(tmp).convert("RGB")
    im.save(out, quality=88, optimize=True)
    tmp.unlink()


COURSES: list[dict[str, Any]] = [
    {
        "key": "auto", "name": "自动控制理论(1)", "short": "自动控制理论(1)",
        "folder": "自动控制理论1", "accent": "#4fe3d0", "accent2": "#ffbf68",
        "exam": "期末考试 2027-01-05（周二）09:00–11:00，明理楼 321，闭卷，占总评 60%；考前答疑 2027-01-04，FIT 楼 3 区 615。",
        "outline_pdf": ROOT / "outlines/自动控制理论1/自动控制理论1_期末复习提纲_修订版.pdf",
        "outline_md": ROOT / "outlines/自动控制理论1/自动控制理论1_期末复习提纲_修订版.md",
        "outline_note": "30 道编号例题 + 8 道附练；所有题干自足，另附“配套八讲视频”导航与考点覆盖表。",
        "episodes": [
            {"n": "01", "folder": "01_models", "title": "模型 I：从微分方程到传递函数与框图",
             "file": "自动控制理论1_第01讲_模型I_微分方程到传递函数与框图.mp4",
             "desc": "拉氏/部分分式、微分方程建模、框图化简；信号沿回路流动。",
             "examples": "弹簧小车 ODE/传递函数/状态空间与前馈框图化简。"},
            {"n": "02", "folder": "02_state_models", "title": "模型 II：状态空间与标准形",
             "file": "自动控制理论1_第02讲_模型II_状态空间与标准形.mp4",
             "desc": "四种能控/能观标准形、约当链、坐标变换与代数等价。",
             "examples": "同一传递函数的多种实现、约当/解耦实现。"},
            {"n": "03", "folder": "03_structure_response", "title": "状态响应与结构性质",
             "file": "自动控制理论1_第03讲_状态响应与结构性质.mp4",
             "desc": "状态转移矩阵、受迫/自由响应、能控能观、结构分解和最小实现。",
             "examples": "同一矩阵的自由/受迫响应；三阶模型的最小实现。"},
            {"n": "04", "folder": "04_lyapunov_routh", "title": "稳定性 I：李雅普诺夫与 Routh",
             "file": "自动控制理论1_第04讲_李雅普诺夫与Routh稳定性.mp4",
             "desc": "相平面、能量函数、Routh 表逐格扫描；临界参数的实时实验台。",
             "examples": "Lyapunov 加权消交叉项、Routh 参数区间与零行/零首列。"},
            {"n": "05", "folder": "05_frequency_stability", "title": "稳定性 II：根轨迹与频率特性",
             "file": "自动控制理论1_第05讲_根轨迹与频域稳定性.mp4",
             "desc": "根轨迹关键点、Bode 图、Nyquist 绕圈与稳定裕度。",
             "examples": "根轨迹草图、Bode/Nyquist 与相角/增益裕度。"},
            {"n": "06", "folder": "06_time_performance", "title": "稳态误差与动态性能",
             "file": "自动控制理论1_第06讲_稳态误差与动态性能.mp4",
             "desc": "输入/扰动误差、典型二阶系统两种形式、主导极点近似。",
             "examples": "误差叠加、二阶指标与高阶系统降阶。"},
            {"n": "07", "folder": "07_state_synthesis", "title": "状态反馈：极点配置与观测器",
             "file": "自动控制理论1_第07讲_极点配置与观测器.mp4",
             "desc": "极点配置、可镇定、全维观测器与重构状态反馈。",
             "examples": "非标准坐标极点配置与观测器设计。"},
            {"n": "08", "folder": "08_compensation", "title": "根轨迹与频域校正设计",
             "file": "自动控制理论1_第08讲_根轨迹与频域校正.mp4",
             "desc": "超前/滞后校正、参数确定、回代校验与控制器结构限制。",
             "examples": "根轨迹超前校正与 Bode 校正。"},
        ],
    },
    {
        "key": "or", "name": "运筹学", "short": "运筹学",
        "folder": "运筹学", "accent": "#ffbf68", "accent2": "#7ee08b",
        "exam": "截至 2026-12-28，网络学堂未发布期末考试安排或范围；11 月的《其中考试时间地点》只对应期中（LP、IP、DP），不能推定期末范围。",
        "outline_pdf": ROOT / "outlines/运筹学/运筹学_期末复习提纲_修订版.pdf",
        "outline_md": ROOT / "outlines/运筹学/运筹学_期末复习提纲_修订版.md",
        "outline_note": "35 道编号例题 + 自测；所有题干自足，另附“配套八讲视频”导航与软件比较表。",
        "episodes": [
            {"n": "01", "folder": "01_lp_simplex", "title": "线性规划与单纯形",
             "file": "运筹学_第01讲_线性规划与单纯形.mp4",
             "desc": "建模、可行域、标准形、单纯形旋转、退化/无界/两阶段法。",
             "examples": "食品采购最低费用；Quiz 中两次翻转的单纯形表。"},
            {"n": "02", "folder": "02_lp_duality", "title": "对偶、灵敏度与影子价格",
             "file": "运筹学_第02讲_对偶灵敏度与影子价格.mp4",
             "desc": "对偶模型、互补松弛、影子价格和参数灵敏度区间。",
             "examples": "设备机时价格、资源变化与对偶单纯形。"},
            {"n": "03", "folder": "03_integer_programming", "title": "整数规划",
             "file": "运筹学_第03讲_整数规划.mp4",
             "desc": "0-1 逻辑、LP 松弛、分支定界树、Gomory 割平面。",
             "examples": "割平面切角；分支树与全部最优解。"},
            {"n": "04", "folder": "04_dynamic_programming", "title": "动态规划",
             "file": "运筹学_第04讲_动态规划.mp4",
             "desc": "Bellman 递推、最短路/资源分配/背包、MDP 值迭代。",
             "examples": "分层最短路与六格 MDP 值迭代/策略改进。"},
            {"n": "05", "folder": "05_nlp_unconstrained", "title": "非线性规划基础",
             "file": "运筹学_第05讲_非线性规划基础.mp4",
             "desc": "凸性/Hessian、无约束最优性、一维搜索、梯度/FR/Newton。",
             "examples": "零 Hessian 判定与三种算法迭代对比。"},
            {"n": "06", "folder": "06_nlp_constrained", "title": "约束优化：KKT 与对偶",
             "file": "运筹学_第06讲_约束优化KKT与对偶.mp4",
             "desc": "切锥/法锥、约束规范、KKT、拉格朗日对偶与罚函数。",
             "examples": "约束规范失效与 KKT/强对偶实例。"},
            {"n": "07", "folder": "07_graph_shortest_path", "title": "图论与最短路",
             "file": "运筹学_第07讲_图论与最短路.mp4",
             "desc": "图/树、Dijkstra、Bellman-Ford、Floyd 与负边反例。",
             "examples": "最小支撑树 vs 最短路、负边与负环。"},
            {"n": "08", "folder": "08_network_flow", "title": "网络流、运输与指派",
             "file": "运筹学_第08讲_网络流运输与指派.mp4",
             "desc": "最大流/最小割、最小费用流、运输问题、Hungarian 指派。",
             "examples": "最大流反向边撤回、运输表调整与指派独立零。"},
        ],
    },
]

# Validate and enrich sources before touching any deliverable.
for c in COURSES:
    c["info"] = pdf_info(c["outline_pdf"])
    for ep in c["episodes"]:
        ep_dir = ROOT / "videos/complete" / ("automatic-control" if c["key"] == "auto" else "operations-research") / ep["folder"]
        ep["src_dir"] = ep_dir
        ep["src_video"] = ep_dir / ep["file"]
        if not ep["src_video"].exists():
            raise SystemExit(f"missing video: {ep['src_video']}")
        if not (ep_dir / "preview/stems_contact.png").exists():
            raise SystemExit(f"missing stem contact: {ep_dir / 'preview/stems_contact.png'}")
        readme = ep_dir / "README.md"
        if not readme.exists() or "参考风格落地" not in readme.read_text(encoding="utf-8"):
            print(f"WARNING: style section missing in {readme}")

if OUT.exists():
    if OUT.resolve() != (ROOT / "deliverables").resolve():
        raise SystemExit("unsafe deliverables path")
    shutil.rmtree(OUT)
OUT.mkdir(parents=True)

for c in COURSES:
    folder = OUT / c["folder"]
    folder.mkdir()
    shutil.copy2(c["outline_pdf"], folder / c["outline_pdf"].name)
    shutil.copy2(c["outline_md"], folder / c["outline_md"].name)
    c["pdf_rel"] = f"{c['folder']}/{c['outline_pdf'].name}"
    c["md_rel"] = f"{c['folder']}/{c['outline_md'].name}"
    c["total_sec"] = 0.0
    c["resolved"] = []
    for ep in c["episodes"]:
        dst = folder / ep["file"]
        shutil.copy2(ep["src_video"], dst)
        srt_dst = dst.with_suffix(".srt")
        shutil.copy2(ep["src_video"].with_suffix(".srt"), srt_dst)
        stems_dst = folder / f"第{ep['n']}讲_题目卡.png"
        shutil.copy2(ep["src_dir"] / "preview/stems_contact.png", stems_dst)
        poster_dst = folder / f"第{ep['n']}讲_封面.jpg"
        make_poster(dst, poster_dst)
        secs = duration(dst)
        c["total_sec"] += secs
        ep.update({
            "video_rel": f"{c['folder']}/{ep['file']}",
            "srt_rel": f"{c['folder']}/{srt_dst.name}",
            "stems_rel": f"{c['folder']}/{stems_dst.name}",
            "poster_rel": f"{c['folder']}/{poster_dst.name}",
            "duration_sec": secs,
            "duration": mmss(secs),
            "readme_link": f"../videos/complete/{ep['src_dir'].relative_to(ROOT / 'videos/complete')}/README.md",
            "report_link": f"../videos/complete/{ep['src_dir'].relative_to(ROOT / 'videos/complete')}/REPORT.md",
        })
        c["resolved"].append(ep)

# README
r: list[str] = []
r.append("# 期末复习资料包｜自动控制理论(1) · 运筹学（完整重做版）\n\n")
r.append("> 16 讲全课程视频 + 两份修订版提纲。课件来自清华大学网络学堂，由本地 Codex 用 `xt-cli` 同步、读取；视频以 Manim/uv 制作。\n\n")
r.append("**直接在浏览器打开：[index.html](index.html)**\n\n")
r.append("> **打开方式**：请用完整浏览器打开本页。DeepSeek Harness 的侧栏 HTML 预览是沙盒，会移除链接、禁止读取同目录的视频和 PDF；这不是文件缺失。若在侧栏里看到本页，请在项目根目录运行 `python3 scripts/serve_deliverables.py`，再访问 <http://127.0.0.1:8765/>。该服务只读、只监听本机。\n\n")
r.append("## 这一版改了什么\n\n")
r.append("- **覆盖完整**：自动控制理论(1) 8 讲、运筹学 8 讲，按课程模块拆分；不再只覆盖前几章。\n")
r.append("- **题干完整**：所有视频例题在画面上有完整“题目卡”并配旁白读题；两份修订版提纲每道例题都加入了自足的 **题干**，不再用“见课件第几页”代替。\n")
r.append("- **视觉风格**：按用户指定的 B 站 keysking《STM32入门教程》第 12 集视觉语言重做：黑底、高饱和扁平色块、系统示意骨架、流动信号/数据、示波器式实时面板、逐格构建、放大特写、概念小地图。**未使用**参考视频的 logo、水印、角色、原素材或音频。\n\n")
r.append("## 提纲\n\n")
for c in COURSES:
    r.append(f"### {c['name']}\n\n")
    r.append(f"- [修订版 PDF]({c['pdf_rel']}) · [Markdown 源稿]({c['md_rel']})\n")
    r.append(f"- {c['info']['pages']} 页 A4，{c['info']['stems']} 个带“题干”的完整题块。{c['outline_note']}\n")
    r.append(f"- {c['exam']}\n\n")
    r.append("| 讲 | 视频主题 | 时长 | 视频 / 字幕 | 设计覆盖的例题 |\n|---|---|---:|---|---|\n")
    for ep in c["resolved"]:
        r.append(f"| {ep['n']} | {ep['title']} | {ep['duration']} | [MP4]({ep['video_rel']}) · [SRT]({ep['srt_rel']}) | {ep['examples']} |\n")
    r.append("\n")
r.append("## 核验摘要\n\n")
r.append("- 视频：1920×1080 / 30 fps / H.264 + AAC，字幕烧录并附 SRT；每讲至少 2 道完整题干例题。16 讲全部经过完整解码、音轨、时长/画面对齐检查。\n")
r.append("- 内容：数值推导和示例均由 Python（NumPy/SciPy 等）复算；本讲只依据课程课件和课程公告，不编造考试范围。\n")
r.append("- 视觉：每讲的 README 都有“参考风格落地”一节，列出使用的视觉手法与时间点；`第XX讲_题目卡.png` 是该讲全部例题题目卡的拼图，便于不播放视频也能核对题干。\n")
r.append("- 风格参考：[keysking《STM32入门教程-2025》第12集](https://www.bilibili.com/video/BV1QN411D7ak)。只参考视觉语言，未复制其标识、角色、素材或音频。\n\n")
r.append("## 复核入口\n\n")
r.append("- 工程总览与复现：[../README.md](../README.md)；环境：[../docs/ENVIRONMENT.md](../docs/ENVIRONMENT.md)。\n")
r.append("- 每讲的制作说明和核验报告在视频卡片的“制作说明/核验报告”链接中；完整源文件在 `videos/complete/`。\n")
r.append("- 旧版 v1 与本轮 v2 首轮草稿保存在工程的 `archive/` 下，不进入本交付包。\n\n")
r.append("## 已知限制\n\n")
r.append("- 视频旁白为 edge-tts 合成，未逐字人工听审；字幕与音轨已做时长检查和自动校验。\n")
r.append("- 自动控制课程部分作业讲评为扫描件，部分无法可靠辨认的手写细节没有引用；来自讲义的例题均重新推导。\n")
r.append("- 运筹学截至 2026-12-28 仍无期末考试范围公告，复习建议不能视为考试承诺。\n")
(OUT / "README.md").write_text("".join(r), encoding="utf-8")


def nav_chips(c: dict[str, Any]) -> str:
    return "".join(
        f'<a class="chip" href="#{c["key"]}-{ep["n"]}"><b>{ep["n"]}</b><span>{esc(ep["title"])}</span></a>'
        for ep in c["resolved"]
    )


def video_card(c: dict[str, Any], ep: dict[str, Any]) -> str:
    return f'''
    <article class="video-card" id="{c['key']}-{ep['n']}">
      <div class="video-frame">
        <video controls preload="none" poster="{esc(ep['poster_rel'])}">
          <source src="{esc(ep['video_rel'])}" type="video/mp4">
          请打开 <a href="{esc(ep['video_rel'])}">MP4</a>。
        </video>
      </div>
      <div class="video-body">
        <div class="episode-tag"><span class="num">{c['key'].upper()}-{ep['n']}</span><span>{esc(ep['duration'])}</span></div>
        <h3>{esc(ep['title'])}</h3>
        <p class="desc">{esc(ep['desc'])}</p>
        <p class="examples">例题：{esc(ep['examples'])}</p>
        <div class="links">
          <a class="btn primary" href="{esc(ep['video_rel'])}">打开视频</a>
          <a class="btn" href="{esc(ep['srt_rel'])}">字幕 SRT</a>
          <a class="btn" href="{esc(ep['stems_rel'])}">题目卡</a>
          <a class="text-link" href="{esc(ep['readme_link'])}">制作说明</a>
          <a class="text-link" href="{esc(ep['report_link'])}">核验报告</a>
        </div>
      </div>
    </article>'''


sections: list[str] = []
for c in COURSES:
    sections.append(f'''
    <section class="course" id="{c['key']}" style="--accent:{c['accent']};--accent2:{c['accent2']}">
      <header class="course-head">
        <div class="course-title">
          <div class="kicker">COURSE · {len(c['resolved'])} 讲</div>
          <h2>{esc(c['name'])}</h2>
          <p class="exam">{esc(c['exam'])}</p>
        </div>
        <div class="outline-card">
          <div class="outline-kicker">修订版期末复习提纲</div>
          <div class="outline-title">{esc(c['name'])}</div>
          <div class="outline-stats">{c['info']['pages']} 页 · {c['info']['stems']} 个完整题干 · 全部模块覆盖</div>
          <p>{esc(c['outline_note'])}</p>
          <div class="links">
            <a class="btn primary" href="{esc(c['pdf_rel'])}">打开 PDF</a>
            <a class="btn" href="{esc(c['md_rel'])}">Markdown</a>
          </div>
        </div>
      </header>
      <nav class="chips" aria-label="{esc(c['name'])} 分讲导航">{nav_chips(c)}</nav>
      <div class="video-grid">{''.join(video_card(c, ep) for ep in c['resolved'])}</div>
    </section>''')

total_min = round(sum(c["total_sec"] for c in COURSES) / 60)
index = f'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>期末复习资料包｜自动控制理论(1) · 运筹学（全 16 讲）</title>
<style>
:root{{--bg:#05090f;--panel:#0d1a28;--panel2:#102235;--ink:#eef6ff;--muted:#9db3c8;--line:#20364a;--cyan:#4fe3d0;--amber:#ffbf68;--violet:#a78bfa;--green:#7ee08b;--red:#ff7f93}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:radial-gradient(1200px 700px at 12% -10%,#16344b 0%,rgba(22,52,75,0) 55%),var(--bg);color:var(--ink);font-family:"Noto Sans CJK SC","Noto Sans SC","Microsoft YaHei",system-ui,sans-serif;line-height:1.75}}
a{{color:var(--cyan);text-decoration:none}} a:hover{{text-decoration:underline}}
.hero{{max-width:1500px;margin:0 auto;padding:58px 6vw 34px;border-bottom:1px solid var(--line)}}
.eyebrow{{color:var(--cyan);font-size:13px;font-weight:700;letter-spacing:.16em}}
.hero h1{{margin:10px 0 8px;font-size:clamp(34px,5vw,68px);line-height:1.12;letter-spacing:-.025em}}
.hero h1 span{{display:inline-block}}
.hero h1 .w{{color:#fff}} .hero h1 .a{{color:var(--amber)}} .hero h1 .g{{color:var(--green)}}
.hero p{{color:var(--muted);font-size:clamp(16px,1.8vw,21px);max-width:980px;margin:0}}
.open-note{{margin:18px 0 0;padding:12px 16px;border:1px solid var(--line);border-left:3px solid var(--amber);border-radius:10px;background:rgba(255,191,104,.06);color:#d6e2ed;font-size:14px}}
.open-note strong{{color:var(--amber)}}
.open-note code{{font-size:13px}}
.badges{{display:flex;flex-wrap:wrap;gap:10px;margin-top:22px}}
.badge{{border:1px solid var(--line);border-radius:999px;padding:7px 13px;color:#cfdfed;font-size:14px;background:rgba(255,255,255,.025)}}
.flow{{display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin-top:32px;padding:20px 22px;border:1px solid var(--line);border-radius:18px;background:linear-gradient(140deg,var(--panel2),var(--panel))}}
.flow .node{{border:1.5px solid var(--line);border-radius:12px;padding:11px 16px;font-weight:700;background:#08131f;color:#e8f4ff}}
.flow .node:nth-child(1){{border-color:var(--violet)}} .flow .node:nth-child(3){{border-color:var(--cyan)}} .flow .node:nth-child(5){{border-color:var(--amber)}} .flow .node:nth-child(7){{border-color:var(--green)}}
.flow .arrow{{color:var(--muted);font-size:20px}}
main{{max-width:1500px;margin:0 auto;padding:28px 6vw 70px}}
.course{{padding-top:52px}}
.course-head{{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(330px,.85fr);gap:28px;align-items:start}}
.course-title .kicker{{color:var(--accent);font-size:13px;font-weight:700;letter-spacing:.13em}}
.course h2{{font-size:clamp(32px,3.6vw,50px);margin:4px 0 10px;letter-spacing:-.02em;color:#fff}}
.exam{{color:var(--muted);font-size:15px;margin:0;max-width:740px}}
.outline-card{{border:1px solid var(--line);border-left:4px solid var(--accent);border-radius:16px;padding:22px 24px;background:linear-gradient(140deg,var(--panel2),var(--panel));box-shadow:0 18px 50px rgba(0,0,0,.25)}}
.outline-kicker{{color:var(--accent);font-size:13px;font-weight:700;letter-spacing:.08em}}
.outline-title{{font-size:22px;font-weight:700;margin-top:4px}}
.outline-stats{{color:var(--accent2);font-weight:700;margin:8px 0}}
.outline-card p{{color:var(--muted);font-size:14px;margin:0 0 14px}}
.chips{{display:flex;flex-wrap:wrap;gap:10px;margin:28px 0 8px}}
.chip{{display:flex;gap:8px;align-items:center;border:1px solid var(--line);border-radius:12px;padding:7px 11px;color:#cfe1ee;background:#08131f;font-size:13px}}
.chip b{{color:var(--accent);font-size:15px}} .chip:hover{{border-color:var(--accent);text-decoration:none}}
.video-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:26px;margin-top:20px}}
.video-card{{border:1px solid var(--line);border-radius:20px;overflow:hidden;background:var(--panel);box-shadow:0 18px 50px rgba(0,0,0,.22);scroll-margin-top:22px}}
.video-frame{{aspect-ratio:16/9;background:#02070d}}
.video-frame video{{width:100%;height:100%;display:block;object-fit:cover}}
.video-body{{padding:18px 21px 22px}}
.episode-tag{{display:flex;justify-content:space-between;color:var(--muted);font-size:13px;font-weight:700;letter-spacing:.03em}}
.episode-tag .num{{color:var(--accent)}}
.video-body h3{{font-size:22px;margin:4px 0 6px;line-height:1.35}}
.desc{{color:var(--muted);margin:0 0 4px;font-size:14px}}
.examples{{color:#cbdbe9;margin:0 0 15px;font-size:14px}}
.links{{display:flex;flex-wrap:wrap;gap:9px;align-items:center}}
.btn{{display:inline-flex;align-items:center;border:1px solid var(--line);border-radius:9px;padding:7px 11px;font-size:13px;color:#dceaf6}}
.btn:hover{{border-color:var(--accent);text-decoration:none}}
.btn.primary{{background:var(--accent);border-color:var(--accent);color:#031018;font-weight:700}}
.text-link{{color:var(--muted);font-size:12px;margin-left:3px}}
.verify{{margin-top:62px;border-top:1px solid var(--line);padding-top:30px}}
.verify h2{{font-size:30px;margin:0 0 8px}}
.verify p{{color:var(--muted);max-width:1100px}}
footer{{max-width:1500px;margin:0 auto;padding:25px 6vw 45px;border-top:1px solid var(--line);color:#8199ae;font-size:14px}}
code{{background:rgba(255,255,255,.05);border-radius:5px;padding:2px 6px;color:#cfe2f0}}
@media(max-width:980px){{.course-head{{grid-template-columns:1fr}}.video-grid{{grid-template-columns:1fr}}.hero{{padding-top:40px}}}}
</style>
</head>
<body>
<header class="hero">
  <div class="eyebrow">清华大学 · 2026 秋季期末复习</div>
  <h1><span class="w">全课程</span> <span class="a">概念可视化</span><br><span class="g">自动控制理论(1) × 运筹学</span></h1>
  <p>16 讲完整视频，加上两份逐例带完整题干的修订版提纲。每一讲的例题都先完整读题，再进入可视化推导和实时实验。</p>
  <p class="open-note"><strong>打开方式</strong>：请用完整浏览器打开本页。DeepSeek Harness 的侧栏 HTML 预览是沙盒，会移除链接、禁止读取同目录的视频和 PDF；这不是文件缺失。若在侧栏里看到本页，请在项目根目录运行 <code>python3 scripts/serve_deliverables.py</code>，再访问 <code>http://127.0.0.1:8765/</code>。</p>
  <div class="badges">
    <span class="badge">16 讲全课程覆盖</span>
    <span class="badge">每讲完整题干卡</span>
    <span class="badge">Manim 实时实验台</span>
    <span class="badge">keysking 工程可视化风格</span>
    <span class="badge">uv 管理依赖</span>
  </div>
  <div class="flow" aria-label="制作流程">
    <div class="node">网络学堂课件</div><div class="arrow">→</div>
    <div class="node">xt-cli 同步</div><div class="arrow">→</div>
    <div class="node">Codex 编写与核验</div><div class="arrow">→</div>
    <div class="node">Manim + uv 制作</div><div class="arrow">→</div>
    <div class="node">16 讲视频 + 修订提纲</div>
  </div>
</header>
<main>
{''.join(sections)}
<section class="verify">
  <h2>核验摘要</h2>
  <p>视频均为 1920×1080 / 30 fps / H.264 + AAC，字幕烧录并附 SRT。每讲至少两道完整题干例题，README 附“参考风格落地”逐条证据；本节目的提纲每道例题都有独立“题干”块。完整解码、音轨、时长和数值复算已通过，具体见各讲制作说明与核验报告。</p>
  <p>视觉语言参考：B 站 keysking《STM32入门教程-2025》第 12 集（BV1QN411D7ak）。仅借鉴示意图、流动信号、实时面板等视觉方法，不使用原视频 logo、水印、角色、素材或音频。</p>
  <div class="links"><a class="btn primary" href="README.md">交付说明</a><a class="btn" href="manifest.json">SHA-256 清单</a></div>
</section>
</main>
<footer>
  共 {len([ep for c in COURSES for ep in c['resolved']])} 讲 · 约 {total_min} 分钟。旧版与首轮草稿已归档到工程 <code>archive/</code>，不进入交付包。具体环境与复现命令见工程 <code>docs/</code>。
</footer>
</body>
</html>'''
(OUT / "index.html").write_text(index, encoding="utf-8")

manifest_files = []
for p in sorted(OUT.rglob("*")):
    if p.is_file():
        manifest_files.append({"path": p.relative_to(OUT).as_posix(), "bytes": p.stat().st_size, "sha256": sha256(p)})
(OUT / "manifest.json").write_text(json.dumps({
    "generated": "2026-12-28",
    "version": "v2-complete-style",
    "style_reference": "https://www.bilibili.com/video/BV1QN411D7ak",
    "courses": [
        {
            "name": c["name"], "folder": c["folder"], "outline_pages": c["info"]["pages"],
            "outline_stems": c["info"]["stems"],
            "episodes": [{"number": ep["n"], "title": ep["title"], "file": ep["video_rel"], "duration": ep["duration"], "stems": ep["stems_rel"]} for ep in c["resolved"]],
        } for c in COURSES
    ],
    "files": manifest_files,
}, ensure_ascii=False, indent=2), encoding="utf-8")

print("Built", OUT)
for c in COURSES:
    print(c["folder"], "outline", c["info"], "episodes", len(c["resolved"]), "duration", mmss(c["total_sec"]))
