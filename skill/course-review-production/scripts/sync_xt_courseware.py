#!/usr/bin/env python3
"""Download every non-video file of one Tsinghua Web Learning course with xt-cli.

Uses `files list` + `files download` (never `files sync` or course videos), keeps
original titles under raw/<category>/, saves a sanitized manifest and verifies
file sizes.  Run from the project root, e.g.:

    ./bin/uv run python scripts/sync_xt_courseware.py \
        --course-id 2026-2027-1152226502 --folder 人工智能原理 --key ai
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
XT = ROOT / "bin" / "xt"
MATERIALS = ROOT / "materials"
VIDEO_TYPES = {"mp4", "mov", "m4v", "avi", "mkv", "webm", "wmv", "flv", "ts", "mpg", "mpeg"}


def run_xt(args: list[str], *, timeout: int = 600) -> dict:
    last = ""
    for attempt in range(3):
        result = subprocess.run([str(XT), *args, "--json"], capture_output=True, text=True, timeout=timeout)
        last = result.stdout
        try:
            envelope = json.loads(result.stdout)
        except json.JSONDecodeError:
            time.sleep(2 + attempt * 3)
            continue
        if result.returncode == 0 and envelope.get("ok"):
            return envelope
        error = envelope.get("error") or {}
        if result.returncode == 6 and error.get("retryable") and attempt < 2:
            time.sleep(3 + attempt * 5)
            continue
        raise RuntimeError(f"xt-cli {args[:2]} failed: code={result.returncode} error={error}")
    raise RuntimeError(f"xt-cli {args[:2]} failed and returned no valid JSON: {last[:300]}")


def safe_name(text: str) -> str:
    text = re.sub(r"[\x00-\x1f\x7f]", " ", text or "").strip()
    text = text.replace("/", "／").replace("\\", "＼")
    if not text or text in {".", ".."}:
        raise ValueError(f"unsafe empty/relative name: {text!r}")
    return text


def download_name(row: dict) -> str:
    title = safe_name(row["title"])
    kind = (row.get("file_type") or "").lower()
    if not kind:
        raise ValueError(f"missing file_type: {row['title']}")
    suffix = "." + kind
    if title.lower().endswith(suffix):
        return title
    return title + suffix


def select(rows: list[dict], skip_categories: set[str] | None = None) -> list[dict]:
    seen: dict[tuple[str, str], int] = {}
    chosen = []
    for row in rows:
        kind = (row.get("file_type") or "").lower()
        title = row.get("title", "")
        if kind in VIDEO_TYPES or title.lower().endswith(tuple("." + x for x in VIDEO_TYPES)):
            continue
        category = row.get("category") or {}
        cat = safe_name(category.get("title") or "未分类")
        if skip_categories and cat in skip_categories:
            continue
        name = download_name(row)
        key = (cat, name)
        if key in seen:
            seen[key] += 1
            suffix = row.get("file_id", row["id"])[:8]
            name = f"{Path(name).stem}_{suffix}{Path(name).suffix}"
        else:
            seen[key] = 1
        local = Path("materials") / row["_folder"] / "raw" / cat / name
        chosen.append({
            **row,
            "_category_name": cat,
            "_file_name": name,
            "_local_path": local.as_posix(),
        })
    return chosen


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--course-id", required=True)
    parser.add_argument("--folder", required=True, help="directory under materials/, e.g. 人工智能原理")
    parser.add_argument("--key", required=True, help="manifest key, e.g. ai")
    parser.add_argument("--skip-category", action="append", default=[], help="category title to skip (repeatable)")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    folder = safe_name(args.folder)
    manifest_dir = MATERIALS / "manifests"
    manifest_path = manifest_dir / f"{args.key}_files.json"
    raw_root = MATERIALS / folder / "raw"
    raw_root.mkdir(parents=True, exist_ok=True)
    manifest_dir.mkdir(parents=True, exist_ok=True)

    listed = run_xt(["files", "list", "--course", args.course_id, "--no-cache"])
    rows = listed.get("data") or []
    if not rows:
        raise SystemExit("no course files returned")
    for row in rows:
        row["_folder"] = folder
    chosen = select(rows, set(args.skip_category))
    # sanitized manifest, without authenticated download URLs or tokens
    safe_fields = ("id", "file_id", "course_id", "title", "file_type", "category", "raw_size", "size",
                   "upload_time", "publish_time", "_category_name", "_file_name", "_local_path")
    clean = [{k: row.get(k) for k in safe_fields} for row in chosen]
    manifest = {
        "ok": True,
        "course_id": args.course_id,
        "folder": folder,
        "source": "xt-cli files list --json --no-cache",
        "selected_count": len(clean),
        "data": clean,
    }
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"listing: {len(rows)} files, selected: {len(chosen)} non-video files; manifest {manifest_path.relative_to(ROOT)}")
    if args.dry_run:
        for row in chosen:
            print("DRY", row["_local_path"], row["raw_size"])
        return 0

    downloaded = skipped = failed = 0
    for i, row in enumerate(chosen, 1):
        target = ROOT / row["_local_path"]
        target.parent.mkdir(parents=True, exist_ok=True)
        expected = int(row.get("raw_size") or 0)
        if target.exists() and target.stat().st_size == expected:
            skipped += 1
            continue
        temp_dir = target.parent / ".tmp"
        temp_dir.mkdir(exist_ok=True)
        temp = temp_dir / f"{i:03d}{target.suffix}"
        try:
            info = run_xt(["files", "download", row["id"], "--course", args.course_id, "-o", str(temp)])
            if not temp.exists():
                raise RuntimeError(f"download did not create {temp}")
            if expected and temp.stat().st_size != expected:
                raise RuntimeError(f"size mismatch: {temp.stat().st_size} != {expected}")
            temp.replace(target)
            downloaded += 1
            print(f"[{i}/{len(chosen)}] saved {row['_local_path']} ({target.stat().st_size} bytes)", flush=True)
        except Exception as exc:
            failed += 1
            print(f"[{i}/{len(chosen)}] FAILED {row['_local_path']}: {exc}", file=sys.stderr, flush=True)
        finally:
            if temp.exists():
                temp.unlink()
            try:
                temp_dir.rmdir()
            except OSError:
                pass
    print(f"done: downloaded={downloaded} skipped={skipped} failed={failed}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
