#!/usr/bin/env python3
"""Validate and preview final course videos."""
from __future__ import annotations
import json
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
]
try:
    from PIL import ImageFont
    _f = next((p for p in FONT_CANDIDATES if Path(p).exists()), None)
    LABEL_FONT = ImageFont.truetype(_f, 22) if _f else ImageFont.load_default()
except Exception:
    LABEL_FONT = ImageFont.load_default()


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def probe(path: Path) -> dict:
    r = run([
        "ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)
    ], check=True)
    return json.loads(r.stdout)


def audio_volume(path: Path) -> dict:
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-map", "0:a:0", "-af", "volumedetect", "-f", "null", "-"])
    text = (r.stderr or "") + (r.stdout or "")
    out = {}
    for key in ("mean_volume", "max_volume"):
        m = re.search(rf"{key}: ([-\d.]+) dB", text)
        out[key] = float(m.group(1)) if m else None
    return out


def frame(video: Path, t: float, out: Path):
    run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1", str(out)])


def check_file(video: Path, qa_dir: Path) -> dict:
    result = {"file": str(video), "exists": video.exists()}
    if not video.exists():
        return result
    info = probe(video)
    streams = info["streams"]
    v = next((s for s in streams if s["codec_type"] == "video"), None)
    a = next((s for s in streams if s["codec_type"] == "audio"), None)
    result.update({
        "bytes": video.stat().st_size,
        "duration": float(info["format"]["duration"]),
        "video_codec": v and v.get("codec_name"),
        "width": v and v.get("width"),
        "height": v and v.get("height"),
        "fps": v and v.get("r_frame_rate"),
        "audio_codec": a and a.get("codec_name"),
        "audio_channels": a and a.get("channels"),
        "audio_sample_rate": a and a.get("sample_rate"),
        "volume": audio_volume(video),
    })
    dec = run(["ffmpeg", "-v", "error", "-i", str(video), "-f", "null", "-"])
    result["decode_ok"] = dec.returncode == 0 and not dec.stderr.strip()
    result["decode_stderr"] = dec.stderr.strip()[:500]
    srt = video.with_suffix(".srt")
    result["subtitle_exists"] = srt.exists() and srt.stat().st_size > 20
    result["subtitle"] = str(srt)
    dur = result["duration"]
    stamps = [0.08, 0.17, 0.27, 0.37, 0.47, 0.57, 0.67, 0.77, 0.87, 0.94]
    frames = []
    for i, frac in enumerate(stamps, 1):
        p = qa_dir / f"{video.stem}_frame{i:02d}.png"
        frame(video, max(0.2, min(dur - 0.2, dur * frac)), p)
        if p.exists():
            frames.append(p)
    result["frames"] = [str(p) for p in frames]
    if frames:
        thumbs = []
        for p in frames:
            im = Image.open(p).convert("RGB")
            im.thumbnail((640, 360))
            thumbs.append((p, im.copy()))
        if thumbs:
            w, h = 640, 390
            cols, rows = 2, (len(thumbs) + 1) // 2
            sheet = Image.new("RGB", (cols * w, rows * h), (12, 18, 28))
            draw = ImageDraw.Draw(sheet)
            for idx, (p, im) in enumerate(thumbs):
                x = (idx % cols) * w
                y = (idx // cols) * h
                sheet.paste(im, (x, y))
                draw.text((x + 10, y + 362), f"{p.stem.replace(video.stem + '_', '')}  {stamps[idx]*100:.0f}%", fill=(230, 235, 240), font=LABEL_FONT)
            contact = qa_dir / f"{video.stem}_contact.jpg"
            sheet.save(contact, quality=88)
            result["contact_sheet"] = str(contact)
    return result


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("usage: qa_video.py <video1> [<video2> ...]")
    qa_dir = Path(__file__).resolve().parent.parent / "qa"
    qa_dir.mkdir(exist_ok=True)
    results = []
    for arg in sys.argv[1:]:
        r = check_file(Path(arg).resolve(), qa_dir)
        results.append(r)
        print(json.dumps(r, ensure_ascii=False, indent=2))
    out = qa_dir / "video_checks.json"
    existing = []
    if out.exists():
        try:
            existing = json.loads(out.read_text(encoding="utf-8"))
        except Exception:
            existing = []
    existing = [r for r in existing if r.get("file") not in {x["file"] for x in results}] + results
    out.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
