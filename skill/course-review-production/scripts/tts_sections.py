#!/usr/bin/env python3
"""Synthesize section narration with edge-tts and build one timed audio track + SRT.

Storyboard JSON format:
{
  "voice": "zh-CN-XiaoxiaoNeural",
  "rate": "-5%",
  "sections": [
    {"id": "01_intro", "text": "…", "gap_after": 0.6},
    ...
  ]
}
Outputs (relative to --outdir):
  audio/<id>.mp3, audio/<id>.srt, audio/<id>.wav,
  narration.wav, narration.srt, timeline.json
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import wave
from pathlib import Path

SRT_BLOCK = re.compile(
    r"(\d+)\s*\n(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2})[,.](\d{3})\s*\n(.*?)(?=\n\s*\n|\Z)",
    re.S,
)


def hms(h, m, s, ms) -> float:
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ms) / 1000.0


def fmt_srt_time(t: float) -> str:
    ms = int(round(max(0.0, t) * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def parse_srt(path: Path) -> list[tuple[float, float, str]]:
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").strip()
    if not text:
        return []
    blocks = re.split(r"\n\s*\n", text)
    out: list[tuple[float, float, str]] = []
    for b in blocks:
        m = SRT_BLOCK.match(b.strip())
        if not m:
            continue
        start = hms(*m.groups()[1:5])
        end = hms(*m.groups()[5:9])
        out.append((start, end, m.group(10).strip()))
    return out


def srt_text(entries: list[tuple[float, float, str]]) -> str:
    parts = []
    for i, (start, end, text) in enumerate(entries, 1):
        parts.append(f"{i}\n{fmt_srt_time(start)} --> {fmt_srt_time(end)}\n{text}\n")
    return "\n".join(parts)


def audio_duration_wav(path: Path) -> float:
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / w.getframerate()


def synthesize(text: str, voice: str, rate: str, mp3: Path, srt: Path) -> None:
    mp3.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(1, 5):
        for p in (mp3, srt):
            if p.exists():
                p.unlink()
        cmd = [
            sys.executable, "-m", "edge_tts",
            f"--voice={voice}", f"--rate={rate}",
            f"--text={text}",
            "--write-media", str(mp3),
            "--write-subtitles", str(srt),
            "--no-progress",
        ]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode == 0 and mp3.exists() and mp3.stat().st_size > 1000:
            if srt.exists() and srt.stat().st_size > 10:
                return
        print(f"[warn] TTS attempt {attempt} failed for {mp3.name}: {r.stderr[-300:]}", file=sys.stderr)
        time.sleep(2.0 * attempt)
    raise RuntimeError(f"edge-tts failed for {mp3.name}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--storyboard", required=True)
    ap.add_argument("--outdir", required=True)
    ap.add_argument("--gap", type=float, default=None, help="override gap_after")
    ap.add_argument("--ffmpeg", default="ffmpeg")
    args = ap.parse_args()

    spec = json.loads(Path(args.storyboard).read_text(encoding="utf-8"))
    voice = spec.get("voice", "zh-CN-XiaoxiaoNeural")
    rate = spec.get("rate", "-5%")
    sections = spec["sections"]
    if not sections:
        raise SystemExit("empty sections")

    outdir = Path(args.outdir).resolve()
    (outdir / "audio").mkdir(parents=True, exist_ok=True)
    full_wav = outdir / "narration.wav"
    full_srt = outdir / "narration.srt"
    timeline = {"voice": voice, "rate": rate, "sections": []}
    all_subs: list[tuple[float, float, str]] = []
    cursor = 0.0
    audio_frames = bytearray()

    with wave.open(str(full_wav), "wb") as full:
        full.setnchannels(1)
        full.setsampwidth(2)
        full.setframerate(48_000)
        for idx, sec in enumerate(sections, 1):
            sid = str(sec.get("id", f"{idx:02d}"))
            text = str(sec["text"]).strip()
            gap = float(sec.get("gap_after", spec.get("gap_after", 0.65)) if args.gap is None else args.gap)
            mp3 = outdir / "audio" / f"{sid}.mp3"
            srt = outdir / "audio" / f"{sid}.srt"
            wav = outdir / "audio" / f"{sid}.wav"
            synthesize(text, voice, rate, mp3, srt)
            subprocess.run([
                args.ffmpeg, "-y", "-loglevel", "error", "-i", str(mp3),
                "-ar", "48000", "-ac", "1", "-c:a", "pcm_s16le", str(wav),
            ], check=True)
            dur = audio_duration_wav(wav)
            with wave.open(str(wav), "rb") as w:
                frames = w.readframes(w.getnframes())
            audio_frames.extend(frames)
            gap_frames = int(round(gap * 48_000)) * 2
            audio_frames.extend(b"\x00" * gap_frames)
            for start, end, stext in parse_srt(srt):
                all_subs.append((cursor + start, cursor + end, stext))
            timeline["sections"].append({
                "index": idx,
                "id": sid,
                "text": text,
                "audio_file": str(mp3.relative_to(outdir)),
                "audio_start": round(cursor, 6),
                "audio_duration": round(dur, 6),
                "gap_after": gap,
                "visual_start": round(cursor, 6),
                "visual_duration": round(dur + gap, 6),
                "audio_end": round(cursor + dur, 6),
            })
            cursor += dur + gap
            print(f"[{idx}/{len(sections)}] {sid}: audio {dur:.3f}s + gap {gap:.2f}s")
        full.writeframes(bytes(audio_frames))

    full_srt.write_text(srt_text(all_subs), encoding="utf-8")
    timeline["total_duration"] = round(cursor, 6)
    timeline["narration_audio"] = "narration.wav"
    timeline["subtitle"] = "narration.srt"
    (outdir / "timeline.json").write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Total narration duration: {cursor:.2f}s; wrote {full_wav}, {full_srt}, timeline.json")


if __name__ == "__main__":
    main()
