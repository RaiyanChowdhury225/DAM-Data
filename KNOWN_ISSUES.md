# Known issues

Open extraction issues that are understood but not yet fixed.

## Layout B: today's price split over three cells (Sylhet 2024, one Mymensingh 2024 report)

26 reports (2024-06-11 to 2024-08-15 Sylhet, and 2024-07-03 Mymensingh) use an 11-column table with no
serial-number column: name | unit | today's min | - | today's max | last month's min | - | max | change |
last year's "min - max" | change. `find_columns` (extractor.py) takes the first column holding "min - max"
pairs, which is last year's price (column 9), not today's. `extract_pdf` therefore reads names from column 0
only when the price sits right next to the unit (`no_serial`), so these reports still yield no rows rather
than rows with last year's prices. Fixing it needs a change to the price-column rule (separate task).
Test: `tests/test_serial_column.py::test_layout_b_still_skipped`.

## Header row headed "পণ্যের দাম" is not recognised as a header (Mymensingh)

Some Mymensingh reports head the name column "পণ্যের দাম" instead of "পণ্যের নাম". The header test in
`extract_pdf` looks for "নাম" and "পরিমাপ", so this row is not treated as a header. It is still dropped,
because its unit cell ("পরিমাপ") is not a unit, but only by that later check.
