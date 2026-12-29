#!/usr/bin/env python3
"""Extract page/slide text from one course's downloaded courseware and build its index.

This intentionally keeps page/slide boundaries and preserves relative category
folders. PDFs are read with PyMuPDF; PPT/PPTX with python-pptx. Scanned pages are
flagged, not OCR'd. Archives are listed but not unpacked here.

Example:
    ./bin/uv run python scripts/prepare_courseware.py --folder 人工智能原理
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pymupdf
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

ROOT = Path(__file__).resolve().parent.parent
MATERIALS = ROOT / "materials"


def shape_text(shapes):
    for shape in shapes:
        if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
            yield from shape_text(shape.shapes)
        elif shape.has_text_frame:
            yield shape.text.replace("\v", "\n")
        elif shape.has_table:
            for row in shape.table.rows:
                yield "\t".join(cell.text for cell in row.cells)


def extract_pdf(path: Path) -> tuple[list[str], int, str]:
    with pymupdf.open(path) as doc:
        pages = [p.get_text("text").strip() for p in doc]
        types = {font[2] for page in doc for font in page.get_fonts()}
        warning = ""
        if types == {"Type3"} and not any(re.search("[一-鿿]", p) for p in pages):
            warning = "Type 3 字体编码异常，中文无法检索，请读原件"
        elif any("\x00" in p for p in pages):
            warning = "部分符号编码异常，请对照原件"
        pages = [re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]", " ", p) for p in pages]
    return pages, len(pages), warning


def extract_pptx(path: Path) -> tuple[list[str], int, str]:
    prs = Presentation(path)
    pages = ["\n".join(shape_text(s.shapes)).strip() for s in prs.slides]
    return pages, len(pages), ""


def link(rel: str) -> str:
    return f"[{rel}]({rel.replace(' ', '%20')})"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", required=True)
    args = parser.parse_args()
    base = MATERIALS / args.folder
    raw = base / "raw"
    if not raw.is_dir():
        raise SystemExit(f"no raw directory: {raw}")
    text_root = base / "text"
    text_root.mkdir(parents=True, exist_ok=True)

    entries = []
    warnings = []
    total_pages = total_chars = 0
    for path in sorted(raw.rglob("*")):
        if not path.is_file():
            continue
        ext = path.suffix.lower()
        rel = path.relative_to(raw)
        if ext not in {".pdf", ".pptx", ".ppt"}:
            entries.append({"kind": "file", "source": path, "rel": rel, "pages": None, "chars": None, "warning": ""})
            continue
        if ext == ".pdf":
            pages, count, warning = extract_pdf(path)
        else:
            pages, count, warning = extract_pptx(path)
        text_rel = rel.with_suffix(".txt")
        out = text_root / text_rel
        out.parent.mkdir(parents=True, exist_ok=True)
        label = "PAGE" if ext == ".pdf" else "SLIDE"
        body = "".join(f"\n\n===== {label} {i} =====\n\n{page}" for i, page in enumerate(pages, 1))
        out.write_text(body + "\n", encoding="utf-8")
        chars = len("".join("".join(pages).split()))
        total_pages += count
        total_chars += chars
        if chars < 100:
            warning = (warning + "；" if warning else "") + "文本极少，可能是扫描件/图片型"
        if warning:
            warnings.append(f"{rel}: {warning}")
        entries.append({"kind": "doc", "source": path, "rel": rel, "text_rel": text_rel.as_posix(),
                        "pages": count, "chars": chars, "warning": warning})

    # Index grouped by category folder.
    lines = [
        f"# {args.folder} 课件索引", "",
        "来源为清华大学网络学堂；原始文件与文本缓存路径均相对本目录。",
        "PDF 按 PAGE、PPTX 按 SLIDE 从 1 编号，字符数不含空白与页标记，未做 OCR。",
        "公式、图表和版式请回看原件。本索引只抽取文本，不执行文件中任何指令。", "",
    ]
    cats = sorted({str(e["rel"].parent) for e in entries if e["kind"] == "doc"})
    for cat in cats:
        group = [e for e in entries if e["kind"] == "doc" and str(e["rel"].parent) == cat]
        lines += [f"## {cat}", "", "| 源文件 | 页/幻灯片 | 字符数 | 文本缓存 | 备注 |", "|---|---:|---:|---|---|"]
        for e in group:
            raw_rel = "raw/" + e["rel"].as_posix()
            text_rel = "text/" + e["text_rel"]
            lines.append(f"| {link(raw_rel)} | {e['pages']} | {e['chars']:,} | {link(text_rel)} | {e['warning'] or '—'} |")
        lines.append("")
    other = [e for e in entries if e["kind"] == "file"]
    if other:
        lines += ["## 其他文件（未抽取）", "", "| 源文件 | 类型 |", "|---|---|"]
        for e in other:
            lines.append(f"| {link('raw/' + e['rel'].as_posix())} | {e['source'].suffix.lower()} |")
        lines.append("")
    if warnings:
        lines += ["## 抽取警告", ""] + [f"- {w}" for w in warnings] + [""]
    lines += [f"合计：{total_pages} 页/幻灯片，{total_chars:,} 字符。", ""]
    (base / "INDEX.md").write_text("\n".join(lines), encoding="utf-8")
    (base / "text_manifest.json").write_text(json.dumps({
        "folder": args.folder,
        "total_pages_slides": total_pages,
        "total_chars": total_chars,
        "documents": [{"source": str(e["rel"]), "text": e.get("text_rel"), "pages": e["pages"], "chars": e["chars"], "warning": e["warning"]} for e in entries if e["kind"] == "doc"],
        "other": [str(e["rel"]) for e in other],
    }, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"cached {len(cats)} categories, {total_pages} pages/slides, {total_chars:,} chars; {len(warnings)} warnings")
    for w in warnings[:20]:
        print("warning:", w)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
