# ice-orals

Working repo for Team Empirical's ICE OFM orals (12/16/2026). Edit the scripts as markdown, then run the compliance gates and rebuild the script and deck notes.

```
current/   latest: team-deck.pptx (28 slides, no boneyard, Sean's notes), team-script-v74.docx, sean-script-v77-plain.docx, sean-script-v77-paste.html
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
All sections are plain spoken text, one version each, and must fit their targets (Sean, 12/14). Layer markup ([[Y:]]/[[G:]]) is still supported if the team asks for it. Words-per-minute rates are in `tools/rules.json`: Sean's is 115, and teammates' are estimated from their 12/13 self-timings. Recalibrate them from stopwatch runs.

## Freshness (read this)
- Sean's sections (08, 11, 27, and his intro paragraph) are plain from 12/14, and each fits its target. Innovation (27) is v50: Gary's framing "these are the apps you have that we'll use to create your tools" (1:50). 1A Experience (08) is v51 (2:10): FBI is the centerpiece per Jennifer (reimbursable agreement automation in Python, plus G-Invoicing and accrual automation); USCIS kept brief. Deck slide 9 FBI card text updated to match.
- **Every teammate's section comes from the 12/13 team script.** It doesn't include their edits since then, the Copilot changes, Jennifer's FBI slide text, or Melissa's 12/14 updates. Pull the latest from the shared doc before editing their sections.
- Teammates' files may include coaching notes or old drafts mixed in with spoken text, so their estimated times may be off until those lines are cleaned up or marked with `>`.
- v62 (12/15): Melissa and Jennifer edits from the shared team script: "the PWS calls Super Intelligence" (PWS 21), reimagine-not-automate line, "accounting lines", reuse by other branches; Innovation ends "Gary closes next."; Jennifer handoff into section 19 shortened; intro "collaborated across several internal efforts".
- v63 (12/15): slide comments. Task 1B: "Fund Balance with Treasury" capitalized, "The Approach in action", eliminations row "DHS-to-DHS differences reconciled; ICE-to-ICE (Self-I) differences worked down to immaterial" (Melissa), pain strip "ICE-to-ICE (Self-I) differences" (Jennifer asked what Self-Is are), footer drops "(PWS 2.3)" and ends with a period (still spoken). Innovation: eliminations card "Reconciles elimination differences" (Melissa). Scripts unchanged from v62.
- v64 (12/15): Task 1B headline worded like the other slide titles (Gina): "Team Empirical’s FM and AI experts apply one proven approach to every reconciliation problem."
- v65 (12/15): 1A Experience and Innovation headlines in the same pattern: "Team Empirical brings proven transformation methodologies and experienced practitioners who deliver measurable results for ICE, DHS Components and the FBI." / "Team Empirical builds one integrated tool on the apps you already have."
- v66 (12/15): Task 1B says "Under the PWS, they also validate balances before FSM cutover" (Melissa; Sean dropped "PWS 2.3"). 2:45.
- v67 (12/15): Innovation names "ELAINE, ICE's Databricks" and adds "Others build the platform; we build the accounting tools that run on it for OFM." (Allison facts, Gina differentiator; Deloitte not named). Trimmed "and other federal agencies" and "we estimate the effort and test around your close". 1:59.
- v68 (12/15 rehearsal): intro drops "collaborated across internal efforts" (Allison); Innovation "like Databricks, which ICE is building as ELAINE" (ELAINE not functional yet, Allison) and "abnormal balances before close" (Jennifer; slide card too); CA3 opener says FEMA already moved (Gina). Innovation 2:00, CA3 1:14. Intro and OPR proof say "48-hour tasker" (Sean), not "report"; never "congressional".
- v69 (12/15): no PWS section numbers (Sean): Task 1B "We Approve AI under the PWS", Innovation "ICE approval under the PWS", Approve box "PWS use-case approval, security, governance". Times unchanged.
- v70 (12/15, Gina rehearsal): Task 1B risks = ICE AI approval path we've worked through before (OCIO's AI intake, AI repository, DHS reporting), trading-partner late data kept; audit lens line ("Our people know FM and technology and bring an audit lens: we build for what auditors look for."); dropped "other branches can use it to pass TIER checks" and small trims. 2:45. Slide risk and controls strips updated.
- v71 (12/15): Task 1B adds back reuse: "and other FR&A branches can reuse its abnormal-balance checks without new TIER errors." Target raised to 2:52 (Sean OK); total 57:04.
- v72 (12/15): Innovation restores "and we estimate the effort and test around your close" (scheduling, ITO evaluation criteria); target 2:05 (Sean OK). Task 1B "these checks also validate balances"; "We Baseline; you Prioritize." 1A headline "ICE, DHS Components, and the FBI." to match team slide. Total 57:10.
- v73 (12/15 evening rehearsal): 1B opener no longer repeats Crystal; reuse line "to resolve TIER errors and prevent new ones" (Melissa); USSGL = accounts, not a standard (Jennifer; 1A, 1B, slide); USCIS "shares ICE's FSM cube" (Jennifer; 1A, CA3); FEMA "so they brought ours in" (Melissa); Innovation ends with Sean's own close (standing choice). Targets 1B 2:54, Innovation 2:16; total 57:20.
- v74 (12/15): 1A FBI order matches the team slide (billing 98%, accruals 60% of quarterly population, G-Invoicing across 56 agencies); slide 9 copy uses the team's FBI card text and headline. 2:10.
- v61 (12/14): Innovation script rewritten as one connected story (apps like Databricks as foundation, one integrated tool designed by accountants, control, proof, close), 1:59.
- v60 (12/14): slide 12 decluttered: example panel attached to the approach box with the 67% proof inside, pain-points strip, risks and controls in one slim strip, Reusable and FSM in the footer, circle wording (FFMS to CARS; Help resolve it).
- v59 (12/14, Jennifer and Gina email): say "the TFM"; standards order USSGL, FFMIA, the TFM, FMFIA, A-123; Task 1B warm open from Crystal and an accounting-behind-the-automation line; slide 12 table rows follow the PWS order (fund balance, payroll, intragovernmental, eliminations); slide 12 title leads with Team Empirical FM and AI experts (v58).
- v57 (12/14): Innovation slide is one solid navy platform with the six features joined inside, sitting on a grey Foundation layer; proof box plus two close tiles; close is "Ready to adapt. Steady service. Proven results."
- v54 (12/14): Innovation slide redrawn as one integrated tool (shared core strip, fund balance + GJ pre-check flow, apps as a foundation band, Management tab); Task 1B six steps boxed with an "Our approach" tab and the same-tool column shaded; 1A headline names the FBI; section 19 tells USCIS first to match the slide.
- v53 (12/14 practice round): Task 1B (11) restructured approach-first with one fund balance with Treasury example end to end (2:45); Innovation (27) is one integrated tool plus the v51 compliance fixes (1:59); section 19 (CA3 FEMA/USCIS half) is Sean's again, cut to 1:15. Deck slides 12 and 27 updated to match.
- `current/team-deck.pptx` is TEMPLATE 3 (12/13) with Sean's v44 slides swapped in. The acronym slide added later isn't in it.
- The build checks phrases and timing at 115 wpm. It doesn't fact-check, so verify every number against a source.
