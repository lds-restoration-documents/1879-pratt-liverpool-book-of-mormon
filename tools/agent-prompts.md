# Agent prompts and run procedure (how chunks were run, 2026-11-22)

Rules from the owner: **at most 3 subagents at a time**; launch the next as one finishes; batches of 4 pages (the last batch of a chunk may be shorter); Sonnet subagents (`subagent_type: general-purpose`, `model: sonnet`); transcribe every page; the owner commits (never `git commit`/`git push`); pause at the end of each chunk and report (unless the owner waives it, as for the scheduled runs). After each chunk the main session runs `check_structure.py --allow-gaps`, updates `transcription-notes.md` §3 and the Status line in `CLAUDE.md`. Delete empty work folders with `find work -mindepth 1 -type d -empty -delete` (and `.DS_Store` files).

## Transcription prompt (one per batch; replace N, A, B)

```
You are transcribing pages of the 1879 Pratt Liverpool Book of Mormon. Working directory: /Users/jmaxwilson/Dev/lds-restoration-documents/1879-pratt-liverpool-book-of-mormon. First read tools/transcription-spec.md in full and follow it exactly (including: read every footnote band from a zoom; no space-implied letters; footnote ranges use the em dash `—`, never `--`; a page with no footnotes and no footer mark has no trailing `---`; a note whose letter is not printed is written without a letter). IMPORTANT: the default zoom box (0,0.85,1,1) can cut off the top lines of a tall footnote band, and on a page with two or three bands (a chapter starts mid-page) the first band sits higher up the page: look at the page image first to see where each band starts (the short rule above it) and set the zoom box top above the first rule (e.g. 0,0.7,1,1, or one zoom per band) so every line of every band is read from a zoom. Write a small-cap Roman I in book abbreviations as `I.` (e.g. `I. Nep.`), never `1.`. If a digit is worn so that it could be another digit (3/8, 5/6, 1/7), flag it with an `<!-- uncertain: … -->` comment. Write every reference mark and note letter exactly as printed on the scan: never substitute the letter the sequence or the note's content implies; if a mark is too worn to read, write your best reading of the print (or leave the mark out of the text) and flag it `uncertain`, saying what is printed. Do not put a space before ; : ? ! (the thin space is not transcribed). Read every page's footnotes from a zoom, with no exceptions. Your pages: images A-B (output book-of-mormon-1879-pages/page-AAA.md … page-BBB.md; use 3-digit names). Run `~/.venvs/lds-transcribe/bin/python tools/prepare_images.py --pages A-B --out work/tA`, view each work/tA/img/pNNNN.jpg with Read before writing that page, and write each file right after viewing its page. Zooms go in work/tAz (use --out work/tAz). Skip pages whose file already exists. When done delete your own images with --clean and the same --out (both folders). Do not run git. Final reply 1-2 lines: pages written, pages failed, anything unusual.
```

## Blind proofread prompt (one per batch; replace N, A, B)

```
You are an independent BLIND PROOFREADER of the 1879 Pratt Liverpool Book of Mormon transcription. Working directory: /Users/jmaxwilson/Dev/lds-restoration-documents/1879-pratt-liverpool-book-of-mormon. Read tools/proofread-spec.md completely and follow it exactly (note the "inferred letters" check and the tall-band zoom guidance), and read tools/transcription-spec.md. Batch id pA; your pages: images A-B (files book-of-mormon-1879-pages/page-AAA.md … page-BBB.md). [Mention pages with two or three footnote bands, a book opening, or any transcriber flag that the proofreader should look at.] Images: `--pages A-B --out work/proof_pA`; footnote-band zooms: `--out work/proof_pAz`. Log: work/proof-log-pA.md. Do not read transcription-notes.md, other proof logs, uncertain-log.md or other page files. Do not run git. Final reply max 8 lines as the spec says.
```

## Procedure per chunk
1. Launch transcription batches (3 at a time). Check each report; note flags (two-band pages, worn digits, inferred letters, unusual layout).
2. `~/.venvs/lds-transcribe/bin/python tools/check_structure.py --allow-gaps`; fix mechanical slips (e.g. a stray trailing `---` on a page with neither footnotes nor a footer; spaces before `; : ? !`; `--` in ranges) with a script, and spot-check at least one page against the scan.
3. Launch the blind proofread (3 at a time). It edits only when certain and logs worn-glyph disagreements in `work/proof-log-pNNN.md`.
4. Record the results (edits, disagreements, anything inferred) in `transcription-notes.md` §3 (the logs in `work/` are gitignored) and update the Status line in `CLAUDE.md`.

## What was learned in the full run (2026-11-22 to 28)
Add these to the two prompts above (they were added from about image 250 on):
- Name the printed turned `n` (reads as `u`), and say the scan also drops the thin arch of an ordinary `n`: write or change to `u` only when the shape is clearly a `u`, else flag or log a disagreement.
- When a comment says a word is printed oddly, the text itself must contain the printed form.
- Reference letters sometimes run on across pages within a chapter.
- If part of a page is hidden or outside the scan, write only what is visible, mark `[illegible]`, comment at the top, and report it.
- Use only `source/`; zoom only with `prepare_images.py` (own crops escape `--clean`); run each `--clean` as its own command, no `rm`/`rmdir`.
- Proofreaders: check footnote digits one by one (the weakest class in the planted-error tests).

Run notes: a usage limit stops agents mid-batch; resume each with SendMessage after the reset. Agent transcripts (with every image viewed) take several GB under `~/.claude/projects/`, so check `df -h .`. Scheduled resumes (CronCreate) live only while the session is open. The one thing the proofreads missed that a build found: a missing `<!-- cont -->` marker.
