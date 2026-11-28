# CLAUDE.md

Guidance for Claude Code in this repository.

## What this repo is

A text corpus, not software: AI-assisted transcription of the 1879 electrotype edition of the Book of Mormon (Liverpool: William Budge), "Division into chapters and verses, with references, by Orson Pratt, Sen." Source: `source/001.jpg`–`638.jpg` (about 564x897 px each; a Google Books digitization; gitignored, as is `_AllFiles.zip`; `source/1879.7z` may also be there). Method and tools are adapted from `../1852-richards-liverpool-book-of-mormon` (closest: inline verse numbers, three-part running heads, topic CONTENTS; read its `CLAUDE.md` and `transcription-notes.md`), `../1837-pratt-goodson-kirtland-book-of-mormon` (loose `source/NNN.jpg` input) and `../1828-phinney-cooperstown-bible` (reference letters as `<sup>x</sup>` plus a notes section).

**Status (2026-11-28):** **released as `v1.0.0`.** The transcription is committed and pushed (tag `v1.0.0`; page-file commit `e69ad37`, frontmatter rebuild `a68ac39`), and the edition is listed on the website (`../lds-restoration-documents.github.io`, `9c6c718`). All 638 images are transcribed and have had one blind proofread; the owner has reviewed the main-text doubts, but there is no full human proofread. `check_structure.py`: 0 errors, 34 warnings (mark/note pairs that disagree, false folio warnings from comments inside Header lines, and the wrong folio on 164). About 1,000 `uncertain` comments are open. The owner makes all commits and tags; after later page edits, commit the pages first and then rebuild (the version reads `v1.0.0+modified` until a new tag).

**Possible next work (only when the owner asks):** the supplementary pass with the sharper scan (`transcription-notes.md` §4; start from `proofread-disagreements.md`, footnote digits); repairing image 579 (lower left edge cut off) from that scan, then updating the frontmatter template and the README table.

## What is different about this edition
- **New chapters and verses.** Pratt re-divided the text into shorter chapters with new verse numbers. Transcribe the numbers as printed; never reconcile them with another edition. Chapters are headed `CHAPTER 1.` (arabic) and restart at each book.
- **Footnotes.** Superscript reference letters in the text point to cross-references printed in a band at the foot of the page. The letters usually restart on each page but in places run on across pages within a chapter; they continue past z as `2a`, `2b`, `3a`. Page files carry them as `<sup>x</sup>` before the marked word and a `### Footnotes` section after a `---` rule (the 1828 Phinney approach). The compile step strips both from the main outputs.
- **Low resolution.** The scans are small, so the footnote digits and letters are often hard to read. Use `prepare_images.py --zoom` on the footnote band and prefer `uncertain` or `[illegible]` to guessing.

## Layout of the scan
001 title page; 002 the Testimony of Three Witnesses and of Eight Witnesses; 003–008 CONTENTS (roman folios, 004 = viii … 008 = xii); 009 opens 1 Nephi (printed p. 1); 631 = printed p. 623, the end of Moroni; 632–638 blank. Printed folio = image − 8 from 010 to 631: no duplicate or missing leaves (the one exception: 164 prints `158` where 156 is expected). Book openings: 009, 066, 136, 158, 160, 162, 166, 168, 241, 436, 483, 551, 556, 578, 616 (15 books, 239 chapters). Page images 372, 444 and 478 are damaged in `source/` and were repaired from `source/supplement/`; 579 is damaged and not repaired.

## Files
`book-of-mormon-1879.md` starts with generated YAML frontmatter (template `FRONTMATTER` and `build_version()` in `tools/compile_markdown.py`). Edit the template, never the generated file. Any script that reads the `.md` must call `pagelist.strip_frontmatter()` first. The `.txt` outputs carry a one-line header (`pagelist.txt_header()`). Outputs: `book-of-mormon-1879.md/.txt`, `-sparse.txt` (no verse numbers), `-sparse-verses.txt`, `uncertain-log.md`, `printer-typos.md` (29 occurrences; curated list in `tools/make_typo_catalog.py`). Also tracked: `proofread-disagreements.md` (a snapshot of the proofread logs), `transcription-notes.md`, `review-decisions.json` (the owner's main-text review), `README.md`, `tools/README.md` (the pipeline).

`book-of-mormon-1879-pages/page-NNN.md` (NNN = image number, 3 digits) are the source of truth; everything else is derived. Page images: `~/.venvs/lds-transcribe/bin/python tools/prepare_images.py --pages A-B` writes `work/img/pNNNN.jpg` (whole page, 2x); `--halves`, `--zoom Z --box L,T,R,B`; `--clean` deletes. Format and rules: `tools/transcription-spec.md`.

Tools not yet ported from 1852 (add when needed): `make_proofread_batches.py`. `tools/agent-prompts.md` holds the batch prompts and what was learned from the run; `tools/plant_errors.py` is the planted-error test.

**Owner review:** main text done 2026-11-28 (346 of 347 items; 77 change, 2 notes, 262 keep, 5 unsure; applied). `refmarks.html` (82) and `footnotes.html` (848) in `work/review/` are not reviewed. Ids resolve through `work/review/items.json`, which is only right until page files change: rebuild the pages before another round. After applying decisions rebuild the outputs and `printer-typos.md`.

## Rules
- A single letter completely worn away or illegible is written `◊`, not guessed (owner rule, 2026-11-28; longer stretches stay `[illegible]`).
- An `n` that looks like `u` is written `n` (owner rule, 2026-11-28).
- Write what the scan shows, never what you think it should say (no corrections from other editions/KJV/memory). Doubtful: `<!-- uncertain: … -->`; unreadable: `[illegible]`.
- Never transcribe without viewing the images. If the image tool fails, stop and report the page.
- **At most 3 subagents running at a time** (owner rule, 2026-11-22); launch the next only as one finishes. Before every launch, list the running agents and count them: this limit was broken several times by launching on a stale count.
- **Transcribe every image, 001–638**, including the title page, testimonies, CONTENTS and the blank/end leaves (632–638): blank leaves get the page comment plus a one-line description. The sparse output still drops everything outside the Book of Mormon text.
- Batches of 4 pages per subagent; skip pages whose file exists; `--clean` after each batch; check `df -h .` before each group (disk is tight).
- Review so far: mechanical checks and one blind proofread per image; two planted-error tests. An OCR comparison (`tools/ocr_diff.py`, main text only) was run 2026-11-28; no errors found among the signals checked. Record model and review per range in `transcription-notes.md`; never claim a page was proofread when it was not.
- No images in tracked files. **Never `git commit` or `git push`**; the owner does. `README.md` is owner-edited: change it with small edits only, unless the owner asks for more (as on 2026-11-28, when it was rewritten in the sister-project format).
- Main session coordinates; subagents view images and reply in 1–2 lines.
- Use only `source/` for transcription and proofreading unless the owner asks for the sharper scan.
