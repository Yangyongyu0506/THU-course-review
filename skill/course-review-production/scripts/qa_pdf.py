#!/usr/bin/env python3
"""Extract text metrics and preview pages for outline PDFs."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path
import pymupdf

PLACEHOLDERS = [r"\bTODO\b", r"待补", r"\bTBD\b", r"\bXXX\b", r"lorem ipsum", r"placeholder"]


def check_pdf(path: Path, outdir: Path) -> dict:
    doc = pymupdf.open(str(path))
    text = "\n".join(page.get_text() for page in doc)
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    result = {
        "file": str(path),
        "exists": path.exists(),
        "pages": doc.page_count,
        "bytes": path.stat().st_size,
        "chars": len(text),
        "cjk_chars": cjk,
        "placeholders": {p: len(re.findall(p, text, re.I)) for p in PLACEHOLDERS},
        "has_formula_like": bool(re.search(r"G\(s\)|Routh|Nyquist|单纯形|动态规划|KKT", text)),
    }
    outdir.mkdir(parents=True, exist_ok=True)
    previews = []
    for label, i in [("first", 0), ("second", 1), ("middle", doc.page_count // 2), ("last", doc.page_count - 1)]:
        i = min(max(i, 0), doc.page_count - 1)
        pix = doc[i].get_pixmap(dpi=100)
        p = outdir / f"{path.stem}_{label}.png"
        pix.save(str(p))
        previews.append({"label": label, "page": i + 1, "image": str(p)})
    result["previews"] = previews
    return result


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("usage: qa_pdf.py <pdf1> [<pdf2> ...]")
    root = Path(__file__).resolve().parent.parent
    outdir = root / "qa"
    outdir.mkdir(exist_ok=True)
    results = []
    for arg in sys.argv[1:]:
        p = Path(arg).resolve()
        if not p.exists():
            print(json.dumps({"file": str(p), "exists": False}, ensure_ascii=False))
            continue
        results.append(check_pdf(p, outdir))
    out = outdir / "pdf_checks.json"
    existing = []
    if out.exists():
        try:
            existing = json.loads(out.read_text(encoding="utf-8"))
        except Exception:
            existing = []
    existing = [r for r in existing if r.get("file") not in {x["file"] for x in results}] + results
    out.write_text(json.dumps(existing, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(results, ensure_ascii=False, indent=2))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
