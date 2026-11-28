# 1879 Pratt Liverpool Book of Mormon
[Markdown](#what-is-markdown) & Plain Text extractions of the content of the 1879 edition of the Book of Mormon printed and published by William Budge in Liverpool, England ("Electrotype Edition"), with "Division into chapters and verses, with references, by Orson Pratt, Sen." Extracted using AI.

## Files
* [book-of-mormon-1879.md](book-of-mormon-1879.md): the whole text in a single [Markdown](#what-is-markdown) file (about 279,000 words): the title page, the testimonies of the Three and Eight Witnesses, the table of contents and the Book of Mormon. A `<!-- page NNN -->` comment marks where each image begins. The file begins with a YAML header (title, publisher, source, transcription method, repository, version). The footnotes and their reference letters are left out.
* [book-of-mormon-1879.txt](book-of-mormon-1879.txt): the same text as plain text, with no [Markdown](#what-is-markdown). Each `.txt` file starts with a one-line `#` header giving the title, the variant, "AI draft, no full human proofread" and the repository URL.
* [book-of-mormon-1879-sparse.txt](book-of-mormon-1879-sparse.txt): plain text of the Book of Mormon proper only: the title page text that was translated from the plates ("An account written by the hand of Mormon…"), followed by the text from 1 Nephi through Moroni. It leaves out the 1879 imprint on the title page (translator, division and references, edition, publisher, year), the testimonies of the witnesses and the table of contents. Verse numbers are left out; the verses are separate paragraphs.
* [book-of-mormon-1879-sparse-verses.txt](book-of-mormon-1879-sparse-verses.txt): the same sparse text with the verse numbers kept ("6. And now…").
* [book-of-mormon-1879-pages/](book-of-mormon-1879-pages/): one [Markdown](#what-is-markdown) file per image of the scan (`page-001.md` to `page-638.md`), with running heads, headings, reference letters, footnotes and signature marks. File numbers are image numbers (the printed page number is the image number minus 8 in the text). These are the source of truth; the files above are generated from them. **The footnotes are only in these files.** Images with no text (blank leaves, a library label, the back cover) have a one-line description.
* [printer-typos.md](printer-typos.md): a catalog of the printer's slips and misspellings in the 1879 print (about 30 occurrences, each with its image, printed page and context), leaving out spellings that were normal or intentional for the period, such as "shew" (likely, not exhaustive).

## What is in the 1879 edition
* **New chapters and verses.** Orson Pratt divided the text into shorter chapters and numbered the verses; this edition has 239 chapters in 15 books. The chapter and verse numbers here are the ones printed. Verse numbers are printed in the text, at the start of each verse paragraph.
* **Footnotes.** Small reference letters in the text point to cross-references and notes printed at the foot of the page. The letters usually start again on each page, but in places they run on from page to page within a chapter, and they continue past `z` as `2a`, `2b` and so on. A page where a new chapter begins may have two or three separate groups of notes. In the page files the letters are written as `<sup>a</sup>` before the marked word, and the notes are listed under `### Footnotes`.
* Chapters are headed in Arabic numerals (`CHAPTER 1.`) and start again in each book. Some headings add a reference, for example `CHAPTER 20. (See Isaiah 48.)`. Some books and chapters open with an italic summary.
* The **running head has three parts**. On even pages: the page number, the book name and the chapter mark (`2 | I. NEPHI. | [CHAP. I.`); on odd pages: the chapter mark, the book name and the page number (`CHAP. XXI.] | II. NEPHI. | 101`). Heads are kept as printed, including their slips.
* Spelling, capitalization, punctuation and grammar are kept exactly as printed, **printer's errors included**; nothing has been corrected from other editions.
* The books, with the image where each opens (printed page = image − 8):

| Book | Image | Printed page | Chapters |
|---|---|---|---|
| First Book of Nephi | 009 | 1 | 22 |
| Second Book of Nephi | 066 | 58 | 33 |
| Book of Jacob | 136 | 128 | 7 |
| Book of Enos | 158 | 150 | 1 |
| Book of Jarom | 160 | 152 | 1 |
| Book of Omni | 162 | 154 | 1 |
| Words of Mormon | 166 | 158 | 1 |
| Book of Mosiah | 168 | 160 | 29 |
| Book of Alma | 241 | 233 | 63 |
| Book of Helaman | 436 | 428 | 16 |
| III. Nephi | 483 | 475 | 30 |
| IV. Nephi | 551 | 543 | 1 |
| Book of Mormon | 556 | 548 | 9 |
| Book of Ether | 578 | 570 | 15 |
| Book of Moroni | 616 | 608 | 10 |

* The front of the book has the title page (image 001), the **Testimony of the Three Witnesses and the Testimony of the Eight Witnesses** (image 002) and a two-column **table of contents** by topic (images 003–008). The text ends on image 631 (printed page 623) with the end of Moroni.
* Signature marks at the foot of pages ("A", "2 A", …) are recorded as footers.

## Sources
Transcribed from the 638 page images (JPG, about 564 x 897 px) of a Google Books scan, available from the Internet Archive as [BookOfMormon1879LiverpoolEdition](https://archive.org/details/BookOfMormon1879LiverpoolEdition). The images are not included in this repository. The scanned copy is from the Bodleian Library (stamped June 1880). The printed page numbers run in sequence from image 010 to 631, so no leaf of the text is missing or duplicated.

**Damaged images and a second scan.** Four images hide or cut off part of the page. For three of them, the hidden text was read from a much sharper scan of the same copy, the Internet Archive item [bookmormonanacc01ofgoog](https://archive.org/details/bookmormonanacc01ofgoog); each of these page files says so in a comment:

| Image | Printed page | Damage | Repaired |
|---|---|---|---|
| 372 | 364 | a dark bar hides the ends of some lines | yes |
| 444 | 436 | the lower left corner is blanked | yes |
| 478 | 470 | more than half of the page is outside the image | yes (the whole page was read from the second scan) |
| 579 | 571 | the lower left edge is cut off | not yet; the missing text is marked `[illegible]` |

No other pages were taken from the second scan.

## What is Markdown?
Markdown is a simple way of writing formatted text using plain characters, such as `#` for headings and `*asterisks*` for *italics*. A Markdown file is still readable as ordinary text, and can also be displayed with formatting.
* Learn more at [markdown.org](https://markdown.org/).
* Tools for displaying, editing, or converting Markdown files: [https://markdown.org/tools/](https://markdown.org/tools/)

## Artificial Intelligence
Extracted with Claude Code from Anthropic using the Sonnet 5.5 model. Each image was transcribed by a separate AI agent working from the page image (there is no text layer, and OCR was not used to transcribe), usually four images to an agent, and a script checks the structure of the page files (chapter and verse sequence, reference letters against footnotes, page numbers). Separate AI agents working blind (without seeing the transcriber's notes) then proofread **every image once** against the scan. The proofread changed very little.

To measure what the proofread misses, errors were twice planted on purpose in copies of nine pages. The proofreaders corrected 35 of 36 the first time and 32 of 33 the second. That shows ordinary mistakes (a wrong, missing or extra word, punctuation, a verse number) are usually caught. **It does not measure misreadings of worn print**, which the transcriber and the proofreader, being the same model looking at the same small image, are likely to share. An OCR comparison of the main text (`tools/ocr_diff.py`) was also run; the images are too small for it to read reliably, so only its likeliest signals were checked against the scan, and none showed an error. The footnotes were not compared.

The weak spots, because the images are small:
* **Footnote digits** (3 and 8, 5 and 6) and worn reference letters.
* **`n` and `u`.** The scan often drops the thin arch of an `n`, so that it looks like a `u`. These are read as `n`.
* Comma and period, colon and semicolon on worn type. Where a mark was too worn to tell a comma from a period, the gap after it and whether the next word starts with a capital letter were used to decide.

The text is meant to show what the page shows. A few things are deliberately **not** reproduced: the thin space the type may put before `;`, `:`, `?` and `!`, handwriting, library stamps and labels, the scan's watermark, and ink specks and stains that are not letters or punctuation.

**This is an AI transcription and has not been proofread by a person.** For anything that matters, check the scan.

**Status: all 638 images are transcribed, structure-checked and proofread blind once by a separate AI agent. The doubtful spots in the main text have had one human review; those in reference marks and footnotes have not.** About 1,000 doubtful readings are marked `<!-- uncertain: … -->` in the page files and listed in [uncertain-log.md](uncertain-log.md), a single letter that is completely worn away is written `◊`, and text that could not be read is marked `[illegible]`. A further pass using the sharper scan is planned.

These files record how it was checked:

* [proofread-disagreements.md](proofread-disagreements.md): the logs of the blind proofreaders, including every place where they read the scan differently and left the file unchanged.
* [uncertain-log.md](uncertain-log.md): every doubtful reading and layout note recorded in the transcription, by image.
* [review-decisions.json](review-decisions.json): the owner's decisions on the doubtful readings in the main text.
* [transcription-notes.md](transcription-notes.md): the layout of the scan, the review status, the log of each pass and the proofreaders' disagreements.

## Rebuilding the combined files
```
python3 tools/compile_markdown.py   # book-of-mormon-1879.md
python3 tools/make_plaintext.py     # book-of-mormon-1879.txt
python3 tools/make_sparse.py        # book-of-mormon-1879-sparse.txt and -sparse-verses.txt
python3 tools/make_uncertain_log.py # uncertain-log.md
python3 tools/make_typo_catalog.py  # printer-typos.md
python3 tools/check_structure.py    # mechanical checks of the page files

# review checklists for the doubtful spots (needs the scan images, Pillow and tesseract; reads proofread-disagreements.md):
~/.venvs/lds-transcribe/bin/python tools/make_review_checklist.py   # work/review/text.html, refmarks.html, footnotes.html
```
See [tools/README.md](tools/README.md) for the full pipeline.
