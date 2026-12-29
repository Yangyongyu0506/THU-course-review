"""Generic Manim scene for the short '关键概念' opener.

Inputs are supplied through environment variables:
  KC_SPEC     JSON: course, course_short, number, title, accent, concepts[]
  KC_TIMELINE JSON: timeline.json produced by scripts/tts_sections.py
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
from manim import *

BG = "#05090F"
P = "#0B1927"
Q = "#112739"
W = "#F4F9FF"
D = "#A6BBD1"
L = "#34516C"
C = "#13EBD6"
B = "#409FFF"
G = "#9AF43F"
Y = "#FFDA45"
O = "#FF9139"
R = "#FF5779"
V = "#BB95FF"
FONT = "Noto Sans CJK SC"
TRANSITION = 0.5


def xy(x: float, y: float) -> np.ndarray:
    return np.array([x, y, 0.0])


def text(s: str, size: int, color: str, weight: str = BOLD, max_width: float | None = None) -> Text:
    obj = Text(s, font=FONT, font_size=size, color=color, weight=weight)
    if max_width and obj.width > max_width:
        obj.scale_to_fit_width(max_width)
    return obj


def box(x: float, y: float, w: float, h: float, fill: str = P, stroke: str = L,
        radius: float = 0.16, stroke_width: float = 2.0) -> RoundedRectangle:
    return RoundedRectangle(
        width=w, height=h, corner_radius=min(radius, h / 2),
        stroke_color=stroke, stroke_width=stroke_width,
        fill_color=fill, fill_opacity=1,
    ).move_to(xy(x, y))


def chip(s: str, x: float, y: float, w: float, h: float, fill: str, stroke: str,
         fg: str, size: int = 22, max_text_width: float | None = None) -> VGroup:
    return VGroup(
        box(x, y, w, h, fill=fill, stroke=stroke, radius=0.15),
        text(s, size, fg, max_width=max_text_width or (w - 0.28)).move_to(xy(x, y)),
    )


def clipped_wrap(s: str, limit: int = 21) -> list[str]:
    """Break Chinese narration text into readable card lines without orphan punctuation."""
    s = s.replace("\n", " ").strip()
    if not s:
        return [""]
    lines: list[str] = []
    rest = s
    punctuation = "，。；：、？！）】》"
    while len(rest) > limit:
        cut = limit
        # Prefer a punctuation boundary in the second half of the line.
        window = rest[:limit]
        for i in range(limit - 1, max(limit // 2, limit - 8) - 1, -1):
            if window[i] in punctuation:
                cut = i + 1
                break
        # Avoid breaking an ASCII word if possible.
        if cut < len(rest) and rest[cut - 1].isalnum() and rest[cut].isalnum():
            j = cut
            while j > 0 and rest[j - 1].isalnum():
                j -= 1
            if j >= limit // 2:
                cut = j
        lines.append(rest[:cut].strip())
        rest = rest[cut:].strip()
    lines.append(rest)
    return lines


def definition_block(s: str, x_left: float = -3.95, top: float = 0.40,
                     width: float = 9.75, max_height: float = 1.20) -> VGroup:
    lines = clipped_wrap(s)
    objs = VGroup(*[text(line, 27, W, weight=NORMAL, max_width=width) for line in lines])
    objs.arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    if objs.width > width:
        objs.scale_to_fit_width(width)
    if objs.height > max_height:
        objs.scale_to_fit_height(max_height)
    objs.align_to(xy(x_left, top), LEFT).align_to(xy(x_left, top), UL)
    return objs


class KeyConceptIntro(Scene):
    def header(self, spec: dict) -> VGroup:
        accent = spec["accent"]
        line = Line(xy(-6.50, 3.47), xy(6.50, 3.47), color=L, stroke_width=2)
        tag = chip("关键概念", -5.73, 3.47, 1.84, 0.60, accent, accent, BG, 25)
        label = text(
            f"{spec['course_short']}   /   第 {spec['number']} 讲",
            24, D, weight=NORMAL, max_width=5.4,
        ).move_to(xy(4.05, 3.47))
        return VGroup(line, tag, label)

    def title_group(self, spec: dict) -> VGroup:
        concepts = spec["concepts"]
        accent = spec["accent"]
        course = text(spec["course_short"], 29, accent, max_width=6.0).move_to(xy(0, 2.52))
        lesson = chip(f"第 {spec['number']} 讲", 0, 1.91, 1.75, 0.55, O, O, BG, 23)
        title = text(spec["title"], 50, W, max_width=11.7).move_to(xy(0, 1.03))
        sub = text("先抓住 3 个关键概念，再进入例题与推导", 25, D, weight=NORMAL,
                   max_width=10.5).move_to(xy(0, 0.13))
        chips = VGroup()
        for i, concept in enumerate(concepts):
            x = -4.35 + i * 4.35
            chip_obj = chip(
                f"{i + 1:02d}   {concept['term']}",
                x, -1.18, 3.85, 0.62, P, L, D, 21, 3.45,
            )
            chips.add(chip_obj)
        return VGroup(course, lesson, title, sub, chips)

    def concept_group(self, spec: dict, idx: int) -> VGroup:
        concepts = spec["concepts"]
        accent = spec["accent"]
        concept_colors = [accent, Y, V]
        color = concept_colors[idx]
        concept = concepts[idx]

        tabs = VGroup()
        for i, item in enumerate(concepts):
            x = -4.35 + i * 4.35
            active = i == idx
            c = concept_colors[i]
            tabs.add(chip(
                f"{i + 1:02d}   {item['term']}",
                x, 2.52, 3.85, 0.56,
                c if active else P, c if active else L, BG if active else D,
                21, 3.45,
            ))

        card = box(0, 0.38, 12.55, 2.48, fill=P, stroke=color, radius=0.21, stroke_width=2.5)
        left_bar = box(-5.91, 0.38, 0.13, 2.14, fill=color, stroke=color, radius=0.05, stroke_width=0)
        number = text(f"{idx + 1:02d}", 62, color).move_to(xy(-5.17, 0.82))
        num_label = text("关键概念", 18, D, weight=NORMAL).move_to(xy(-5.17, 0.16))
        term = text(concept["term"], 40, color, max_width=9.35).move_to(xy(1.00, 1.00))
        # align term as a left block rather than centering in a huge empty box
        term.align_to(xy(-3.95, 1.00), LEFT).align_to(xy(-3.95, 1.00), UL)
        rule = Line(xy(-3.95, 0.62), xy(5.85, 0.62), color=L, stroke_width=2)
        definition = definition_block(concept["screen"])
        return VGroup(tabs, card, left_bar, number, num_label, term, rule, definition)

    def recap_group(self, spec: dict) -> VGroup:
        concepts = spec["concepts"]
        accent = spec["accent"]
        concept_colors = [accent, Y, V]
        heading = text("带着三个关键概念，进入本讲", 34, W, max_width=10.4).move_to(xy(0, 2.28))
        cards = VGroup()
        for i, item in enumerate(concepts):
            x = -4.35 + i * 4.35
            c = concept_colors[i]
            card = VGroup(
                box(x, 0.56, 3.82, 1.48, fill=P, stroke=c, radius=0.17, stroke_width=2.2),
                text(f"{i + 1:02d}", 22, c).move_to(xy(x - 1.47, 1.08)),
                text(item["term"], 27, W, max_width=3.32).move_to(xy(x, 0.50)),
            )
            cards.add(card)
        wires = VGroup(
            Line(xy(-2.44, 0.56), xy(-2.28, 0.56), color=L, stroke_width=3),
            Line(xy(2.28, 0.56), xy(2.44, 0.56), color=L, stroke_width=3),
        )
        next_tag = chip("接下来  ·  例题与推导", 0, -1.14, 5.35, 0.68, accent, accent, BG, 27, 4.9)
        return VGroup(heading, cards, wires, next_tag)

    def construct(self) -> None:
        spec = json.loads(Path(os.environ["KC_SPEC"]).read_text(encoding="utf-8"))
        timeline = json.loads(Path(os.environ["KC_TIMELINE"]).read_text(encoding="utf-8"))
        sections = timeline["sections"]
        durations = [float(s["visual_duration"]) for s in sections]
        if len(sections) != 5:
            raise RuntimeError(f"expected 5 timeline sections, got {len(sections)}")

        self.camera.background_color = BG
        header = self.header(spec)
        self.add(header)

        groups = [
            self.title_group(spec),
            self.concept_group(spec, 0),
            self.concept_group(spec, 1),
            self.concept_group(spec, 2),
            self.recap_group(spec),
        ]

        first = groups[0]
        self.play(FadeIn(first, shift=UP * 0.12), run_time=TRANSITION)
        self.wait(max(0.0, durations[0] - TRANSITION))
        previous = first
        for group, duration in zip(groups[1:], durations[1:]):
            self.play(
                FadeOut(previous),
                FadeIn(group, shift=UP * 0.10),
                run_time=TRANSITION,
            )
            self.wait(max(0.0, duration - TRANSITION))
            previous = group
