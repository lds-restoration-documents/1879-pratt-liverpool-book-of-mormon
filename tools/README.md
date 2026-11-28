# tools

The scripts and instructions used to produce the files in this repository. The page files in
`../book-of-mormon-1879-pages/` are the source of truth; the combined text files are generated from them.
(Adapted from the sibling `1852-richards-liverpool-book-of-mormon`, `1837-pratt-goodson-kirtland-book-of-mormon` and `1828-phinney-cooperstown-bible` tooling.)

## Images (not in git)

* `../source/001.jpg`–`638.jpg`: the scan used for the whole transcription, about 564 x 897 px, from the Internet Archive item [BookOfMormon1879LiverpoolEdition](https://archive.org/details/BookOfMormon1879LiverpoolEdition) (`_AllFiles.zip` holds the same files).
* `../source/supplement/NNN.jpg`: a few pages from a much sharper scan of the same physical copy, Internet Archive item [bookmormonanacc01ofgoog](https://archive.org/details/bookmormonanacc01ofgoog), about 2288 x 3730 px. Page `NNN` is `https://archive.org/download/bookmormonanacc01ofgoog/page/nK.jpg` with K = NNN + 10 (checked for images 372, 444 and 478).

## Pipeline

1. **Prepare the images** (needs Pillow, e.g. `~/.venvs/lds-transcribe/bin/python`):
   `python3 tools/prepare_images.py --pages 9-12 [--halves] [--zoom 4 --box L,T,R,B] [--source DIR] [--out work]`
   writes upscaled copies to `<out>/img/`: by default the whole page at 2x (`pNNNN.jpg`), with `--halves` two overlapping halves, with `--zoom`/`--box` a region (the box is in fractions of the page; `0,0.7,1,1` covers a tall footnote band). `--source source/supplement` reads the sharper images (use a zoom below 1 for those). Delete a batch's images with `--clean` and the same `--pages` and `--out`.
2. **Transcribe**: AI agents (Claude) view the page image and write one `page-NNN.md` per image following
   [transcription-spec.md](transcription-spec.md), four pages per agent. A second, independent agent then proofreads each page blind following [proofread-spec.md](proofread-spec.md). The prompts and the run procedure are in [agent-prompts.md](agent-prompts.md). These steps are done by agents, not by a script.
3. **Check**: `python3 tools/check_structure.py [--allow-gaps]` (page comment, `cont` markers, spacing before `; : ? !`, italics, reference marks against footnotes, verse-number continuity, chapter sequence per book, printed folio sequence).
4. **Rebuild the combined files** (standard library only; run in this order; each writes to the repo root, `--out` redirects):
   ```
   python3 tools/compile_markdown.py     # -> book-of-mormon-1879.md
   python3 tools/make_plaintext.py       # -> book-of-mormon-1879.txt
   python3 tools/make_sparse.py          # -> book-of-mormon-1879-sparse.txt (no verse numbers) and -sparse-verses.txt
   python3 tools/make_uncertain_log.py   # -> uncertain-log.md
   python3 tools/make_typo_catalog.py    # -> printer-typos.md (run after compile_markdown.py)
   ```

## Testing the proofread

`python3 tools/plant_errors.py KEYDIR [PAGES SEED OUTDIR]` copies pages to `OUTDIR` (under the repo, default `work/planted/pages`), plants four errors in each, and writes the answer key to `KEYDIR` (keep it outside the repository, where the proofreaders will not see it). Run blind proofreaders on the copies, telling them only that they work on a separate copy, then compare the copies with the real pages to score. Results so far: 35 of 36 (pages 12–61) and 32 of 33 (pages 453–545). Known flaw: the script can plant an error inside an `uncertain` comment (3 plants in the second run), which must be left out of the score.

## Notes on the scripts

- `compile_markdown.py` strips comments, reference marks, the Footnotes sections, running heads and footers, and rejoins paragraphs that run across a page break using the `<!-- cont -->` marker; a line-end hyphen at a page end is closed up. It aborts if a `<!-- cont -->` has no paragraph to continue. A missing marker is not detected: after a rebuild, look for verse paragraphs in the output that start mid-sentence (five early pages were found that way).
- **Frontmatter.** `compile_markdown.py` puts a YAML block at the top of `../book-of-mormon-1879.md` only, from the `FRONTMATTER` template in the script. Edit the template, never the generated file. `pagelist.strip_frontmatter()` removes the block; any script that reads the `.md` must call it. The `.txt` outputs get a one-line header from `pagelist.txt_header()`. If page 579 is repaired from the sharper scan, add it to the `supplementary_scan` line and to the table in `../README.md`.
- **Version string** (`build_version()`): the latest release tag reachable from `HEAD`, the build date, and the short hash of the last commit that touched the page files; without a tag, `date+hash`; `+dirty` marks uncommitted page edits. Commit the page files, then rebuild.
- `make_sparse.py` keeps only the ranges in `PAGE_RANGES` (image 001, the title page minus its imprint paragraphs, and images 009–631).
- `make_typo_catalog.py` builds `../printer-typos.md` from a hand-curated list (form and image number) in the script; it stops if an entry is no longer found there. `--candidates` prints the words not in the system dictionary.
- `ocr_diff.py` (needs Pillow and tesseract; about 3 minutes) compares the main text of each page with a tesseract reading of the scan and writes `work/ocr/diffs.tsv`. It is noisy on these images (about 6,300 differences, almost all OCR faults) and edits nothing; filter it before reading.
- `make_review_checklist.py` (needs Pillow and tesseract; about 7 minutes, 230 MB) writes the owner's review pages to `work/review/`: `text.html`, `refmarks.html`, `footnotes.html`. Each item has an id, the page-file excerpt and an image crop; decisions are saved in the browser and exported as text to paste back into the chat. `items.json` maps ids to page-file positions as of the build, so apply decisions before rebuilding or editing pages.
- `make_uncertain_log.py` builds `../uncertain-log.md` from the comments in the page files.
- `check_structure.py` reads the folio from the Header line as written, so an `<!-- uncertain -->` comment inside a Header line causes a false folio warning. Other expected warnings are reference marks and note letters that disagree as printed or as read.
- `pagelist.py` holds the printed order. No duplicate, missing or out-of-order leaves were found in this scan.
- `../proofread-disagreements.md` is a one-time snapshot of the proofreaders' logs, not generated by a script here.
