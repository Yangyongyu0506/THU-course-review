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


def escape_inline(s: str) -> str:
    """Keep mathematical punctuation literal, then render known symbols in math mode."""
    for ch in "\\*_<>[]|`$~^" + "{}" + "&%#":
        s = s.replace(ch, "\\" + ch)
    for ch, replacement in SYMBOL_MATH.items():
        s = s.replace(ch, replacement)
    # Pandoc does not close inline math when the closing $ is followed by a digit.
    s = re.sub(r"(\$[^$\n]+\$)(?=\d)", r"\1 ", s)
    return s


def main() -> None:
    for key, (path, data_path) in TARGETS.items():
        data = json.loads(data_path.read_text(encoding="utf-8"))
        text = path.read_text(encoding="utf-8")
        for chapter in data["chapters"]:
            heading = chapter["heading"]
            marker = heading + "\n"
            if marker not in text:
                raise SystemExit(f"heading not found: {heading!r} in {path}")
            if "> **本章关键概念**" in text and marker + "\n> **本章关键概念**" in text:
                # Already inserted for this chapter (idempotence).
                continue
            block = block_for(chapter)
            text = text.replace(marker, marker + "\n" + block + "\n", 1)
        path.write_text(text, encoding="utf-8")
        print("updated", path)
        print("remaining chapter headings:", sum(text.count(ch["heading"]) for ch in data["chapters"]))


if __name__ == "__main__":
    main()
