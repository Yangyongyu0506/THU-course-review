"""在项目根目录运行 ./bin/uv run python outlines/人工智能原理/check_stems.py"""
from pathlib import Path
from collections import Counter
import re
import pymupdf

ROOT = Path(__file__).resolve().parent
FILE = ROOT / "人工智能原理_期末复习提纲.md"
RAW = ROOT.parents[1] / "materials/人工智能原理/raw"
QUESTION = re.compile(r"(?m)^(?:#{1,6}\s+)?(?:\*\*)?(例题|附加练习|附练|自测题?)[ \t]*(\d+)(.*)$")
PLACEHOLDER = re.compile(r"TODO|待补|TBD|placeholder|见课件|见讲义|如上题|同上|某系统|必考", re.I)


def check():
    s = FILE.read_text(encoding="utf-8")
    assert not PLACEHOLDER.search(s), PLACEHOLDER.search(s)
    assert "截至 2026-12-28 未发布考试范围；以下按全部上传课件复习，不代表官方范围" in s
    chapters = list(re.finditer(r"(?m)^# 第 (\d+) 章", s))
    assert [int(m[1]) for m in chapters] == list(range(11))
    for i, m in enumerate(chapters):
        chapter = s[m.start():chapters[i+1].start() if i < 10 else s.index("# 附录")]
        assert "考点地图" in chapter and "|:" in chapter, i
    files = re.findall(r"人工智能原理_第\d{2}讲_[^|\n]+?\.mp4", s)
    plan = (ROOT.parents[1]/"docs/series-plan-ai.md").read_text()
    assert len(files) == len(set(files)) == 11
    assert all(name in plan and f"第{i:02}讲" in name for i, name in enumerate(files, 1))
    matches = list(QUESTION.finditer(s))
    assert not re.search(r"(?m)^#+\s*(附加练习|附练|自测题?|例题(?!速查))(?![ \t]*\d)",s)
    assert [m[2] for m in matches if m[1]=="例题"] == [f"{i:02}" for i in range(1,47)]
    assert all(s.count("**"+key+"**")==len(matches) for key in ("题干","出处","解答"))
    counts = Counter()
    rows = []
    for m in matches:
        n = m[2]
        chapter = max(int(h[1]) for h in chapters if h.start() < m.start())
        counts[chapter] += 1
        block = re.split(r"(?m)^#|^\\newpage", s[m.end():], maxsplit=1)[0]
        match = re.fullmatch(r"\s*\*\*题干\*\*\n\n(.+?)\n\n\*\*出处\*\*　([^\n]+)\n\n\*\*解答\*\*\n\n(.+?)\s*", block, re.S)
        assert match, n
        stem, ref, answer = match.groups()
        assert len(stem)>45 and len(answer)>60 and m[3].strip(), n
        assert not re.search(r"见[《第图表]|参见|参照|第\s*\d+\s*[页题]|\.pdf|如图|如表|同前|上例|上题|前题|上一题|题略|沿用|课件|讲义|上述|同题",stem), n
        assert re.search("求|判断|比较|解释|说明|写|验证|计算|哪些|列|执行|给出|多少|做|确定|能否|分别|证明",stem),n
        assert "自拟例题" in ref or "改编" in ref, n
        src = re.search(r"(教案|讲义)《(Lecture \d+\.pdf)》第 ([\d、–]+) 页",ref)
        assert src, ref
        with pymupdf.open(RAW / ("电子"+src[1]) / src[2]) as doc:
            for span in src[3].split("、"):
                lo,*hi=map(int,span.split("–"))
                assert 1<=lo<=(hi or [lo])[0]<=len(doc), ref
        rows.append((n,chapter,m[3].strip(),ref))
    assert min(counts[i] for i in range(11)) >= 2
    print("PASS | 11 章 | 视频文件名 11/11 | 各章题数", [counts[i] for i in range(11)])
    print(f"PASS | {len(rows)} 题 | 独立题干 → 出处 → 解答 | 引用页码均在原件内 | 占位及转引式题干 0")
    return rows


def check_pdf(rows):
    with pymupdf.open(FILE.with_suffix(".pdf")) as doc:
        assert len(doc) == 64
        assert sum(len(p.get_image_info()) for p in doc) == 22
        assert all(abs(p.rect.width-595.28)<1 and abs(p.rect.height-841.89)<1 for p in doc)
        text = [p.get_text() for p in doc]
        assert "目录" in text[0] and len(doc.get_toc())>=14
        assert not re.search(r"[\ufffd\uffff\x00]","".join(text))
        ids = {}
        for i,(p,t) in enumerate(zip(doc,text),1):
            assert all(39 < b[0] and b[2] < 556 and b[3] < 799 for b in p.get_text("blocks")), i
            headings = re.findall(r"例题\s*(\d{2})(?![–\d])",t)
            assert len(headings)==t.count("\n题干")==t.count("\n解答"), (i,headings)
            for n in headings:
                assert n not in ids
                ids[n]=i
        assert list(ids)==[r[0] for r in rows]
        print(f"PASS | PDF {len(doc)} 页 A4 | 目录、正文边界、题号及同页题干与解答 {len(ids)}/{len(rows)}")
        return ids

if __name__=="__main__":
    check_pdf(check())
