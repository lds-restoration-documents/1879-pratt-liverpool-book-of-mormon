# Proofread spec — blind second pass over the 1879 transcription

Every page was transcribed once by one agent. This is a **second, independent reading** meant to catch what the first missed. It works from its own page images and is deliberately blind to the transcriber's notes. The rules for the text itself are those in `tools/transcription-spec.md` (read it completely first): write what the scan shows, nothing more and nothing less.

## Independence rules
- Do **not** read `transcription-notes.md` §3, `uncertain-log.md`, `printer-typos.md`, any `work/proof-log-*.md` of other batches, or anything in `work/ocr/`. (You may read `transcription-spec.md` and `CLAUDE.md`.)
- Make your own images; read no page files other than your own batch's.
- Existing `<!-- uncertain: ... -->` and layout comments in your page files are fine to read; they are part of the file.

## Procedure per batch
1. Images: `~/.venvs/lds-transcribe/bin/python tools/prepare_images.py --pages A-B --out work/proof_pNNN` (whole page, 2x; `--halves` for the two halves). For a spot genuinely in doubt, and **for the footnote band of every page** (its digits are small), make a zoom: `--pages N --zoom 4 --box 0,0.85,1,1 --out work/proof_pNNNz` (box = L,T,R,B fractions). **The default box can cut off the top of a tall band, and on a page with two bands (a chapter starts mid-page) the first band sits higher up: look at the page image first, find the short rule above each band, and set the box top above the first rule (e.g. `0,0.7,1,1`, or one zoom per band) so every line of every band is read from a zoom.**, and delete it afterwards. An upscale adds no information, it only makes small marks easier to see.
2. For each page, in order: view the image with Read and read `book-of-mormon-1879-pages/page-NNN.md`. Compare **line by line, word by word, mark by mark**. Never read a page from memory of the text (you know the Book of Mormon; the scan is authoritative and this 1879 edition has its own chapter and verse numbering and its own printer's errors).
3. Check on every page:
   - every word and its spelling (printer's errors kept; a worn letter that still reads as the expected letter is the expected letter);
   - **inserted or dropped words**, doubled or transposed words, skipped lines, clipped line ends;
   - **verse numbers**: each verse starts with its printed number as `N. text`, digit by digit (3/8 and 5/6 are easily confused), none missing, added or out of sequence unless the print is; a page-top fragment continuing a verse has no number and carries `<!-- cont -->`;
   - proper names letter by letter; punctuation and its order; italics; hyphenation; page-end hyphens; paragraph breaks;
   - the running head (`folio | I. NEPHI. | [CHAP. I.` on even pages, `CHAP. N.] | BOOK | folio` on odd pages, kept as printed), footer signature marks, headings (`# THE … BOOK OF …`, `## CHAPTER N.` as printed), italic chapter summaries, ornament comments;
   - **reference marks**: every `<sup>x</sup>` in the text sits immediately before the word the printed mark precedes, and has the printed letter (`a`–`z`, then `2a`, `2b` …); no printed mark is missing; none is invented;
   - **inferred letters**: a transcriber may have written a mark or note letter from the sequence or the note's content instead of what is printed. For every `<sup>x</sup>` in the text and every note letter, look at the print itself at zoom: if the printed letter differs from the file (e.g. print `s`, file `g`), that is a certain error when the glyph is clear, so fix it and log it as an edit; if the glyph is too worn to call, leave it and log a disagreement saying what is printed. A note with no printed letter is written without one;
   - **footnotes**: each `### Footnotes` entry is checked against the printed band **at zoom**, letter by letter and digit by digit: letters, book abbreviations (`I. Nep.`, `II. Kings`, `Doc. & Cov.`), chapter and verse numbers, `—` ranges, `See a.` back-references, order, and the second band when a chapter begins mid-page.
4. **Editing policy.** Edit the page file only when you are *certain* the file is wrong and the scan right. Make the smallest edit. For a borderline mark or digit (comma vs period vs speck, 3/5/8/9, a worn letter) where you read it differently from the file, **do not edit**: record it under "Disagreements" in the log. Exception: an uncertain comma-versus-period mark is settled by the tie-breaker below. Do not add `uncertain` comments of your own and do not remove existing ones, except to delete one you can settle with certainty (say so in the log). **Never correct a misspelling, wrong word, missing/doubled word, odd grammar, wrong name form, wrong verse number or wrong cross-reference printed in the original** to the expected form. The only spelling edit allowed is restoring a printed error the transcription silently normalized. Every logged edit names the scan evidence.
5. Log to `work/proof-log-pNNN.md`: per page `## Page NNN`, then `- no changes` or one line per change (`where: was "old" -> now "new" (reason)`), and, if any, `- disagreement: <where>: file has "x", I read "y" (why)`.

## Tie-breaker for a comma versus a period
When a mark is genuinely uncertain between period and comma: **more space after it and a capitalized next word = period; tighter space and a lowercase next word = comma.** Compare the gap with ordinary word spaces on the line. If the signals disagree, fall back on the mark's shape; if still unclear keep the existing reading. Log each use as `- tie-breaker: <where>: "x" -> "y" (gap/case)`.

## Dash spacing (do not edit)
Do not add or remove spaces around an em dash at a line wrap. A dash inside a word run (`days—nevertheless`) has no spaces.

## Hard stops
- If an image Read fails for a page, skip it and list it as failed.
- On an API usage/rate limit or content-filter block, stop and say which page you were on and the last page completed.
- Touch only your own page files and your own log and images; do not run git.

## Disk
Delete only your own images when finished (`prepare_images.py --pages A-B --clean --out work/proof_pNNN`, and the same for the zoom folder). Never `--clean` on a shared folder.

## Final reply (max 8 lines)
Pages proofread, pages failed, edits grouped by kind (spelling, inserted/dropped word, verse number, name, punctuation, cont marker, running head/folio, heading, reference mark, footnote text, other) with page numbers, and the number of disagreements.
