#!/usr/bin/env python3
"""Convert a course review Markdown file to a styled PDF via pandoc + xelatex."""
from __future__ import annotations
import argparse
import tempfile
from pathlib import Path
import pypandoc

HEADER_TEMPLATE = r"""
\usepackage{xcolor}
\usepackage{fancyhdr}
\usepackage{titlesec}
\usepackage{etoolbox}
\definecolor{navy}{HTML}{17324D}
\definecolor{accent}{HTML}{0B6E99}
\definecolor{accent2}{HTML}{B45309}
\definecolor{muted}{HTML}{516170}
\definecolor{rulegray}{HTML}{D6DEE5}
\definecolor{softbg}{HTML}{F4F7F9}
\definecolor{softamber}{HTML}{FFF7E6}
\definecolor{softred}{HTML}{FDECEC}
\definecolor{softgreen}{HTML}{EAF6EF}

\setlength{\parindent}{0pt}
\setlength{\parskip}{0.55em}
\renewcommand{\arraystretch}{1.22}
\setlength{\emergencystretch}{3em}

\AtBeginEnvironment{quote}{\sloppy}

\titleformat{\section}{\Large\bfseries\color{navy}}{}{0pt}{}
\titleformat{\subsection}{\large\bfseries\color{accent}}{}{0pt}{}
\titleformat{\subsubsection}{\normalsize\bfseries\color{navy}}{}{0pt}{}
\titleformat{\paragraph}[runin]{\normalsize\bfseries\color{accent2}}{}{0pt}{}
\titleformat{\subparagraph}[runin]{\normalsize\bfseries\color{muted}}{}{0pt}{}
\titlespacing*{\section}{0pt}{1.15em}{0.55em}
\titlespacing*{\subsection}{0pt}{0.85em}{0.35em}

\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small\color{muted}__HEADER_LEFT__}
\fancyhead[R]{\small\color{muted}\thepage}
\renewcommand{\headrulewidth}{0.4pt}
\renewcommand{\headrule}{\hbox to\headwidth{\color{rulegray}\leaders\hrule height \headrulewidth\hfill}}
\fancypagestyle{plain}{\fancyhf{}\fancyhead[L]{\small\color{muted}__HEADER_LEFT__}\fancyhead[R]{\small\color{muted}\thepage}}

"""

def latex_escape(s: str) -> str:
    return (
        s.replace("\\", r"\textbackslash{}")
        .replace("&", r"\&")
        .replace("%", r"\%")
        .replace("$", r"\$")
        .replace("#", r"\#")
        .replace("_", r"\_")
        .replace("{", r"\{")
        .replace("}", r"\}")
        .replace("~", r"\textasciitilde{}")
        .replace("^", r"\textasciicircum{}")
    )

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--header-left", default="期末复习提纲")
    ap.add_argument("--title", default="")
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--no-toc", action="store_true")
    ap.add_argument("--toc-depth", type=int, default=2)
    args = ap.parse_args()

    src = Path(args.input).resolve()
    out = Path(args.output).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    header = (
        HEADER_TEMPLATE.replace("__HEADER_LEFT__", latex_escape(args.header_left))
        .replace("__PDF_TITLE__", latex_escape(args.title or src.stem))
    )
    extra = [
        "--pdf-engine=xelatex",
        "-V", "CJKmainfont=Noto Serif CJK SC",
        "-V", "CJKsansfont=Noto Sans CJK SC",
        "-V", "CJKmonofont=Noto Sans Mono CJK SC",
        "-V", "geometry:margin=2.15cm",
        "-V", "fontsize=11pt",
        "-V", "linestretch=1.32",
        "-V", "colorlinks=true",
        "-V", "linkcolor=accent",
        "-V", "urlcolor=accent",
        "-V", "toccolor=accent",
        "-V", "toc-title=目录",
    ]
    if not args.no_toc:
        extra += ["--toc", f"--toc-depth={args.toc_depth}"]
    if args.title:
        extra += [f"--metadata=title:{args.title}"]
        header = header.replace("__PDF_TITLE__", latex_escape(args.title))
    if args.subtitle:
        extra += [f"--metadata=subtitle:{args.subtitle}"]
    with tempfile.TemporaryDirectory() as td:
        hpath = Path(td) / "header.tex"
        hpath.write_text(header, encoding="utf-8")
        extra += [f"--include-in-header={hpath}"]
        pypandoc.convert_file(str(src), "pdf", outputfile=str(out), extra_args=extra)
    print(f"Wrote {out} ({out.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
