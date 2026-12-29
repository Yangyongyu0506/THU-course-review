#!/usr/bin/env python3
"""Build a short narrated/drawn '关键概念' opener for each course-review episode.

Data arrives as docs/keyconcepts/raw/video-<course>.json, produced from the
existing README/narration.  Audio comes from the shared tts_sections.py helper,
visuals from scripts/kc_scene.py, and subtitles are burned with the shared
assemble_video.py helper.  Outputs live under videos/keyconcepts/<group>/<folder>/.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "docs/keyconcepts/raw"
OUT = ROOT / "videos/keyconcepts"
SCENE = ROOT / "scripts/kc_scene.py"
TTS = ROOT / "scripts/tts_sections.py"
ASSEMBLE = ROOT / "scripts/assemble_video.py"

COURSES = {
    "automatic-control": {
        "data": "video-auto.json",
        "voice": "zh-CN-XiaoxiaoNeural",
        "accent": "#13EBD6",
        "spoken": "自动控制理论",
        "short": "自动控制理论",
        "subtitle_font_size": "16",
        "subtitle_margin_v": "16",
    },
    "operations-research": {
        "data": "video-or.json",
        "voice": "zh-CN-YunxiNeural",
        "accent": "#FFDA45",
        "spoken": "运筹学",
        "short": "运筹学",
        "subtitle_font_size": "17",
        "subtitle_margin_v": "14",
    },
    "ai-principles": {
        "data": "video-ai.json",
        "voice": "zh-CN-XiaoxiaoNeural",
        "accent": "#9AF43F",
        "spoken": "人工智能原理",
        "short": "人工智能原理",
        "subtitle_font_size": "19",
        "subtitle_margin_v": "14",
    },
}

CN_NUM = {
    "1": "一", "2": "二", "3": "三", "4": "四", "5": "五", "6": "六",
    "7": "七", "8": "八", "9": "九", "10": "十", "11": "十一",
}


def run(cmd: list[str], **kwargs) -> None:
    print("+", " ".join(str(x) for x in cmd), flush=True)
    subprocess.run(cmd, check=True, **kwargs)


def make_storyboard(record: dict, course: dict) -> dict:
    concepts = record["key_concepts"]
    if len(concepts) != 3:
        raise RuntimeError(f"expected 3 concepts for {record['number']}, got {len(concepts)}")
    number = record["number"].lstrip("0") or "0"
    cn = CN_NUM.get(number, number)
    title = record["title"]
    opening = (
        f"{course['spoken']}，第{cn}讲。{title}。"
        "在进入例题之前，先抓住三个关键概念。"
    )
    sections = [
        {"id": "opening", "text": opening, "gap_after": 0.65},
    ]
    for i, concept in enumerate(concepts, start=1):
        sections.append({
            "id": f"concept{i}",
            "text": f"第{'一二三'[i - 1]}个关键概念，{concept['term']}。{concept['speak']}",
            "gap_after": 0.50,
        })
    sections.append({
        "id": "outro",
        "text": "这三个概念会贯穿后面的推导和例题。带着它们，进入本讲。",
        "gap_after": 0.40,
    })
    return {
        "voice": course["voice"],
        "rate": "-5%",
        "sections": sections,
    }


def build_one(group: str, record: dict) -> None:
    course = COURSES[group]
    ep_dir = OUT / group / record["folder"]
    ep_dir.mkdir(parents=True, exist_ok=True)
    storyboard = make_storyboard(record, course)
    storyboard_path = ep_dir / "storyboard.json"
    storyboard_path.write_text(json.dumps(storyboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    audio_dir = ep_dir / "audio"
    audio_dir.mkdir(exist_ok=True)
    run([sys.executable, str(TTS), "--storyboard", str(storyboard_path), "--outdir", str(audio_dir)])
    timeline_path = audio_dir / "timeline.json"
    timeline = json.loads(timeline_path.read_text(encoding="utf-8"))

    spec = {
        "course": record.get("course", ""),
        "course_short": course["short"],
        "group": group,
        "number": record["number"],
        "title": record["title"],
        "accent": course["accent"],
        "concepts": [
            {"term": c["term"], "screen": c["screen"], "speak": c["speak"]}
            for c in record["key_concepts"]
        ],
    }
    spec_path = ep_dir / "spec.json"
    spec_path.write_text(json.dumps(spec, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    env = dict(os.environ)
    env["KC_SPEC"] = str(spec_path)
    env["KC_TIMELINE"] = str(timeline_path)
    media_dir = ep_dir / "manim"
    run([
        sys.executable, "-m", "manim", "render",
        "-r", "1920,1080", "--fps", "30", "--disable_caching",
        "--media_dir", str(media_dir), "-o", "silent",
        str(SCENE), "KeyConceptIntro",
    ], env=env)

    candidates = [p for p in media_dir.rglob("silent.mp4") if "partial_movie_files" not in p.parts]
    if len(candidates) != 1:
        raise RuntimeError(f"could not find one silent render for {group}/{record['folder']}: {candidates}")
    silent = candidates[0]

    intro = ep_dir / "intro.mp4"
    run([
        sys.executable, str(ASSEMBLE),
        "--video", str(silent),
        "--audio", str(audio_dir / "narration.wav"),
        "--srt", str(audio_dir / "narration.srt"),
        "--output", str(intro),
        "--burn-subtitles",
        "--font-size", course["subtitle_font_size"],
        "--margin-v", course["subtitle_margin_v"],
    ])
    print(f"BUILT {intro} ({intro.stat().st_size} bytes, total {timeline['total_duration']:.3f}s)", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", choices=list(COURSES), default=None)
    ap.add_argument("--number", default=None, help="episode number, e.g. 01")
    ap.add_argument("--all", action="store_true", help="build all available records")
    args = ap.parse_args()
    if not args.all and not (args.group and args.number):
        ap.error("use --all or --group plus --number")

    for group, course in COURSES.items():
        data_path = RAW / course["data"]
        if not data_path.exists():
            if args.group == group or args.all:
                print(f"[skip] missing {data_path}", file=sys.stderr)
            continue
        data = json.loads(data_path.read_text(encoding="utf-8"))
        for record in data["videos"]:
            if args.group and group != args.group:
                continue
            if args.number and record["number"] != args.number:
                continue
            build_one(group, record)


if __name__ == "__main__":
    main()
