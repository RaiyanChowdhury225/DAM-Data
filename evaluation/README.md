# Evaluation

This folder holds the evidence behind the accuracy figures in the main README and the paper: a manual
verification of extracted rows, a hold-out check of the revised extractor, and a comparison of text-recovery
methods.

| File | What it is |
|---|---|
| `verification_results.csv` | Manual verification sample: 554 observations from 111 reports |
| `holdout_results.csv` | Hold-out check: 170 rows from 34 reports not used to design the v2 fixes |
| `compare_extraction.py` | Script for the text-recovery comparison |
| `extraction_comparison_summary.csv` | Summary output of the comparison |

Verification material too large to keep in git (page images, intermediate files) is kept out of the repository
(`evaluation/private/`).

---

## 1. Manual verification (`verification_results.csv`)

A stratified random sample of 554 observations from 111 reports (seed 42) was drawn from the dataset produced by
the first extractor (v1). Each row was compared field by field against an image of the source table row.

| Column | Meaning |
|---|---|
| `sample_id` | Sample number |
| `row_in_prices_csv` | Row index in the v1 `prices.csv` |
| `source_file`, `page` | Source PDF and page |
| `date`, `year`, `division` | Report date and division |
| `commodity_en` | Standardised commodity name |
| `type_bn`, `name_bn`, `unit_bn` | Raw Bangla category, name and unit as extracted |
| `unit`, `min_price`, `max_price` | Standardised unit and extracted prices |
| `name_ok`, `unit_ok`, `min_ok`, `max_ok` | `Y` if the field matches the source, otherwise `N` |
| `note` | What was wrong, where applicable |
| `row_ok` | `True` only if every field matches |

**Result (v1):** 497 of 554 rows fully correct (89.7%, 95% Wilson CI 86.9–92.0%); 99.8% of commodity names
correct. The 57 errors were concentrated in Khulna (29), Sylhet (16) and Dhaka (11).

## 2. Fixes in extractor v2

The errors traced to a small number of parser rules, all fixed in the current `extractor.py`:

1. **Current-price column.** It must hold `min - max` pairs; the column headed যৌক্তিক মূল্য (fair price) is never used. This fixed fair-price values and blank prices in Khulna, Sylhet and Dhaka reports.
2. **Clipped minimum.** Hidden-overflow removal now requires the two text lines to overlap horizontally, so a minimum and maximum printed side by side are no longer treated as overflow. There is also a fallback to the table cell text when one number is lost. This fixed rows where min = max.
3. **Unit carry-down.** A row whose name or unit cannot be read (e.g. a legacy Bijoy font) no longer lets the previous unit carry on, and `, ,` counts as a ditto mark. This fixed "5 litre" being carried onto vegetables, fish and meat.
4. **Renamed fonts.** Fonts renamed to `CIDFont+F1` whose embedded program is NikoshBAN are now decoded, which recovers whole pages that were previously lost (e.g. Dhaka 2023, pages 3–4).
5. **Fake bold.** Glyphs drawn twice for a bold effect (`1133`, `প্রপ্রতি`) are de-duplicated.

A date repair (2015-09-15 → 2025-09-15, confirmed by the report headers) was also added.

**Effect on the verification sample:** all 497 correct rows are unchanged, and 56 of the 57 wrong rows now match
the PDF. The remaining error is a garbled rice name in a Chittagong report.

## 3. Hold-out check (`holdout_results.csv`)

To check that the fixes generalise, 170 rows from 34 reports **not** used to design them were verified against
the source.

| Column | Meaning |
|---|---|
| `hid` | Hold-out row number |
| `file`, `idx`, `page` | Source PDF, row index within the extraction, page |
| `name`, `unit` | Extracted Bangla name and unit |
| `std_unit`, `mn`, `mx` | Standardised unit and extracted prices |
| `ok` | `Y` if the row matches the source; `X` if it is excluded from the dataset |
| `note` | Explanation for excluded rows |

**Result:** all 168 rows that reach the dataset are correct (95% CI lower bound 97.8%). The two `X` rows
faithfully reproduce a unit error in the source (a ditto of "700 গ্রাম", the hilsa size, under meat and live
chicken) and are dropped by `clean.py`.

## 4. Text-recovery comparison (`compare_extraction.py`)

This measures how much the font-based text recovery matters, holding everything else fixed.

- **Row-level ablation.** The same table cells are read with three decoders, so only the text handling differs:
  - `conventional`: the PDF's own ToUnicode map (pdfplumber/pdfminer default)
  - `font_map`: glyph map rebuilt from the embedded font, without logical reordering
  - `full`: font map plus reordering (= `extractor.py`)
- **Whole-page text from other tools.** For pdfplumber, PyMuPDF and Tesseract OCR (Bengali `fast` and `best` models, page segmentation mode 11, 400 dpi), the check is whether each reference name appears in the page text.

Reference names are names produced by the full method whose exact spelling is in the hand-checked crosswalk
`data/commodity_map.csv`. Because they come from the method's own output, the full method's accuracy is taken from
the manual verification above, not from this comparison.

Run from the project folder:

```bash
python evaluation/compare_extraction.py data/eval/sample_files.txt
```

`sample_files.txt` lists one PDF filename per line (all inside `data/pdfs/`). Outputs go to `data/eval/`.
Extra requirements: `pymupdf`, `rapidfuzz`, and the `tesseract` binary with `ben.traineddata` (set
`TESSDATA_FAST` / `TESSDATA_BEST` to the folders containing it).

### Summary (`extraction_comparison_summary.csv`)

| Measure | Value |
|---|---|
| Table rows read | 1,868 |
| Rows with a checked reference name | 1,517 |
| Distinct reference names | 230 |
| PDF ToUnicode layer: exact names | 2.2% |
| Rebuilt font map, no reordering: exact names | 21.9% |
| pdfplumber page text: name found | 2.8% |
| PyMuPDF page text: name found | 3.0% |
| Tesseract fast: name found | 62.6% |
| Tesseract best: name found | 82.3% |
| DAM-Data (manual verification): names correct | 99.8% |

## Not yet measured

The released dataset uses extractor v2. A fresh random sample of v2 across the whole corpus has not yet been
verified, so the figures above are the ones that have actually been measured.
               text is decoded. One row is still Bijoy-encoded text: leave it out.
 4. Re-run:    python main.py --from extract
               (clean.py will list any other unmapped names: add them to the crosswalk and
               run  python main.py --only clean  again)
 5. Analysis:  cd analysis ; then run rq3, rq1, rq5, rq2, rq4 and paper_figures.py again.
Then send me the new prices.csv (or let me stage it) and I will update every number in the paper.
