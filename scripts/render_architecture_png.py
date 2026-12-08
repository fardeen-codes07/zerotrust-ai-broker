"""Render a legible dependency-free PNG diagram from explicit pixel primitives."""
from __future__ import annotations

import struct
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W, H, SCALE = 1800, 1180, 4
BG = (247, 249, 252)
INK = (28, 43, 64)
BLUE = (56, 89, 133)
TEAL = (43, 139, 128)
PALE = (255, 255, 255)
ORANGE = (205, 143, 45)
FONT = {
    "A":"01110/10001/10001/11111/10001/10001/10001", "B":"11110/10001/10001/11110/10001/10001/11110",
    "C":"01111/10000/10000/10000/10000/10000/01111", "D":"11110/10001/10001/10001/10001/10001/11110",
    "E":"11111/10000/10000/11110/10000/10000/11111", "F":"11111/10000/10000/11110/10000/10000/10000",
    "G":"01111/10000/10000/10111/10001/10001/01111", "H":"10001/10001/10001/11111/10001/10001/10001",
    "I":"11111/00100/00100/00100/00100/00100/11111", "J":"00111/00010/00010/00010/10010/10010/01100",
    "K":"10001/10010/10100/11000/10100/10010/10001", "L":"10000/10000/10000/10000/10000/10000/11111",
    "M":"10001/11011/10101/10101/10001/10001/10001", "N":"10001/11001/10101/10011/10001/10001/10001",
    "O":"01110/10001/10001/10001/10001/10001/01110", "P":"11110/10001/10001/11110/10000/10000/10000",
    "Q":"01110/10001/10001/10001/10101/10010/01101", "R":"11110/10001/10001/11110/10100/10010/10001",
    "S":"01111/10000/10000/01110/00001/00001/11110", "T":"11111/00100/00100/00100/00100/00100/00100",
    "U":"10001/10001/10001/10001/10001/10001/01110", "V":"10001/10001/10001/10001/10001/01010/00100",
    "W":"10001/10001/10001/10101/10101/10101/01010", "X":"10001/10001/01010/00100/01010/10001/10001",
    "Y":"10001/10001/01010/00100/00100/00100/00100", "Z":"11111/00001/00010/00100/01000/10000/11111",
    "0":"01110/10001/10011/10101/11001/10001/01110", "1":"00100/01100/00100/00100/00100/00100/01110",
    "2":"01110/10001/00001/00010/00100/01000/11111", "3":"11110/00001/00001/01110/00001/00001/11110",
    "4":"00010/00110/01010/10010/11111/00010/00010", "5":"11111/10000/10000/11110/00001/00001/11110",
    "6":"01110/10000/10000/11110/10001/10001/01110", "7":"11111/00001/00010/00100/01000/01000/01000",
    "8":"01110/10001/10001/01110/10001/10001/01110", "9":"01110/10001/10001/01111/00001/00001/01110",
    "-":"00000/00000/00000/11111/00000/00000/00000", ".":"00000/00000/00000/00000/00000/00110/00110",
    ":":"00000/00110/00110/00000/00110/00110/00000", "/":"00001/00010/00010/00100/01000/01000/10000",
    "+":"00000/00100/00100/11111/00100/00100/00000", "_":"00000/00000/00000/00000/00000/00000/11111",
}
pixels = bytearray(BG * (W * H))

def pixel(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        pixels[i:i+3] = bytes(color)

def rect(x, y, w, h, fill, stroke=INK, thickness=4):
    for yy in range(y, y+h):
        for xx in range(x, x+w):
            if xx < x+thickness or xx >= x+w-thickness or yy < y+thickness or yy >= y+h-thickness:
                pixel(xx, yy, stroke)
            else:
                pixel(xx, yy, fill)

def line(x1, y1, x2, y2, color=BLUE, width=5):
    dx, dy = abs(x2-x1), -abs(y2-y1)
    sx, sy = (1 if x1 < x2 else -1), (1 if y1 < y2 else -1)
    err = dx + dy
    while True:
        for oy in range(-width//2, width//2+1):
            for ox in range(-width//2, width//2+1):
                pixel(x1+ox, y1+oy, color)
        if x1 == x2 and y1 == y2: break
        e2 = 2*err
        if e2 >= dy: err += dy; x1 += sx
        if e2 <= dx: err += dx; y1 += sy

def arrow(x1, y1, x2, y2, color=BLUE, width=5):
    line(x1, y1, x2, y2, color, width)
    if abs(x2-x1) >= abs(y2-y1):
        s = 1 if x2 >= x1 else -1
        line(x2, y2, x2-18*s, y2-12, color, width)
        line(x2, y2, x2-18*s, y2+12, color, width)
    else:
        s = 1 if y2 >= y1 else -1
        line(x2, y2, x2-12, y2-18*s, color, width)
        line(x2, y2, x2+12, y2-18*s, color, width)

def text(x, y, value, color=INK, scale=SCALE, centered=False):
    value = value.upper()
    char_w = 6 * scale
    if centered: x -= len(value) * char_w // 2
    for ch in value:
        glyph = FONT.get(ch, "00000/00000/00000/00000/00000/00000/00000").split("/")
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    for oy in range(scale):
                        for ox in range(scale): pixel(x+gx*scale+ox, y+gy*scale+oy, color)
        x += char_w

def label_box(x, y, w, h, title, sub=None, fill=PALE, stroke=BLUE):
    rect(x, y, w, h, fill, stroke)
    lines = title.split("\n")
    sub_lines = sub.split("\n") if sub else []
    start_y = y + (h - len(lines)*32 - len(sub_lines)*30)//2
    for i, row in enumerate(lines): text(x+w//2, start_y+i*32, row, centered=True)
    for i, row in enumerate(sub_lines):
        text(x+w//2, start_y+len(lines)*32+5+i*30, row, color=BLUE, scale=4, centered=True)

# Title and agent row.
text(55, 35, "ZEROTRUST AI / MCP SECURITY ARCHITECTURE", scale=5)
agent_x = [55, 405, 755, 1105, 1455]
agent_labels = ["FINANCE\nAGENT", "HR AGENT", "CLOUDOPS", "SEC INVEST\nAGENT", "SUPPORT\nAGENT"]
for x, label in zip(agent_x, agent_labels): label_box(x, 115, 290, 125, label, "TOKEN+CLAIM", (232, 239, 249), BLUE)

# Explicit trust boundary around broker components.
rect(45, 330, 1125, 490, (230, 246, 242), TEAL, 6)
text(75, 350, "MCP PROXY / BROKER TRUST BOUNDARY", TEAL, scale=4)
label_box(80, 420, 300, 112, "IDENTITY\nVERIFY", "TOKEN+CLAIM", stroke=TEAL)
label_box(445, 420, 300, 112, "POLICY\nENGINE", "ROLE/SCOPE", stroke=TEAL)
label_box(810, 420, 300, 112, "DETECTION", "ARGS+OUTPUT", stroke=TEAL)
label_box(810, 600, 300, 112, "RISK\nEVALUATION", "SIGNALS+PII", stroke=TEAL)
label_box(445, 600, 300, 112, "DECISION\nENGINE", "RULE+REASON", stroke=TEAL)
rect(80, 580, 300, 200, (255,255,255), TEAL, 4)
text(230, 595, "OUTCOMES", centered=True)
for i, outcome in enumerate(("ALLOW", "MONITOR", "STEP-UP", "BLOCK")):
    text(230, 635+i*32, outcome, centered=True)

# Tools and supporting review systems sit outside the agent/broker trust boundary.
label_box(1260, 350, 480, 250, "COMPANY TOOLS", "FIN/HR/CLOUD\nSEC/SUPPORT/WEB", (255, 242, 220), ORANGE)
text(1500, 550, "DOCS/EMAIL/WEB", ORANGE, scale=4, centered=True)
label_box(1260, 670, 480, 120, "LEGITIMATE STEP-UP", "AFTER STEP-UP\nHUMAN REVIEW", (255,255,255), ORANGE)
label_box(200, 925, 600, 135, "APPEND-ONLY JSONL AUDIT", "HASH-CHAIN / RUN IDS\nDECISIONS", (239, 244, 250), BLUE)
label_box(1000, 925, 650, 135, "SOC DASHBOARD / REVIEW", "CONCEPT ONLY\nNO UI IMPLEMENTED", (239, 244, 250), BLUE)

# Data flows. Agent calls enter identity; broker decision controls tool forwarding;
# outputs return through detection. Audit evidence flows to SOC. Step-up uses approval only.
for x in [200, 550, 900, 1250, 1600]: arrow(x, 240, 220+(x-200)//4, 415, BLUE, 4)
arrow(380, 475, 440, 475, TEAL, 5)
arrow(745, 475, 805, 475, TEAL, 5)
arrow(960, 535, 960, 595, TEAL, 5)
arrow(810, 655, 745, 655, TEAL, 5)
arrow(445, 655, 380, 655, TEAL, 5)
line(380, 700, 380, 850, BLUE, 5)
line(380, 850, 1210, 850, BLUE, 5)
line(1210, 850, 1210, 500, BLUE, 5)
arrow(1210, 500, 1250, 500, BLUE, 5)
arrow(1250, 540, 1110, 470, ORANGE, 4) # untrusted tool result returns to inspection
arrow(380, 700, 1250, 710, ORANGE, 4)
arrow(1250, 750, 380, 710, ORANGE, 4)
arrow(590, 715, 500, 920, BLUE, 5)
arrow(800, 990, 995, 990, BLUE, 5)
text(55, 1090, "SOLID ARROWS: CALL / RESULT FLOW", BLUE, scale=4)
text(55, 1130, "BROKER TOKEN USED ONLY UPSTREAM", BLUE, scale=4)

def chunk(kind, data):
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind+data) & 0xffffffff)

raw = bytearray()
for y in range(H):
    raw.append(0)
    raw.extend(pixels[y*W*3:(y+1)*W*3])
png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">2I5B", W, H, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")
out = ROOT / "diagrams" / "architecture.png"
out.write_bytes(png)
print(f"Wrote {out} ({W}x{H}, RGB PNG)")
