#!/usr/bin/env python3
"""Prepend each episode's audited Key-Concept intro to its original video.

Two losslessly concatenated outputs are staged: the high-quality master and the
web-optimised copy.  Combined SRT sidecars are written for both because the
intro durations differ by a few milliseconds.
"""
from __future__ import annotations

import json
import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGE = ROOT / "build/keyconcepts-rollout"
SITE = Path("/home/yangy/Documents/THU-course-review")
GROUPS = {
    "automatic-control": {"pack": "自动控制理论1", "data": "video-auto.json"},
    "operations-research": {"pack": "运筹学", "data": "video-or.json"},
    "ai-principles": {"pack": "人工智能原理", "data": "video-ai.json"},
}
TIME_RE = re.compile(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})")


def run(cmd: list[str], log: Path) -> None:
    proc = subprocess.run(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    log.write_text(proc.stdout, encoding="utf-8")
    if proc.returncode:
        raise RuntimeError(f"command failed ({proc.returncode}): {' '.join(cmd)}\n{proc.stdout[-2000:]}")


def duration(path: Path) -> float:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=nw=1:nk=1", str(path),
    ], text=True)
    return float(out.strip())


def parse_srt(text: str) -> list[tuple[int, int, str]]:
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    cues: list[tuple[int, int, str]] = []
    for block in re.split(r"\n\s*\n", text):
        lines = block.splitlines()
        if not lines:
            continue
        if "-->" not in block:
            continue
        time_line = next(i for i, line in enumerate(lines) if "-->" in line)
        m1 = TIME_RE.search(lines[time_line])
        m2 = TIME_RE.search(lines[time_line], m1.end()) if m1 else None
        if not m1 or not m2:
            raise RuntimeError(f"bad SRT timing line: {lines[time_line]!r}")
        start = (int(m1[1]) * 3600 + int(m1[2]) * 60 + int(m1[3])) * 1000 + int(m1[4])
        end = (int(m2[1]) * 3600 + int(m2[2]) * 60 + int(m2[3])) * 1000 + int(m2[4])
        cue_text = "\n".join(lines[time_line + 1:]).strip()
        cues.append((start, end, cue_text))
    return cues


def fmt_time(ms: int) -> str:
    ms = max(ms, 0)
    h, rem = divmod(ms, 3600_000)
    m, rem = divmod(rem, 60_000)
    sec, millis = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{sec:02d},{millis:03d}"


def write_srt(path: Path, cues: list[tuple[int, int, str]]) -> None:
    blocks = []
    for i, (start, end, text) in enumerate(cues, 1):
        blocks.append(f"{i}\n{fmt_time(start)} --> {fmt_time(end)}\n{text}\n")
    path.write_text("\n".join(blocks), encoding="utf-8")


def combine_srt(intro_srt: Path, main_srt: Path, out: Path, intro_ms: int) -> None:
    intro = parse_srt(intro_srt.read_text(encoding="utf-8"))
    main = parse_srt(main_srt.read_text(encoding="utf-8"))
    cues = list(intro) + [(s + intro_ms, e + intro_ms, text) for s, e, text in main]
    cues.sort(key=lambda item: (item[0], item[1]))
    write_srt(out, cues)


def episode_jobs() -> list[dict]:
    jobs = []
    for group, info in GROUPS.items():
        data = json.loads((ROOT / "docs/keyconcepts/raw" / info["data"]).read_text(encoding="utf-8"))
        for rec in data["videos"]:
            folder = ROOT / "videos/complete" / group / rec["folder"]
            mains = sorted(p for p in folder.glob("*.mp4") if p.is_file())
            if len(mains) != 1:
                raise RuntimeError(f"expected one final source video in {folder}, got {mains}")
            main = mains[0]
            intro_dir = ROOT / "videos/keyconcepts" / group / rec["folder"]
            intro = intro_dir / "intro.mp4"
            intro_web = intro_dir / "intro_web.mp4"
            for required in (intro, intro_web, main, main.with_suffix(".srt")):
                if not required.exists():
                    raise FileNotFoundError(required)
            site_web = SITE / info["pack"] / main.name
            if not site_web.exists():
                raise FileNotFoundError(site_web)
            jobs.append({
                "group": group, "pack": info["pack"], "folder": rec["folder"],
                "number": rec["number"], "title": rec["title"],
                "main": main, "main_srt": main.with_suffix(".srt"),
                "intro": intro, "intro_web": intro_web,
                "intro_srt": intro_dir / "intro.srt",
                "site_web": site_web,
                "key_concepts": [c["term"] for c in rec["key_concepts"]],
            })
    return jobs


def build(job: dict) -> dict:
    pack_dir = job["pack"]
    full_dir = STAGE / "full" / pack_dir
    web_dir = STAGE / "web" / pack_dir
    srt_dir = STAGE / "srt_full" / pack_dir
    srt_web_dir = STAGE / "srt_web" / pack_dir
    log_dir = STAGE / "logs"
    for d in (full_dir, web_dir, srt_dir, srt_web_dir, log_dir):
        d.mkdir(parents=True, exist_ok=True)
    name = job["main"].name
    safe = f"{job['group']}_{job['folder']}_{name}"
    full_out = full_dir / name
    web_out = web_dir / name

    for label, first, second, out in [
        ("full", job["intro"], job["main"], full_out),
        ("web", job["intro_web"], job["site_web"], web_out),
    ]:
        list_file = log_dir / f"{safe}.{label}.txt"
        list_file.write_text(
            f"file '{first.resolve()}'\nfile '{second.resolve()}'\n",
            encoding="utf-8",
        )
        run([
            "ffmpeg", "-hide_banner", "-loglevel", "error", "-y",
            "-f", "concat", "-safe", "0", "-i", str(list_file),
            "-fflags", "+genpts", "-c", "copy", "-movflags", "+faststart", str(out),
        ], log_dir / f"{safe}.{label}.ffmpeg.log")

    intro_ms_full = round(duration(job["intro"]) * 1000)
    intro_ms_web = round(duration(job["intro_web"]) * 1000)
    combine_srt(job["intro_srt"], job["main_srt"], srt_dir / name.replace(".mp4", ".srt"), intro_ms_full)
    combine_srt(job["intro_srt"], job["main_srt"], srt_web_dir / name.replace(".mp4", ".srt"), intro_ms_web)

    return {
        "group": job["group"], "pack": pack_dir, "folder": job["folder"],
        "number": job["number"], "title": job["title"], "filename": name,
        "main_duration": duration(job["main"]),
        "intro_duration": duration(job["intro"]),
        "intro_web_duration": duration(job["intro_web"]),
        "web_main_duration": duration(job["site_web"]),
        "full_output_duration": duration(full_out),
        "web_output_duration": duration(web_out),
        "full_output": str(full_out), "web_output": str(web_out),
        "full_srt": str(srt_dir / name.replace(".mp4", ".srt")),
        "web_srt": str(srt_web_dir / name.replace(".mp4", ".srt")),
        "key_concepts": job["key_concepts"],
        "full_size": full_out.stat().st_size,
        "web_size": web_out.stat().st_size,
        "main_source": str(job["main"]), "web_source": str(job["site_web"]),
    }


def main() -> None:
    STAGE.mkdir(parents=True, exist_ok=True)
    jobs = episode_jobs()
    with ThreadPoolExecutor(max_workers=4) as pool:
        records = list(pool.map(build, jobs))
    records.sort(key=lambda r: (("automatic-control", "operations-research", "ai-principles").index(r["group"]), r["folder"]))
    (STAGE / "meta.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"combined {len(records)} episodes into {STAGE}")
    print("full MiB", sum(r["full_size"] for r in records) / 1048576)
    print("web  MiB", sum(r["web_size"] for r in records) / 1048576)
    print("total full duration hours", sum(r["full_output_duration"] for r in records) / 3600)
    print("total web  duration hours", sum(r["web_output_duration"] for r in records) / 3600)


if __name__ == "__main__":
    main()
