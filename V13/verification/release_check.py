"""Verify saved order totals, destination links, printed files and wiring labels."""
from decimal import Decimal as D
from html import unescape
from urllib.parse import unquote
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from zipfile import ZipFile
from pypdf import PdfReader

root = Path(__file__).resolve().parents[1]
if not __debug__:
    raise RuntimeError("Run with assertions on")

with ZipFile(root / "V13-Canada.xlsx") as book:
    def xml(part):
        return ET.fromstring(book.read("xl/" + part))

    sheet = xml("worksheets/sheet1.xml")
    review = xml("worksheets/sheet2.xml")
    rels = {r.get("Id"): r.get("Target") for r in xml("worksheets/_rels/sheet1.xml.rels")}
    links = {h.get("ref"): rels[h.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")]
             for h in sheet.findall(".//{*}hyperlink")}
    ss = ["".join(item.itertext()) for item in xml("sharedStrings.xml")] if "xl/sharedStrings.xml" in book.namelist() else []

def read_cells(page):
    result = {}
    for cell in page.findall(".//{*}c"):
        value = cell.findtext("{*}v", "")
        if cell.get("t") == "s":
            value = ss[int(value)]
        elif cell.get("t") == "inlineStr":
            value = "".join(cell.itertext())
        result[cell.get("r")] = value
    return result

cells, summary = read_cells(sheet), read_cells(review)
listing = (root / "V13-shopping.html").read_text("utf8")
rows = re.findall(r'<tr><td><a href="([^"]+)".*?<td>C\$([\d.]+)</td>', listing)
assert len(rows) == len(links) == 53
total = D(0)
for i, (url, cost) in enumerate(rows, 9):
    line = D(cells[f"D{i}"]) * D(cells[f"E{i}"])
    assert line.quantize(D(".01")) == D(cells[f"F{i}"]).quantize(D(".01")) == D(cost), i
    assert unquote(links[f"K{i}"]) == unquote(cells[f"K{i}"]) == unquote(unescape(url)), i
    total += D(cost)
assert total == D(cells["C5"]) == D(summary["D62"])
assert f"C${total}" in listing and total <= 200
print(f"PASS 53 line totals and supplier link targets, C${total} before tax and delivery")
for name, qty in (("clamps", 4), ("fit-test", 3), ("stl", 21)):
    assert len(list((root / name).glob("*.stl"))) == qty
for name in ("Handset", "V13", "axle_spacer"):
    assert (root / (name + ".step")).stat().st_size > 1000
guide = PdfReader(root / "V13-assembly-guide.pdf")
diagram = PdfReader(root / "controller/V13-wiring.pdf")
assert len(guide.pages) == 30 and len(diagram.pages) == 2
assert "12 V 3 A adapter" in " ".join(guide.pages[19].extract_text().split())
for page in (guide.pages[-1], diagram.pages[-1]):
    text = page.extract_text()
    for token in ("12 V / 3 A DC", "2 A MINI", "D5", "Key Hall"):
        assert token in text, token
print("PASS 28 STLs, three STEP files, assembly guide and wiring labels")
