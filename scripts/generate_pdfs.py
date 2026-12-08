"""Create simple A4 PDFs from the reviewed Markdown without third-party dependencies."""
from __future__ import annotations

import json
import re
import textwrap
import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "submission"
PAGE_W, PAGE_H = 595, 842
LEFT, RIGHT, TOP, BOTTOM = 52, 52, 790, 48

DOCUMENTS = {
    "Technical_Proposal.pdf": "docs/TECHNICAL_PROPOSAL.md",
    "Security_Evaluation_Report.pdf": "docs/SECURITY_EVALUATION_REPORT.md",
    "Team_Presentation.pdf": "docs/TEAM_PRESENTATION.md",
    "Technical_QA_Preparation.pdf": "docs/TECHNICAL_QA_PREPARATION.md",
    "Project_Explanation.pdf": "docs/PROJECT_EXPLANATION.md",
    "SUPPLEMENTARY_INDEX.pdf": "docs/SUPPLEMENTARY_INDEX.md",
}


def clean_markdown(value: str) -> str:
    value = re.sub(r"\[([^]]+)\]\(([^)]+)\)", r"\1 [\2]", value)
    value = value.replace("**", "").replace("__", "").replace("`", "")
    value = value.replace("|", " | ").replace("\t", "    ")
    value = value.replace("•", "-").replace("→", "->").replace("—", "- ").replace("–", "-")
    value = value.replace("“", '"').replace("”", '"').replace("’", "'").replace("‘", "'")
    return value.strip()


def layout(markdown: str):
    pages, current = [], []
    y = TOP
    in_fence = False

    def new_page():
        nonlocal current, y
        if current:
            pages.append(current)
        current, y = [], TOP

    for source in markdown.splitlines():
        if source.strip().startswith("```"):
            in_fence = not in_fence
            continue
        line = source.strip()
        if line == "---":
            new_page()
            continue
        if not line:
            y -= 7
            continue
        heading = len(line) - len(line.lstrip("#")) if line.startswith("#") else 0
        if heading:
            line = line[heading:].strip()
            size, leading = (16, 22) if heading == 1 else (13, 18)
            wrapped = textwrap.wrap(clean_markdown(line), width=62 if size == 16 else 74) or [""]
        else:
            size, leading = (11, 14)
            line = clean_markdown(line)
            line = re.sub(r"^[-*+]\s+", "- ", line)
            wrapped = textwrap.wrap(line, width=74, subsequent_indent="  ") or [""]
        for text in wrapped:
            if y < BOTTOM + leading:
                new_page()
            current.append({"text": text, "x": LEFT, "y": y, "size": size})
            y -= leading
        if heading:
            y -= 3
    if current:
        pages.append(current)
    return pages


def pdf_string(text: str) -> bytes:
    raw = text.encode("cp1252", errors="replace")
    out = bytearray(b"(")
    for byte in raw:
        if byte in (40, 41, 92):
            out.extend(b"\\" + bytes([byte]))
        elif byte < 32 or byte > 126:
            out.extend(f"\\{byte:03o}".encode("ascii"))
        else:
            out.append(byte)
    out.extend(b")")
    return bytes(out)


def _architecture_rgb():
    png = (ROOT / "diagrams/architecture.png").read_bytes()
    pos, chunks = 8, []
    while pos < len(png):
        length = struct.unpack(">I", png[pos:pos+4])[0]
        kind = png[pos+4:pos+8]
        payload = png[pos+8:pos+8+length]
        if kind == b"IHDR":
            width, height, depth, color, *_ = struct.unpack(">2I5B", payload)
        elif kind == b"IDAT":
            chunks.append(payload)
        pos += length + 12
    if depth != 8 or color != 2:
        raise ValueError("architecture PNG must be RGB 8-bit")
    packed = zlib.decompress(b"".join(chunks))
    stride, rgb = width * 3, bytearray()
    for row in range(height):
        start = row * (stride + 1)
        if packed[start] != 0:
            raise ValueError("architecture PNG uses an unsupported row filter")
        rgb.extend(packed[start+1:start+1+stride])
    return width, height, zlib.compress(bytes(rgb), 9)


def make_pdf(pages, title: str, diagram: bool = False) -> bytes:
    objects: list[bytes] = [b""]
    def add(obj: bytes) -> int:
        objects.append(obj)
        return len(objects) - 1

    catalog_id = add(b"")
    pages_id = add(b"")
    font_id = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>")
    image_id = None
    image_data = None
    if diagram:
        image_w, image_h, image_data = _architecture_rgb()
        image_id = add(
            f"<< /Type /XObject /Subtype /Image /Width {image_w} /Height {image_h} /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /FlateDecode /Length {len(image_data)} >>\nstream\n".encode()
            + image_data + b"\nendstream"
        )
    page_ids = []
    for page_index, page in enumerate(pages):
        commands = [b"BT"]
        for item in page:
            commands.extend([
                f"/F1 {item['size']} Tf".encode("ascii"),
                f"1 0 0 1 {item['x']} {item['y']} Tm".encode("ascii"),
                pdf_string(item["text"]) + b" Tj",
            ])
        commands.append(b"ET")
        landscape = diagram and page_index == len(pages)-1
        if landscape:
            commands.extend([b"q", b"792 0 0 519 25 36 cm", b"/Im1 Do", b"Q"])
        stream = b"\n".join(commands)
        content_id = add(b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream")
        page_box = "[0 0 842 595]" if landscape else f"[0 0 {PAGE_W} {PAGE_H}]"
        resources = f"/Font << /F1 {font_id} 0 R >>"
        if landscape:
            resources += f" /XObject << /Im1 {image_id} 0 R >>"
        page_id = add(
            f"<< /Type /Page /Parent {pages_id} 0 R /MediaBox {page_box} ".encode()
            + f"/Resources << {resources} >> /Contents {content_id} 0 R >>".encode()
        )
        page_ids.append(page_id)
    kids = b" ".join(f"{page_id} 0 R".encode() for page_id in page_ids)
    objects[pages_id] = f"<< /Type /Pages /Kids [{kids.decode()}] /Count {len(page_ids)} >>".encode()
    objects[catalog_id] = f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode()
    info_id = add(b"<< /Title " + pdf_string(title) + b" /Producer (ZeroTrust AI local Markdown PDF writer) >>")

    result = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for index, obj in enumerate(objects[1:], 1):
        offsets.append(len(result))
        result.extend(f"{index} 0 obj\n".encode())
        result.extend(obj)
        result.extend(b"\nendobj\n")
    xref_offset = len(result)
    result.extend(f"xref\n0 {len(objects)}\n".encode())
    result.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        result.extend(f"{offset:010d} 00000 n \n".encode())
    result.extend(
        f"trailer\n<< /Size {len(objects)} /Root {catalog_id} 0 R /Info {info_id} 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n".encode()
    )
    return bytes(result)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    validation = []
    previews = {}
    for filename, source in DOCUMENTS.items():
        source_path = ROOT / source
        pages = layout(source_path.read_text(encoding="utf-8-sig"))
        include_diagram = filename == "Technical_Proposal.pdf"
        if include_diagram:
            pages.append([{"text": "Architecture diagram", "x": 36, "y": 570, "size": 14}])
        if filename in {"Technical_Proposal.pdf", "Security_Evaluation_Report.pdf"} and len(pages) > 5:
            raise SystemExit(f"{filename} exceeds the five-page limit: {len(pages)}")
        if not pages or any(line["size"] < 11 for page in pages for line in page):
            raise SystemExit(f"{filename} violates the minimum-font or empty-document rule")
        output = OUT / filename
        output.write_bytes(make_pdf(pages, filename.removesuffix(".pdf").replace("_", " "), diagram=include_diagram))
        previews[filename] = pages
        validation.append(f"{filename}: generated {len(pages)} A4 pages; minimum font {min(line['size'] for p in pages for line in p)} pt")
    (ROOT / "evidence/tests/pdf_layout.json").write_text(json.dumps(previews, indent=2), encoding="utf-8")
    (ROOT / "evidence/tests/pdf_generation.txt").write_text("\n".join(validation) + "\n", encoding="utf-8")
    print("\n".join(validation))


if __name__ == "__main__":
    main()
