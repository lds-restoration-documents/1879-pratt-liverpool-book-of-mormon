# Transcription spec — 1879 Pratt (Liverpool) Book of Mormon

Instructions for transcribing agents. Source: `source/NNN.jpg`, 638 page images (about 564x897 px, Google Books digitization). Files are keyed to the **image number** (3 digits). Layout: 001 title page, 002 the two testimonies, 003–008 CONTENTS (roman folios; viii = 004, ix = 005, x = 006, xi = 007, xii = 008; 003 prints none), 009 opens 1 Nephi (printed p. 1, no running head), 010 is printed p. 2, so **printed folio = image − 8** at the start (confirm in each Header; the offset may drift), 631 is printed p. 623 (end of Moroni), 632–638 blank. **Write the folio as printed.**

This edition is "Division into chapters and verses, with references, by Orson Pratt, Sen." Chapters are shorter and verses are numbered differently from every other edition: **transcribe the chapter and verse numbers exactly as printed; never use your memory of another edition's numbering.**

Input for image N: `~/.venvs/lds-transcribe/bin/python tools/prepare_images.py --pages N` writes `work/img/pNNNN.jpg` (whole page, 2x). View it with Read; if the text is hard to read also `--halves` (`pNNNN_a.jpg` top, `_b.jpg` bottom, overlapping by about 10%: a line in both is written once). For a doubtful spot: `prepare_images.py --pages N --zoom 4 --box 0,0.85,1,1 --out work/zoom` (box = L,T,R,B fractions; the footnote band is usually the bottom ~12%). Delete zooms afterwards. If an image fails, stop and report the page; never transcribe unseen. Output: `book-of-mormon-1879-pages/page-NNN.md`. Skip pages whose file exists. Write each file right after viewing its page.

## Rules
- **Write what is printed, never what you think it should say.** Printer's errors, odd spellings, names, grammar, doubled or missing words, wrong running heads and wrong folios are kept. Never correct from other editions, the KJV, the modern text or memory: you know this book, so read letter by letter.
- **Verse numbers are printed inline** (`1.`, `2.` …) at the start of each verse; each verse is its own paragraph, written `N. text`. Write the number exactly as printed (the glyphs 3/8, 5/6 are easily confused: use the next/previous verse as a check but report a mismatch with `uncertain`). A page-top fragment continuing a verse has no number and starts with `<!-- cont -->`. The first verse's number is printed (`1. I, NEPHI, having…`).
- **`n` that looks like `u` (owner rule, 2026-11-28):** write `n`. The scan drops the thin arch of an ordinary `n`, and the owner reads these as `n`; do not record them as turned letters.
- Doubtful reading: best guess plus `<!-- uncertain: … -->` right after it. Unreadable: a single letter `◊` (see Worn letters), more `[illegible]`. Worn comma/period: more space and a capital next = period; less space and lowercase next = comma (add `uncertain`).
- Line-end hyphenation is joined into the whole word; words hyphenated in the original stay hyphenated (grep other page files if unsure). A word split across lines with no hyphen is written joined, with a comment.
- No space before `; : ? !` (the type has a thin space; not transcribed). Record punctuation, `&c.`, dashes `—` exactly.
- Italic = `*italic*` (no space inside the asterisks). Small caps = capitals (`I, NEPHI,`).
- Ink specks, foxing, bleed-through, dirt, blots and page-edge shading are not text: ignore them without comment unless a blot hides a mark (then `uncertain`). The "Digitized by Google" watermark, library stamps, handwriting and shelfmarks (e.g. the Bodleian stamp and `141. m. 826` on the title page) are not transcribed: describe in an HTML comment only.

## Footnotes (reference letters)
Each page has superscript reference letters in the text and, under a short rule at the foot of the text, a line or lines of cross-references (e.g. `a, Mos. 1: 4. Mor. 9: 32.  b, II. Kings 24: 18.`). Follow the Phinney Bible conventions:
- Write each reference mark as `<sup>x</sup>` **immediately before the word it marks, no space** (`the <sup>a</sup>first year`; the mark is printed before the word). A mark ahead of a word with other punctuation keeps that order as printed.
- Letters usually restart on each page (in places they run on across pages within a chapter: write what is printed) and continue past z as `2a`, `2b`, … (printed as a small 2 before the letter; write `<sup>2a</sup>`). Write each mark as printed, never as the letter the sequence implies; if unsure use the best reading plus `uncertain`.
- After the text, put the footnotes after a `---` rule under `### Footnotes`, one bullet per entry, in printed order: `- <sup>a</sup> Mos. 1: 4. Mor. 9: 32.`. Entries can be cross-references back to another note (`r, see d, II. Nep. 29.`): write them as printed with the note's own letter in `<sup>`, the rest verbatim. Roman-numeral book abbreviations (`II. Kings`, `III. Nep.`) are kept as printed. Keep the footnote's wording and punctuation exactly; the digits are small, so use `--zoom` on the footnote band before guessing, and flag with `uncertain`/`[illegible]` rather than guessing.
- **Two footnote bands.** When a new chapter begins mid-page, the page can carry two bands (one per chapter, each with letters restarting at a, separated by a short rule). Put both under the one `### Footnotes` heading, as two lists separated by an HTML comment (`<!-- second band: letters restart, for chapter 3 text -->`); `check_structure.py` then sees repeated letters, which is expected on such pages.
- **Back-references.** A note that points to another note (`g, See a.`, `r, see d, II. Nep. 29.`) is written as printed with only the entry's own letter in `<sup>`: `- <sup>g</sup> See a.`
- **Worn letters (owner rule, 2026-11-28).** A single letter that is completely worn away or illegible (a gap or a meaningless speck) is written `◊`, never filled in: `There◊ore<!-- uncertain: printed "There'ore", f worn away -->`. The comment names the word it appears to be. A letter that is damaged but can still be read is written as read, with `uncertain` if doubtful. Longer unreadable stretches stay `[illegible]`.
- Footnote text is **not** compiled into the main outputs; the compile step removes the Footnotes section and the `<sup>` marks.
- A page with no footnote band has no Footnotes section.

## Format
```
<!-- image NNN -->
**Header:** 2 | I. NEPHI. | [CHAP. I.     <- running head, parts separated by " | ", in printed left-to-right order (even pages: folio first, `[CHAP. N.` last; odd pages: `CHAP. N.]` first, folio last); omit if none

<!-- cont --> iniquities. Yea, and ye ...             <- first line flush left = continues the previous page's verse

6. And it came to pass, as he prayed ...        <- verse paragraph, <sup>x</sup> marks as above

---

### Footnotes

- <sup>a</sup> Mos. 1: 4. Mor. 9: 32.
- <sup>b</sup> II. Kings 24: 18.

Footer: A                                        <- signature mark at the foot (not in the Header); omit if none
```
- The `---` before `### Footnotes` and the one before `Footer:` are separate: with both, the layout is text, `---`, `### Footnotes`, notes, `---`, `Footer:`. With no footnotes: text, `---`, `Footer:`.
- Book opening: `# THE BOOK OF MORMON.` where printed above it, `# THE FIRST BOOK OF NEPHI,` and the subtitle (`HIS REIGN AND MINISTRY.`) as a plain line, a comment for each rule/ornament printed (`<!-- short centred rule with a diamond -->`), then the italic summary as one paragraph (`*An account of Lehi …*`; no space inside the asterisks; reference letters inside the summary are marked too), then `## CHAPTER 1.` (numerals as printed; Pratt's headings are arabic `CHAPTER 1.`). A book opening mid-page keeps the running head of the book the page began in (comment it). Where the heading is printed after the summary, keep the printed order.
- If the page ends mid-sentence write the fragment (a page-end hyphen stays: `vis-`) and the next page starts `<!-- cont -->`; a flush-left first line is a continuation even after a full stop.
- Text cut off or missing in the scan: write only what is visible (each fragment line prefixed `[illegible]`), put a comment at the top saying what is lost; never complete it.
- CONTENTS pages (003–008, two columns each headed `PAGE`): left column then right; each entry is its own paragraph `Entry text … 123` with the dotted leader written as one `…`; wrapped entries are joined into one line; book entries printed in small caps are written in capitals (`I. NEPHI`, `THE BOOK OF JACOB`); short rules between books need no mark (comment it); an entry printed without a leader has none; roman folio and `CONTENTS.` in the Header.
- Title page and testimonies: transcribe in full as stacked paragraphs in printed order, with a layout comment. Black-letter headings are written in the case printed (`The Testimony of Three Witnesses.`); small-caps signatures in capitals.
- Blank leaves: the page comment plus a one-line description comment only.
- No commentary, summaries or modern corrections.

## Agent run notes
- **Zoom the footnote band of every page** (`--zoom 4 --box 0,0.85,1,1 --out work/zoom`, taller if two bands) and read the footnotes from the zoom, not the 2x page image; delete zooms afterwards.
- A batch is 4 pages. Run `~/.venvs/lds-transcribe/bin/python tools/prepare_images.py --pages A-B` first, `--clean` when done. Final reply: pages written, pages failed, anything unusual (1–2 lines). Do not run `git`.
- Examples to match: `page-009.md` (book opening), `page-010.md` (verse page with footnotes), `page-011.md` (chapter break, worn footnote digits), `page-013.md` (two footnote bands).
