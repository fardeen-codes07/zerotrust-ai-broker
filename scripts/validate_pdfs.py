"""Structural and layout checks for the generated simple A4 PDFs."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "submission"
LAYOUT = json.loads((ROOT / "evidence/tests/pdf_layout.json").read_text(encoding="utf-8"))
WIDTHS = {
    **dict.fromkeys(" !'(),-./:;Iijl", 278),
    **dict.fromkeys('"', 355), **dict.fromkeys("0123456789", 556),
    **dict.fromkeys("ABCDEFGHIJKLMNOPQRSTUVWXYZ", 667),
    **dict.fromkeys("abcdefghijklmnopqrstuvwxyz", 556),
    **dict.fromkeys("MW", 850), **dict.fromkeys("mw", 800),
    **dict.fromkeys("ft", 300), **dict.fromkeys("r", 350),
}


def width(text: str, size: float) -> float:
    return sum(WIDTHS.get(ch, 556) for ch in text) * size / 1000


def validate(path: Path, pages_layout: list) -> list[str]:
    data = path.read_bytes()
    if not data.startswith(b"%PDF-1.4\n") or not data.rstrip().endswith(b"%%EOF"):
        raise ValueError("missing PDF header or EOF marker")
    sx = re.search(rb"startxref\s+(\d+)\s+%%EOF", data)
    if not sx:
        raise ValueError("missing startxref")
    xref = int(sx.group(1))
    if data[xref:xref+4] != b"xref":
        raise ValueError("startxref does not point to xref table")
    xref_table = data[xref:].splitlines()
    _, count = xref_table[1].split()
    count = int(count)
    for number, row in enumerate(xref_table[3:2+count], 1):
        offset = int(row[:10])
        if not data[offset:].startswith(f"{number} 0 obj\n".encode()):
            raise ValueError(f"bad xref offset for object {number}")
    page_boxes = [tuple(map(int, m)) for m in re.findall(rb"/MediaBox \[0 0 (\d+) (\d+)\]", data)]
    page_count = len(page_boxes)
    if page_count != len(pages_layout):
        raise ValueError(f"page count mismatch: PDF {page_count}, layout {len(pages_layout)}")
    sizes = [float(x) for x in re.findall(rb"/(?:F1)\s+(\d+(?:\.\d+)?)\s+Tf", data)]
    if not sizes or min(sizes) < 11:
        raise ValueError(f"font minimum below 11 pt: {min(sizes) if sizes else 'none'}")
    streams = re.findall(rb"/Length\s+(\d+)\s*>>\s*stream\n(.*?)\nendstream", data, re.S)
    expected_streams = page_count + (1 if path.name == "Technical_Proposal.pdf" else 0)
    if len(streams) != expected_streams:
        raise ValueError(f"expected {expected_streams} content/image streams, found {len(streams)}")
    for length, stream in streams:
        if int(length) != len(stream):
            raise ValueError("content stream length mismatch")
    for page_num, (page, (page_w, page_h)) in enumerate(zip(pages_layout, page_boxes), 1):
        if (page_w, page_h) not in {(595, 842), (842, 595)}:
            raise ValueError(f"page {page_num}: dimensions are not A4")
        landscape = page_w > page_h
        left, bottom, right, top = (25, 36, 817, 580) if landscape else (52, 48, 543, 790)
        for item in page:
            x, y, size = float(item["x"]), float(item["y"]), float(item["size"])
            if x < left or y-size < bottom or y > top:
                raise ValueError(f"page {page_num}: text baseline outside A4 content area")
            if x + width(item["text"], size) > right:
                raise ValueError(f"page {page_num}: line exceeds right margin: {item['text']}")
    return [f"{path.name}: {page_count} A4 pages, min {min(sizes):g} pt, xref/streams/layout bounds PASS"]


def main():
    lines = []
    for filename, pages in LAYOUT.items():
        path = PDF_DIR / filename
        if not path.exists():
            raise SystemExit(f"missing requested PDF: {path}")
        lines.extend(validate(path, pages))
        if filename in {"Technical_Proposal.pdf", "Security_Evaluation_Report.pdf"} and len(pages) > 5:
            raise SystemExit(f"{filename} exceeds five pages")
    lines.append("PDF renderer unavailable; raster rendering and visual overflow review: NOT TESTED.")
    (ROOT / "evidence/tests/pdf_validation.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
