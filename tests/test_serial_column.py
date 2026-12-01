"""Tables without a serial-number column (name in column 0, unit in column 1).

The PDFs are not in git (data/pdfs/ is ignored), so these tests skip when a file is absent.
"""
import csv
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import clean      # noqa: E402
import extractor  # noqa: E402

PDFS = ROOT / "data" / "pdfs"
LAYOUT_A = "2023-07-27_Sylhet_491eccd0a43d.pdf"     # 7 columns, name | unit | today's price | ...
LAYOUT_B = "2024-06-11_Sylhet_f44427937352.pdf"     # 11 columns, today's price split over 3 cells
WITH_SERIAL = "2025-08-03_Mymensingh_d7f43cbc611a.pdf"

# Read by hand from the PDF: file -> {commodity_name_raw: (min, max, standard unit)}.
# The last three are ditto rows, so their unit is inherited from the row above.
GROUND_TRUTH = {
    "2023-08-28_Sylhet_19061bbe7dd6.pdf": {
        "সয়াবিন তেল(বোতলজাতকৃত)": (170, 185, "litre"),
        "পাম সুপার": (126, 135, "litre"),
        "রসুন (দেশী)": (180, 200, "kg"),
        "টমেটো": (80, 100, "kg"),
    },
}


def rows_of(name):
    path = PDFS / name
    if not path.exists():
        pytest.skip(f"{name} not in data/pdfs/ (PDFs are not in git)")
    return extractor.extract_pdf(path)


def test_layout_a_yields_rows():
    rows = rows_of(LAYOUT_A)
    assert len(rows) > 0
    assert all(r["serial_raw"] is None for r in rows)          # column 0 is the name, not a serial


@pytest.mark.parametrize("name", sorted(GROUND_TRUTH) or ["<not provided>"])
def test_layout_a_ground_truth(name):
    if not GROUND_TRUTH:
        pytest.skip("hand-checked ground truth not provided yet")
    rows = rows_of(name)
    assert len(rows) > 0
    got = {r["commodity_name_raw"]: r for r in rows}
    for commodity, (mn, mx, unit) in GROUND_TRUTH[name].items():
        r = got[commodity]
        assert (float(r["min_price_raw"]), float(r["max_price_raw"])) == (mn, mx), commodity
        assert clean.UNITS.get(clean.norm(r["unit_raw"])) == unit, commodity


def test_layout_b_still_skipped():
    # price column detection picks last year's price in this layout; see KNOWN_ISSUES.md
    assert rows_of(LAYOUT_B) == []


def test_with_serial_report_unchanged():
    rows = rows_of(WITH_SERIAL)
    fields = ["page_number", "serial_raw", "commodity_type_raw", "commodity_name_raw", "unit_raw",
              "price_raw", "min_price_raw", "max_price_raw"]
    with open(ROOT / "data" / "extracted" / "prices_raw.csv", encoding="utf-8-sig", newline="") as f:
        committed = [[r[k] for k in fields] for r in csv.DictReader(f) if r["source_file"] == WITH_SERIAL]
    assert len(committed) == 66
    assert [["" if r[k] is None else str(r[k]) for k in fields] for r in rows] == committed
