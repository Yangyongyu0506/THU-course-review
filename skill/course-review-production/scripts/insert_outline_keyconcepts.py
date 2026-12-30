#!/usr/bin/env python3
"""Insert an explicit '本章关键概念' block right after every major chapter heading."""
from __future__ import annotations

from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
TARGETS = {
    "auto": (
        ROOT / "outlines/自动控制理论1/自动控制理论1_期末复习提纲_修订版.md",
        ROOT / "docs/keyconcepts/raw/outline-auto.json",
    ),
    "or": (
        ROOT / "outlines/运筹学/运筹学_期末复习提纲_修订版.md",
        ROOT / "docs/keyconcepts/raw/outline-or.json",
    ),
    "ai": (
        ROOT / "outlines/人工智能原理/人工智能原理_期末复习提纲.md",
        ROOT / "docs/keyconcepts/raw/outline-ai.json",
    ),
}


def block_for(chapter: dict) -> str:
    lines = ["> **本章关键概念**", ">"]
    for item in chapter["key_concepts"]:
        lines.append(
            f"> - **{escape_inline(item['term'])}**：{escape_inline(item['definition'])} "
            f"**作用：**{escape_inline(item['role'])}"
        )
    return "\n".join(lines)


SYMBOL_MATH = {
    "ȳ": r"$\bar{y}$", "α": r"$\alpha$", "β": r"$\beta$", "γ": r"$\gamma$",
    "δ": r"$\delta$", "ε": r"$\epsilon$", "ζ": r"$\zeta$", "η": r"$\eta$",
    "θ": r"$\theta$", "λ": r"$\lambda$", "μ": r"$\mu$", "π": r"$\pi$",
    "σ": r"$\sigma$", "φ": r"$\phi$", "ω": r"$\omega$", "Σ": r"$\Sigma$",
    "∞": r"$\infty$", "ᵀ": r"$^{T}$", "⁺": r"$^{+}$", "⁻": r"$^{-}$",
    "₁": r"$_{1}$", "₂": r"$_{2}$", "∂": r"$\partial$", "∇": r"$\nabla$",
    "∈": r"$\in$", "∫": r"$\int$", "≠": r"$\neq$", "≤": r"$\leq$",
    "≥": r"$\geq$", "⊙": r"$\odot$", "⌈": r"$\lceil$", "⌉": r"$\rceil$",
    "⌊": r"$\lfloor$", "⌋": r"$\rfloor$", "′": "'",
}


INLINE_MATH_RE = re.compile(r"(\$[^$\n]+\$)")


def escape_plain_text(s: str) -> str:
    """Escape Markdown-sensitive characters outside inline math."""
    for ch in "\\*_<>[]|`~^{}&%#$":
        s = s.replace(ch, "\\" + ch)
    for ch, replacement in SYMBOL_MATH.items():
        s = s.replace(ch, replacement)
    return s


def escape_inline(s: str) -> str:
    """Escape prose while preserving already-typed inline `$...$` math."""
    parts = INLINE_MATH_RE.split(s)
    for index in range(0, len(parts), 2):
        parts[index] = escape_plain_text(parts[index])
    s = "".join(parts)
    return add_space_after_math(s)


def add_space_after_math(s: str) -> str:
    """Pandoc does not close inline math when the closing $ is followed by a digit.

    Scan dollar delimiters as a sequence instead of using an overlapping regex: a
    regex can treat the opening $ of a following math span (starting with a digit)
    as the closing $ of the previous span and insert a space *inside* that span.
    """
    out: list[str] = []
    in_math = False
    for index, ch in enumerate(s):
        out.append(ch)
        escaped = index > 0 and s[index - 1] == "\\"
        if ch == "$" and not escaped:
            if in_math:
                in_math = False
                if index + 1 < len(s) and s[index + 1].isdigit():
                    out.append(" ")
            else:
                in_math = True
    return "".join(out)


def replace_chapter_block(text: str, heading: str, block: str) -> str:
    """Replace the existing chapter key-concept block, or insert one after the heading."""
    lines = text.splitlines()
    matches = [i for i, line in enumerate(lines) if line == heading]
    if len(matches) != 1:
        raise SystemExit(f"expected exactly one heading {heading!r}, found {len(matches)}")
    head_index = matches[0]
    cursor = head_index + 1
    while cursor < len(lines) and lines[cursor].strip() == "":
        cursor += 1
    if cursor < len(lines) and lines[cursor].strip() == "> **本章关键概念**":
        block_end = cursor
        while block_end < len(lines) and lines[block_end].lstrip().startswith(">"):
            block_end += 1
    else:
        block_end = cursor
    # Absorb the blank lines that separate the old block (or heading) from the following content.
    while block_end < len(lines) and lines[block_end].strip() == "":
        block_end += 1
    new_lines = [""] + block.splitlines()
    if block_end < len(lines):
        new_lines.append("")
    lines[head_index + 1 : block_end] = new_lines
    return "\n".join(lines) + ("\n" if text.endswith("\n") else "")


def validate_math_fields(data: dict, data_path: Path) -> None:
    """Fail fast when source prose still contains un-typeset math tokens."""
    for chapter in data["chapters"]:
        for item in chapter["key_concepts"]:
            for field in ("term", "definition", "role"):
                s = item[field]
                if s.count("$") % 2:
                    raise SystemExit(f"unbalanced math delimiters: {data_path} / {item['term']} / {field}")
                stripped = INLINE_MATH_RE.sub("", s)
                for char in ("_", "^", "\\"):
                    if char in stripped:
                        raise SystemExit(
                            f"raw math character {char!r} outside $...$: "
                            f"{data_path} / {item['term']} / {field}"
                        )


def main() -> None:
    for key, (path, data_path) in TARGETS.items():
        data = json.loads(data_path.read_text(encoding="utf-8"))
        validate_math_fields(data, data_path)
        text = path.read_text(encoding="utf-8")
        for chapter in data["chapters"]:
            text = replace_chapter_block(text, chapter["heading"], block_for(chapter))
        path.write_text(text, encoding="utf-8")
        print("updated", path)
        print("chapter key-concept blocks:", text.count("> **本章关键概念**"))


if __name__ == "__main__":
    main()
