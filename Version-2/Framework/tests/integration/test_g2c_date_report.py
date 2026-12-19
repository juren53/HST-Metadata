"""Check that conversion reports the original worksheet rows for dates."""

import csv
from pathlib import Path

import pytest
from openpyxl import Workbook

from g2c import export_to_csv, read_excel_file


@pytest.mark.parametrize("mapping_row", [2, 4])
def test_nonstandard_dates_report_excel_rows(tmp_path: Path, mapping_row: int) -> None:
    workbook = Workbook()
    sheet = workbook.active
    sheet.append(
        [
            "label",
            "accession",
            "productionDateMonth",
            "productionDateDay",
            "productionDateYear",
        ]
    )
    for _ in range(2, mapping_row):
        sheet.append(["Template notes"])
    sheet.append(["HST - DRUPAL FIELDS", "Accession Number"])
    sheet.append([None, "PHOTO-1"])
    sheet.append([None, "PHOTO-2", 5, 6, 1947])
    sheet.append([None, "PHOTO-3", None, None, 1948])
    source = tmp_path / "metadata.xlsx"
    workbook.save(source)

    output = tmp_path / "metadata.csv"
    result = export_to_csv(read_excel_file(source), output)

    assert result.success
    reported_dates = [
        (record.object_name, record.date_type, record.row_num)
        for record in result.nonstandard_dates
    ]
    assert reported_dates == [
        ("PHOTO-1", "placeholder", mapping_row + 1),
        ("PHOTO-3", "partial", mapping_row + 3),
    ]
    with output.open(encoding="utf-8", newline="") as csv_file:
        dates = {
            row["ObjectName"]: row["DateCreated"] for row in csv.DictReader(csv_file)
        }
    assert dates["PHOTO-1"] == "0000-00-00"
    assert dates["PHOTO-2"] == "1947-05-06"
    assert dates["PHOTO-3"] == "1948-00-00"
