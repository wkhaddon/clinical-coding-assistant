"""Convert Helsedirektoratet's ICD-10 XLSX to a local normalized CSV."""
from __future__ import annotations

import argparse
import csv
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {
    "main": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "rel": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "pkg": "http://schemas.openxmlformats.org/package/2006/relationships",
}


def canonical(value: object) -> str:
    return re.sub(r"[^a-z0-9æøå]", "", str(value).lower())


def cell_value(cell: ET.Element, strings: list[str]) -> str:
    value = cell.find("main:v", NS)
    if value is None:
        return "".join(t.text or "" for t in cell.findall(".//main:t", NS))
    raw = value.text or ""
    if cell.get("t") == "s":
        return strings[int(raw)]
    return raw


def read_first_sheet(path: Path) -> list[list[str]]:
    with zipfile.ZipFile(path) as workbook:
        names = set(workbook.namelist())
        strings: list[str] = []
        if "xl/sharedStrings.xml" in names:
            root = ET.fromstring(workbook.read("xl/sharedStrings.xml"))
            strings = ["".join(t.text or "" for t in si.findall(".//main:t", NS))
                       for si in root.findall("main:si", NS)]

        workbook_xml = ET.fromstring(workbook.read("xl/workbook.xml"))
        first_sheet = workbook_xml.find("main:sheets/main:sheet", NS)
        if first_sheet is None:
            raise ValueError("The workbook has no worksheets")
        rel_id = first_sheet.get(f"{{{NS['rel']}}}id")
        rels = ET.fromstring(workbook.read("xl/_rels/workbook.xml.rels"))
        target = next((rel.get("Target") for rel in rels.findall("pkg:Relationship", NS)
                       if rel.get("Id") == rel_id), None)
        if not target:
            raise ValueError("Could not find the first worksheet")
        sheet_path = target.lstrip("/") if target.startswith("/") else f"xl/{target}"
        sheet = ET.fromstring(workbook.read(sheet_path))

        rows: list[list[str]] = []
        for row in sheet.findall(".//main:sheetData/main:row", NS):
            values = []
            for cell in row.findall("main:c", NS):
                ref = cell.get("r", "A1")
                letters = re.match(r"[A-Z]+", ref).group(0)
                col = 0
                for char in letters:
                    col = col * 26 + ord(char) - 64
                while len(values) < col:
                    values.append("")
                values[col - 1] = cell_value(cell, strings)
            rows.append(values)
        return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path, help="Official ICD-10 XLSX downloaded from Helsedirektoratet")
    parser.add_argument("--output", type=Path, default=Path("data/processed/icd10.csv"))
    args = parser.parse_args()
    rows = read_first_sheet(args.workbook)
    header_index = None
    code_index = title_index = None
    extra_index = None
    for idx, row in enumerate(rows[:30]):
        names = [canonical(value) for value in row]
        code_index = next((i for i, name in enumerate(names) if name in ("kode", "code")), None)
        title_index = next((i for i, name in enumerate(names)
                            if name in ("tekst", "tittel", "beskrivelse", "description", "name")
                            or name.startswith("tekstutenlengde")), None)
        extra_index = next((i for i, name in enumerate(names)
                            if name.startswith("tekstmedmaksimalt")), None)
        if code_index is not None and title_index is not None and code_index != title_index:
            header_index = idx
            break
    if header_index is None:
        raise SystemExit(f"Could not identify code/title columns in first 30 rows: {rows[:3]}")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    count = 0
    with args.output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=("code", "title", "extra"))
        writer.writeheader()
        for row in rows[header_index + 1:]:
            code = row[code_index].strip() if code_index < len(row) else ""
            title = row[title_index].strip() if title_index < len(row) else ""
            if not code or not title:
                continue
            extra = row[extra_index].strip() if extra_index is not None and extra_index < len(row) else ""
            if extra == title:
                extra = ""
            writer.writerow({"code": code, "title": title, "extra": extra})
            count += 1
    print(f"Imported {count} rows to {args.output}")


if __name__ == "__main__":
    main()
