# ice-orals

Working repo for Team Empirical's ICE OFM orals (12/16/2026). Edit the scripts as markdown, then run the compliance gates and rebuild the script and deck notes.

```
current/   latest: team-deck.pptx (28 slides, no boneyard, Sean's notes), team-script-v46.docx, sean-script-v46-reading.docx, sean-script-v46-paste.docx/.html
source/    PWS, ITO (+ .txt for agents), Copilot analysis 12/14, team script 12/13 with comments, transcripts
scripts/   one .md per slide section, every presenter (front matter: presenter, deck slide, target)
tools/     build.py, rules.json (required/banned phrases), requirements.txt
build/     generated output (git-ignored)
archive/   superseded files
AGENTS.md  rules, ownership, targets; agents read this first
```

## Start
```
pip install -r tools/requirements.txt
python tools/build.py --check        # hard gates: section times, 60:00 total, required PWS/ITO phrases
python tools/build.py --only Sean    # build/team-script.docx, build/script-Sean.docx, build/team-deck-with-notes.pptx
```
Sean's sections are color-layered: red always, yellow on a yellow signal, green in full. Red must fit the target. Teammates' sections are plain until someone layers them. Words-per-minute rates are in `tools/rules.json`: Sean's is 115, and teammates' are estimated from their 12/13 self-timings. Recalibrate them from stopwatch runs.

## Freshness (read this)
- Sean's sections (08, 11, 27, and his intro paragraph) are v45 plain from 12/14, and each fits its target.
- **Every teammate's section comes from the 12/13 team script.** It doesn't include their edits since then, the Copilot changes, Jennifer's FBI slide text, or Melissa's 12/14 updates. Pull the latest from the shared doc before editing their sections.
- Teammates' files may include coaching notes or old drafts mixed in with spoken text, so their estimated times may be off until those lines are cleaned up or marked with `>`.
- Section 19 (CA3 FEMA/USCIS part) still has Sean's old text, and no presenter is assigned.
- `current/team-deck.pptx` is TEMPLATE 3 (12/13) with Sean's v44 slides swapped in. The acronym slide added later isn't in it.
- The build checks phrases and timing at 115 wpm. It doesn't fact-check, so verify every number against a source.
