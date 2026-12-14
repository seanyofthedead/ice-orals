#!/usr/bin/env python3
"""Build scripts and deck notes from scripts/*.md, with compliance gates.

Usage:
  python tools/build.py               # gates + build/ outputs for the whole team
  python tools/build.py --only Sean   # also Sean's reading + paste versions (includes his intro)
  python tools/build.py --check       # gates only (exit 1 on any FAIL)

Markup (body below the --- front matter):
  layered: true  -> unmarked text is RED (always spoken); [[Y:...]] add on yellow; [[G:...]] full/green only
  layered: false -> unmarked text is plain (teammates' unlayered text); [[R:..]]/[[Y:..]]/[[G:..]] still honored
  > text         -> cue/note: not spoken, not timed, not written to notes
  blank line     -> new paragraph

Hard gates (FAIL): RED time <= target per timed section; RED total <= total_limit (intros excluded per ITO);
every required phrase in tools/rules.json present in the RED text. Banned style words = WARN.
Timing signal during the run: Gary posts green/yellow/red emojis; read GREEN (all), YELLOW (red+yellow) or RED only.
"""
import json, re, sys, html, argparse, pathlib
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES = json.loads((ROOT / "tools/rules.json").read_text())
WPM = RULES["wpm_by_presenter"]
TOK = re.compile(r"\[\[([RYG]):(.*?)\]\]", re.S)
LEVELS = (("red", "RN"), ("yellow", "RYN"), ("green", "RYGN"))
HL = {"R": WD_COLOR_INDEX.RED, "Y": WD_COLOR_INDEX.YELLOW, "G": WD_COLOR_INDEX.BRIGHT_GREEN}
SHADE = {"R": "F4B6C2", "Y": "FFE699", "G": "C6EFCE"}
CSS = {"R": "background-color:#FF0000;color:#FFFFFF", "Y": "background-color:#FFFF00", "G": "background-color:#00FF00", "N": ""}


def secs_of(t):
    m = re.match(r"\s*(\d+):(\d\d)", t or "")
    return int(m.group(1)) * 60 + int(m.group(2)) if m else None


def fmt(s):
    return "%d:%02d" % divmod(round(s), 60)


def parse_block(block, base):
    frags, pos = [], 0
    for m in TOK.finditer(block):
        if m.start() > pos:
            frags.append((base, block[pos:m.start()]))
        frags.append((m.group(1), m.group(2)))
        pos = m.end()
    if pos < len(block):
        frags.append((base, block[pos:]))
    return frags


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
        layered = meta.get("layered") == "true"
        paras = []
        for b in [b.strip() for b in re.split(r"\n\s*\n", body.strip()) if b.strip()]:
            if b.startswith(">"):
                paras.append([("CUE", b.lstrip("> ").strip())])
            else:
                paras.append(parse_block(" ".join(b.split()) if not TOK.search(b) else b.replace("\n", " "), "R" if layered else "N"))
        meta["paras"] = paras
        meta["rate"] = next((v for k, v in WPM.items() if k != "default" and k.lower() in meta["presenter"].lower()), WPM["default"])
        meta["text"] = {lvl: text(paras, keep) for lvl, keep in LEVELS}
        meta["est"] = {lvl: len(t.split()) / meta["rate"] * 60 for lvl, t in meta["text"].items()}
        out.append(meta)
    return out


def text(paras, keep):
    return "\n\n".join(" ".join("".join(x for l, x in p if l in keep).split()) for p in paras if p[0][0] != "CUE" and "".join(x for l, x in p if l in keep).strip())


def gates(secs):
    fails, total = 0, 0
    print(f"{'section':30} {'presenter':10} {'target':>7} {'red':>6} {'yellow':>7} {'green':>6}  result (red vs target)")
    for s in secs:
        tgt, e = secs_of(s["target"]), s["est"]
        if not s["count_time"]:
            res = "not counted"
        elif tgt is None:
            res = "no target"
        elif e["red"] > tgt:
            res = f"FAIL +{fmt(e['red'] - tgt)}"; fails += 1
        else:
            res = f"ok (-{fmt(tgt - e['red'])})"
        if s["count_time"]:
            total += e["red"]
        print(f"{s['id']:30} {s['presenter'][:10]:10} {s['target'][:7]:>7} {fmt(e['red']):>6} {fmt(e['yellow']):>7} {fmt(e['green']):>6}  {res}")
        red = s["text"]["red"].lower()
        miss = [r for r in RULES["required"].get(s["id"], []) if r.lower() not in red]
        if miss:
            fails += 1; print(f"   FAIL red text missing required: {miss}")
        bad = [b for b in RULES["banned_everywhere"] if b.lower() in s["text"]["green"].lower()]
        if bad:
            print(f"   WARN style words: {bad}")
    lim = secs_of(RULES["total_limit"])
    if total > lim:
        fails += 1
    print(f"\nTOTAL (red, timed sections): {fmt(total)} / {RULES['total_limit']}  {'ok' if total <= lim else 'FAIL +' + fmt(total - lim)}")
    print(f"{fails} FAIL(s)")
    return fails


def shade(run, fill):
    rPr = run._r.get_or_add_rPr(); s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), fill); rPr.append(s)


def times_line(s):
    e = s["est"]
    if abs(e["red"] - e["green"]) < 0.5:
        return f"Time {fmt(e['red'])} | target {s['target']}"
    return f"Red {fmt(e['red'])} | Yellow {fmt(e['yellow'])} | Green {fmt(e['green'])} | target {s['target']}"


def doc(title, size):
    d = Document()
    for sec in d.sections:
        sec.left_margin = sec.right_margin = Inches(0.8)
    d.styles["Normal"].font.name = "Calibri"; d.styles["Normal"].font.size = Pt(size)
    d.add_heading(title, 1)
    return d


def write_paste(secs, path, title):
    """Word built-in highlights (survive paste into Word Online in Edge/Chrome); red = white text. Plus .html."""
    d = doc(title, 13)
    H = [f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title><style>body{{font-family:Calibri,Arial,sans-serif;font-size:13pt;max-width:800px;margin:24px auto;line-height:1.5}}</style></head><body><h2>{html.escape(title)}</h2>"]
    colored = any(l in HL for s in secs for p in s["paras"] for l, _ in p)
    for l, t in ((("R", "RED: read only red"), ("Y", "YELLOW: read red + yellow"), ("G", "GREEN: read everything")) if colored else ()):
        r = d.add_paragraph().add_run(t); r.font.highlight_color = HL[l]
        if l == "R":
            r.font.color.rgb = RGBColor(255, 255, 255)
        H.append(f"<p><span style='{CSS[l]}'>{t}</span></p>")
    for s in secs:
        head = (f"Slide {s['slide_label']}: " if s["slide_label"] != "Intro" else "") + f"{s['title']} ({s['presenter']})"
        d.add_heading(head, 2); d.add_paragraph(times_line(s))
        H.append(f"<h3>{html.escape(head)}</h3><p>{times_line(s)}</p>")
        for p in s["paras"]:
            par, hp = d.add_paragraph(), []
            for l, x in p:
                r = par.add_run(x)
                if l == "CUE":
                    r.italic = True; hp.append(f"<i>{html.escape(x)}</i>"); continue
                if l in HL:
                    r.font.highlight_color = HL[l]
                if l == "R":
                    r.font.color.rgb = RGBColor(255, 255, 255)
                hp.append(f"<span style='{CSS[l]}'>{html.escape(x)}</span>")
            H.append("<p>" + "".join(hp) + "</p>")
    H.append("</body></html>")
    d.save(path)
    pathlib.Path(str(path).replace(".docx", ".html")).write_text("\n".join(H), encoding="utf-8")


def write_reading(secs, path, title):
    """Large print, soft colors, one section per page, for reading at the podium/camera."""
    d = doc(title, 15)
    if any(l in SHADE for s in secs for p in s["paras"] for l, _ in p):
        p = d.add_paragraph()
        for l, t in (("R", "Pink = always say (red signal). "), ("Y", "Yellow = add on yellow. "), ("G", "Green = add on green (full).")):
            shade(p.add_run(t), SHADE[l])
    for i, s in enumerate(secs):
        if i:
            d.add_page_break()
        d.add_heading((f"Slide {s['slide_label']}: " if s["slide_label"] != "Intro" else "") + s["title"], 2)
        d.add_paragraph(times_line(s)).runs[0].bold = True
        for para in s["paras"]:
            q = d.add_paragraph(); q.paragraph_format.space_after = Pt(10); q.paragraph_format.line_spacing = 1.3
            for l, x in para:
                r = q.add_run(x)
                if l == "CUE":
                    r.italic = True
                elif l in SHADE:
                    shade(r, SHADE[l])
    d.save(path)


def write_notes(secs, out):
    from pptx import Presentation
    prs = Presentation(ROOT / "current/team-deck.pptx")
    by = {}
    for s in secs:
        if s["write_notes"]:
            by.setdefault(s["deck_slide"], []).append(s["text"]["green"])
    for n, texts in by.items():
        prs.slides[n - 1].notes_slide.notes_text_frame.text = "\n\n".join(texts)
    prs.save(out)
    return sorted(by)


def presenter_sections(secs, name):
    """A presenter's sections, plus their own paragraph from the introductions."""
    out = []
    for s in secs:
        if s["id"].startswith("00-intro"):
            mine = [p for p in s["paras"] if any(name.lower() in x.lower() and "i'm" in x.lower() for _, x in p[:1])]
            if mine:
                out.append(dict(s, title="Opening introduction (not timed)", slide_label="Intro", presenter=name, target="untimed",
                                paras=mine, est={lvl: len(text(mine, keep).split()) / s["rate"] * 60 for lvl, keep in LEVELS}))
        elif name.lower() in s["presenter"].lower():
            out.append(s)
    return out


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
    write_paste(secs, b / "team-script-paste.docx", "ICE OFM orals: full team script")
    if a.only:
        mine = presenter_sections(secs, a.only)
        write_reading(mine, b / f"script-{a.only}-reading.docx", f"{a.only}'s script: read by timing signal")
        write_paste(mine, b / f"script-{a.only}-paste.docx", f"{a.only}'s script (paste-friendly)")
    print("deck notes (green text) written for deck slides", write_notes(secs, b / "team-deck-with-notes.pptx"))
    if fails:
        print("NOT COMPLIANT: fix every FAIL before sharing.")
        sys.exit(1)


if __name__ == "__main__":
    main()
