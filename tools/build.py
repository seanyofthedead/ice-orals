#!/usr/bin/env python3
"""Build the plain team script and deck notes from scripts/*.md, with compliance gates.

Usage:
  python tools/build.py               # gates + build/team-script.docx + build/team-deck-with-notes.pptx
  python tools/build.py --check       # gates only (exit 1 on any FAIL)
  python tools/build.py --only Sean   # also writes build/script-Sean.docx

Hard gates (FAIL):
  1. each timed section's estimated time <= its target
  2. total of timed sections <= total_limit (60:00; introductions excluded per ITO)
  3. every required PWS/ITO phrase in tools/rules.json is spoken in its section
Soft check (WARN): banned style words.

Markdown body: plain spoken text, blank line between paragraphs.
Lines starting with '>' are cues/notes: not spoken, not timed, not written to notes.
"""
import json, re, sys, argparse, pathlib
from docx import Document
from docx.shared import Pt, Inches

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES = json.loads((ROOT / "tools/rules.json").read_text())
WPM = RULES["wpm_by_presenter"]


def secs_of(t):
    m = re.match(r"\s*(\d+):(\d\d)", t or "")
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def fmt(s):
    return "%d:%02d" % divmod(round(s), 60)


def load():
    out = []
    for f in sorted((ROOT / "scripts").glob("*.md")):
        _, fm, body = f.read_text(encoding="utf-8").split("---", 2)
        meta = {}
        for line in fm.strip().splitlines():
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"')
        meta["deck_slide"] = int(meta["deck_slide"])
        meta["write_notes"] = meta.get("write_notes") == "true"
        meta["count_time"] = meta.get("count_time", "true") != "false"
        blocks = [b.strip() for b in re.split(r"\n\s*\n", body.strip()) if b.strip()]
        meta["paras"] = [(b.startswith(">"), b.lstrip("> ").strip() if b.startswith(">") else " ".join(b.split())) for b in blocks]
        meta["spoken"] = " ".join(t for cue, t in meta["paras"] if not cue)
        rate = next((v for k, v in WPM.items() if k != "default" and k.lower() in meta["presenter"].lower()), WPM["default"])
        meta["words"] = len(meta["spoken"].split())
        meta["est"] = meta["words"] / rate * 60
        meta["rate"] = rate
        out.append(meta)
    return out


def gates(secs):
    fails = 0
    print(f"{'section':32} {'presenter':10} {'wpm':>4} {'words':>5} {'est':>6} {'target':>7}  result")
    total = 0
    for s in secs:
        tgt = secs_of(s["target"])
        res = ""
        if not s["count_time"]:
            res = "not counted"
        elif tgt is None:
            res = "no target"
        elif s["est"] > tgt:
            res = f"FAIL +{fmt(s['est'] - tgt)}"; fails += 1
        else:
            res = f"ok (-{fmt(tgt - s['est'])})"
        if s["count_time"]:
            total += s["est"]
        print(f"{s['id']:32} {s['presenter'][:10]:10} {s['rate']:>4} {s['words']:>5} {fmt(s['est']):>6} {s['target'][:7]:>7}  {res}")
        low = s["spoken"].lower()
        miss = [r for r in RULES["required"].get(s["id"], []) if r.lower() not in low]
        if miss:
            fails += 1; print(f"   FAIL missing required: {miss}")
        bad = [b for b in RULES["banned_everywhere"] if b.lower() in low]
        if bad:
            print(f"   WARN style words: {bad}")
    lim = secs_of(RULES["total_limit"])
    flag = "ok" if total <= lim else f"FAIL +{fmt(total - lim)}"
    if total > lim:
        fails += 1
    print(f"\nTOTAL timed sections: {fmt(total)} / limit {RULES['total_limit']}  {flag}")
    print(f"{fails} FAIL(s)")
    return fails


def write_docx(secs, path, title):
    d = Document()
    for sec in d.sections:
        sec.left_margin = sec.right_margin = Inches(0.8)
    d.styles["Normal"].font.name = "Calibri"; d.styles["Normal"].font.size = Pt(13)
    d.add_heading(title, 1)
    for s in secs:
        d.add_heading(f"Slide {s['slide_label']}: {s['title']} ({s['presenter']}) target {s['target']}, est. {fmt(s['est'])}", 2)
        for cue, t in s["paras"]:
            p = d.add_paragraph()
            r = p.add_run(t)
            r.italic = cue
    d.save(path)


def write_notes(secs, out):
    from pptx import Presentation
    prs = Presentation(ROOT / "current/team-deck.pptx")
    by = {}
    for s in secs:
        if s["write_notes"]:
            by.setdefault(s["deck_slide"], []).append("\n\n".join(t for cue, t in s["paras"] if not cue))
    for n, texts in by.items():
        prs.slides[n - 1].notes_slide.notes_text_frame.text = "\n\n".join(texts)
    prs.save(out)
    return sorted(by)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--only")
    a = ap.parse_args()
    secs = load()
    fails = gates(secs)
    if a.check:
        sys.exit(1 if fails else 0)
    b = ROOT / "build"; b.mkdir(exist_ok=True)
    write_docx(secs, b / "team-script.docx", "ICE OFM orals: full team script")
    if a.only:
        write_docx([s for s in secs if a.only.lower() in s["presenter"].lower()], b / f"script-{a.only}.docx", f"ICE OFM orals: {a.only}'s script")
    print("deck notes written for deck slides", write_notes(secs, b / "team-deck-with-notes.pptx"))
    if fails:
        print("NOT COMPLIANT: fix every FAIL before sharing.")
        sys.exit(1)


if __name__ == "__main__":
    main()
