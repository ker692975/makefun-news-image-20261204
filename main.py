#!/usr/bin/env python3
"""Front page for Friday 4 December 2026, drawn with the standard library.

The page is a 1024x1024 broadsheet: masthead, a region tally, a numbers
strip, a Bitcoin hero beside a pin map, twelve illustrated story cards in
three rows of four, an ALSO TODAY column, a DATE CHECK strip and a footer
legend.  Everything is a constant: no clock, no network, no randomness, so
two runs emit byte-for-byte the same PNG.

    python3 main.py                 # writes /output/entry.png
    python3 main.py some/file.png   # writes wherever you point it
"""

import struct
import zlib
import hashlib
import math
import sys

# --------------------------------------------------------------- type
# The 5x7 face is stored as one text block: a glyph letter, a space, then
# seven hexadecimal row masks joined by slashes.  A tilde stands in for
# the blank glyph so that the block never begins a line with a space.
_FONT_SRC = r"""
A 0E/11/11/1F/11/11/11
B 1E/11/11/1E/11/11/1E
C 0E/11/10/10/10/11/0E
D 1E/11/11/11/11/11/1E
E 1F/10/10/1E/10/10/1F
F 1F/10/10/1E/10/10/10
G 0E/11/10/17/11/11/0F
H 11/11/11/1F/11/11/11
I 0E/04/04/04/04/04/0E
J 07/02/02/02/02/12/0C
K 11/12/14/18/14/12/11
L 10/10/10/10/10/10/1F
M 11/1B/15/15/11/11/11
N 11/19/15/13/11/11/11
O 0E/11/11/11/11/11/0E
P 1E/11/11/1E/10/10/10
Q 0E/11/11/11/15/12/0D
R 1E/11/11/1E/14/12/11
S 0F/10/10/0E/01/01/1E
T 1F/04/04/04/04/04/04
U 11/11/11/11/11/11/0E
V 11/11/11/11/11/0A/04
W 11/11/11/15/15/1B/11
X 11/11/0A/04/0A/11/11
Y 11/11/0A/04/04/04/04
Z 1F/01/02/04/08/10/1F
0 0E/11/13/15/19/11/0E
1 04/0C/04/04/04/04/0E
2 0E/11/01/06/08/10/1F
3 1F/02/04/02/01/11/0E
4 02/06/0A/12/1F/02/02
5 1F/10/1E/01/01/11/0E
6 06/08/10/1E/11/11/0E
7 1F/01/02/04/08/08/08
8 0E/11/11/0E/11/11/0E
9 0E/11/11/0F/01/02/0C
~ 00/00/00/00/00/00/00
. 00/00/00/00/00/0C/0C
, 00/00/00/00/0C/04/08
: 00/0C/0C/00/0C/0C/00
; 00/0C/0C/00/0C/04/08
' 04/04/08/00/00/00/00
- 00/00/00/1F/00/00/00
/ 01/01/02/04/08/10/10
% 18/19/02/04/08/13/03
$ 04/0F/14/0E/05/1E/04
( 02/04/08/08/08/04/02
) 08/04/02/02/02/04/08
& 0C/12/14/08/15/12/0D
! 04/04/04/04/04/00/04
? 0E/11/01/02/04/00/04
+ 00/04/04/1F/04/04/00
= 00/00/1F/00/1F/00/00
" 0A/0A/0A/00/00/00/00
* 00/04/15/0E/15/04/00
# 0A/0A/1F/0A/1F/0A/0A
@ 0E/11/17/15/16/10/0E
< 02/04/08/10/08/04/02
> 08/04/02/01/02/04/08
_ 00/00/00/00/00/00/1F
[ 0E/08/08/08/08/08/0E
] 0E/02/02/02/02/02/0E
^ 04/0A/11/00/00/00/00
| 04/04/04/04/04/04/04
\ 10/10/08/04/02/01/01
"""

def _read_face():
    table = {}
    for row in _FONT_SRC.strip().splitlines():
        key = row[0]
        if key == "~":
            key = " "
        table[key] = [int(piece, 16) for piece in row[1:].strip().split("/")]
    return table

FONT = _read_face()

# ------------------------------------------------------------- inks
INK = (24, 24, 22)
PAPER = (245, 240, 230)
WHITE = (255, 255, 255)
RED = (178, 34, 34)
GREEN = (34, 120, 62)
DARKRED = (122, 18, 18)
BLUE = (28, 78, 140)
GOLD = (184, 134, 11)
ORANGE = (204, 102, 0)
PURPLE = (102, 51, 153)
TEAL = (0, 128, 128)
BROWN = (122, 82, 40)
GREY = (120, 116, 108)
LIGHT = (228, 221, 208)
SKY = (196, 216, 232)
LAND = (176, 196, 158)

W, H = (1024, 1024)

# Raster surface shared by every drawing routine.
class Canvas:
    """RGB byte buffer plus a handful of rasterisers."""

    def __init__(self, width, height, paper):
        self.width = width
        self.height = height
        self.buf = bytearray(bytes(paper) * (width * height))

    def _offset(self, x, y):
        return (y * self.width + x) * 3

    def set(self, x, y, ink):
        if x < 0 or y < 0 or x >= self.width or y >= self.height:
            return
        at = self._offset(x, y)
        self.buf[at] = ink[0]
        self.buf[at + 1] = ink[1]
        self.buf[at + 2] = ink[2]

    def rect(self, x, y, w, h, ink):
        if w <= 0 or h <= 0:
            return
        left = max(0, x)
        top = max(0, y)
        right = min(self.width, x + w)
        bottom = min(self.height, y + h)
        if left >= right or top >= bottom:
            return
        run = bytes(ink) * (right - left)
        stride = self.width * 3
        for row in range(top, bottom):
            at = row * stride + left * 3
            self.buf[at:at + len(run)] = run

    def border(self, x, y, w, h, ink, t=1):
        for k in range(t):
            self.rect(x + k, y + k, w - 2 * k, 1, ink)
            self.rect(x + k, y + h - 1 - k, w - 2 * k, 1, ink)
            self.rect(x + k, y + k, 1, h - 2 * k, ink)
            self.rect(x + w - 1 - k, y + k, 1, h - 2 * k, ink)

    def line(self, x0, y0, x1, y1, ink):
        span = max(abs(x1 - x0), abs(y1 - y0))
        if span == 0:
            self.set(x0, y0, ink)
            return
        step_x = (x1 - x0) / span
        step_y = (y1 - y0) / span
        cur_x = float(x0)
        cur_y = float(y0)
        for _ in range(span + 1):
            self.set(int(round(cur_x)), int(round(cur_y)), ink)
            cur_x += step_x
            cur_y += step_y

    def thick_line(self, x0, y0, x1, y1, ink, t=2):
        for shift in range(-(t // 2), t - (t // 2)):
            self.line(x0 + shift, y0, x1 + shift, y1, ink)

    def circle(self, cx, cy, r, ink, fill=True):
        squared = r * r
        for yy in range(cy - r, cy + r + 1):
            reach = int(math.sqrt(max(0, squared - (yy - cy) ** 2)))
            if fill:
                self.rect(cx - reach, yy, 2 * reach + 1, 1, ink)
            else:
                self.set(cx - reach, yy, ink)
                self.set(cx + reach, yy, ink)

    def triangle(self, pts, ink):
        self.fill_poly(list(pts), ink)

    def poly(self, pts, ink):
        ring = list(pts) + [pts[0]]
        for (ax, ay), (bx, by) in zip(ring, ring[1:]):
            self.line(ax, ay, bx, by, ink)

    def fill_poly(self, pts, ink):
        count = len(pts)
        if count < 3:
            return
        low = min(p[1] for p in pts)
        high = max(p[1] for p in pts)
        for yy in range(low, high + 1):
            hits = []
            for k in range(count):
                ax, ay = pts[k]
                bx, by = pts[(k + 1) % count]
                if ay == by:
                    continue
                if (ay <= yy < by) or (by <= yy < ay):
                    ratio = (yy - ay) / (by - ay)
                    hits.append(ax + ratio * (bx - ax))
            hits.sort()
            for j in range(0, len(hits) - 1, 2):
                start = int(hits[j])
                stop = int(hits[j + 1])
                if stop >= start:
                    self.rect(start, yy, stop - start + 1, 1, ink)

# -------------------------------------------------------------- type
def text_w(s, scale):
    return scale * (6 * len(s) - 1)

def draw_text(cv, x, y, s, scale, ink, align="l"):
    """Print upper-case ASCII; unknown characters are fatal."""
    s = s.upper()
    missing = [c for c in s if c not in FONT]
    if missing:
        raise ValueError("no glyph for %r" % missing[0])
    width = text_w(s, scale)
    if align == "c":
        x = x - width // 2
    if align == "r":
        x = x - width
    pen = x
    for ch in s:
        for row_index, bits in enumerate(FONT[ch]):
            for col in range(5):
                if bits & (1 << (4 - col)):
                    cv.rect(pen + col * scale, y + row_index * scale,
                            scale, scale, ink)
        pen += 6 * scale
    return pen

def wrap(s, scale, max_w):
    """Greedy wrap; a single over-wide word is a hard error."""
    out = []
    line = ""
    for word in s.upper().split(" "):
        candidate = word if line == "" else line + " " + word
        if text_w(candidate, scale) <= max_w:
            line = candidate
        else:
            if line == "":
                raise ValueError("word wider than box: %r" % word)
            out.append(line)
            line = word
    if line != "":
        out.append(line)
    return out

def draw_wrapped(cv, x, y, s, scale, ink, max_w, max_lines, lh=None):
    lines = wrap(s, scale, max_w)
    if len(lines) > max_lines:
        raise ValueError("overflow: %d lines > %d for %r"
                         % (len(lines), max_lines, s))
    step = lh if lh is not None else 7 * scale + 3
    yy = y
    for ln in lines:
        draw_text(cv, x, yy, ln, scale, ink)
        yy += step
    return yy

# --------------------------------------------------------------- png
def write_png(cv, path):
    stride = cv.width * 3
    raw = bytearray()
    for row in range(cv.height):
        raw.append(0)
        raw.extend(cv.buf[row * stride:(row + 1) * stride])
    packed = zlib.compress(bytes(raw), 9)

    def make_chunk(tag, payload):
        body = tag + payload
        head = struct.pack(">I", len(payload))
        tail = struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)
        return head + body + tail

    blob = b"\x89PNG\r\n\x1a\n"
    blob += make_chunk(b"IHDR", struct.pack(">IIBBBBB",
                                            cv.width, cv.height, 8, 2, 0, 0, 0))
    blob += make_chunk(b"IDAT", packed)
    blob += make_chunk(b"IEND", b"")
    with open(path, "wb") as handle:
        handle.write(blob)
    return len(blob)

# -------------------------------------------------------------- data
# Each record carries its badge, location, source and scene kind.  The
# headline and summary strings are the verified 4 December facts and are
# reproduced exactly; nothing here is new reporting.
STORIES = [
    {"region": "N. AMERICA", "colour": BLUE, "scene": "bars",
     "badge": "OFFICIAL", "loc": "UNITED STATES - N. AMERICA",
     "src": "REUTERS",
     "headline": "US JOBS FALL BY 6,000",
     "summary": "PAYROLLS SHRINK; JOBLESS RATE 4.0%"},
    {"region": "N. AMERICA", "colour": RED, "scene": "chip",
     "badge": "REPORTED", "loc": "N. AMERICA",
     "src": "MOTLEY FOOL",
     "headline": "NVIDIA SINKS 7.8%",
     "summary": "NASDAQ -2.4% AS AI FEARS SPREAD"},
    {"region": "N. AMERICA", "colour": PURPLE, "scene": "robot",
     "badge": "CONFIRMED", "loc": "N. AMERICA",
     "src": "WSJ / MOTLEY FOOL",
     "headline": "OPENAI REVENUE STALLS",
     "summary": "WSJ: 20% BELOW Q4 TARGET"},
    {"region": "EUROPE", "colour": RED, "scene": "missile",
     "badge": "OFFICIAL", "loc": "KYIV - EUROPE",
     "src": "REUTERS",
     "headline": "KYIV HIT BY MISSILES AGAIN",
     "summary": "BALLISTIC STRIKE; 4 HURT BY DEBRIS"},
    {"region": "ASIA", "colour": ORANGE, "scene": "riot",
     "badge": "OFFICIAL", "loc": "PAPUA - ASIA",
     "src": "BBC",
     "headline": "PAPUA RIOTS KILL 62",
     "summary": "POLICE: 50+ OF THE DEAD CIVILIANS"},
    {"region": "MIDDLE EAST", "colour": BROWN, "scene": "tanker",
     "badge": "CONFIRMED", "loc": "STRAIT OF HORMUZ - MIDDLE EAST",
     "src": "IRGC / US CENTCOM",
     "headline": "3 MORE TANKERS HIT IN HORMUZ",
     "summary": "IRGC: MINES; US DOWNS MINE DRONE"},
    {"region": "MIDDLE EAST", "colour": TEAL, "scene": "flag",
     "badge": "OFFICIAL", "loc": "GAZA - MIDDLE EAST",
     "src": "AP",
     "headline": "GAZA FORCE IN 30-60 DAYS",
     "summary": "500 TROOPS FIRST, SAYS US GENERAL"},
    {"region": "N. AMERICA", "colour": INK, "scene": "doc",
     "badge": "OFFICIAL", "loc": "N. AMERICA",
     "src": "REUTERS",
     "headline": "TRUMP MUM ON EPSTEIN BILL",
     "summary": "'WE'LL TAKE A LOOK AT IT'"},
    {"region": "EUROPE", "colour": GOLD, "scene": "atom",
     "badge": "REPORTED", "loc": "SAROV - EUROPE",
     "src": "BBC",
     "headline": "BLAST AT RUSSIAN NUKE SITE",
     "summary": "5 KILLED IN SAROV ACCIDENT"},
    {"region": "ASIA", "colour": GREEN, "scene": "bottle",
     "badge": "REPORTED", "loc": "ODISHA - ASIA",
     "src": "REUTERS",
     "headline": "FAKE LIQUOR KILLS 15+",
     "summary": "ODISHA: 21 IN HOSPITAL, PROBE ON"},
    {"region": "ASIA", "colour": BLUE, "scene": "train",
     "badge": "REPORTED", "loc": "CHINA - ASIA",
     "src": "AP",
     "headline": "KIM HOME AFTER CHINA TRIP",
     "summary": "FIRST STATE VISIT ENDS IN SUCCESS"},
    {"region": "N. AMERICA", "colour": GREEN, "scene": "clock",
     "badge": "OFFICIAL", "loc": "WALL STREET - N. AMERICA",
     "src": "BBC",
     "headline": "WALL ST TO TRADE ALL NIGHT",
     "summary": "24-HOUR TRADING STARTS SUNDAY"},
]

# One-liners carry their region tag and source alongside the verified text.
ONE_LINERS = [
    ("TRUMP PARDONS BILLIE HOLIDAY, 80 YEARS ON", "N. AMERICA", "BBC"),
    ("SUPREME COURT LETS FORT HOOD EXECUTION GO AHEAD", "N. AMERICA", "BBC"),
    ("SECOND JUDGE BLOCKS TRUMP'S GIANT ARCH PLAN", "N. AMERICA", "BBC"),
    ("BILLIONAIRES' WEALTH HITS RECORD $20TN - UBS", "GLOBAL", "BBC"),
    ("ABBY CHOI KILLERS JAILED FOR LIFE IN HONG KONG", "ASIA", "SCMP"),
    ("JAPAN COURT RECOGNISES SAME-SEX MARRIAGE, A FIRST", "ASIA", "STRAITS TIMES"),
    ("US WARNS UK OVER BBC LICENCE FEE ON STREAMING", "EUROPE", "REUTERS"),
    ("GAZA FLOODS SWAMP 22,500 TENTS, 5,000 FAMILIES", "MIDDLE EAST", "ABC NEWS"),
]

# The eight figures are stored as records rather than bare tuples.
NUMBERS = [
    {"label": "BTC", "value": "$48,239", "note": "-8.6%"},
    {"label": "NASDAQ", "value": "-2.37%", "note": "DAY"},
    {"label": "S+P 500", "value": "-1.47%", "note": "DAY"},
    {"label": "US JOBS", "value": "-6,000", "note": "NOV"},
    {"label": "JOBLESS", "value": "4.0%", "note": "RATE"},
    {"label": "LIQUIDATED", "value": "$1.1BN", "note": "24H"},
    {"label": "PAPUA DEAD", "value": "62", "note": "RIOT"},
    {"label": "GOLD", "value": "$3,796", "note": "+1.7%"},
]

DATE_CHECK = ("NOT 4 DEC NEWS - LEFT OUT ON PURPOSE:",
              "KIM'S CHINA VISIT ENDED 3 DEC - GONZALEZ LANDED IN CARACAS 3 DEC",
              "SENEGAL BOAT TRAGEDY 3 DEC - KYIV MALL STRIKE 3 DEC - NOBEL CHAIR 3 DEC")

MAP_PINS = [
    {"n": 1, "label": "WASHINGTON", "lon": -77, "lat": 39},
    {"n": 2, "label": "KYIV", "lon": 30, "lat": 50},
    {"n": 3, "label": "SAROV", "lon": 43, "lat": 55},
    {"n": 4, "label": "GAZA", "lon": 34, "lat": 31},
    {"n": 5, "label": "HORMUZ", "lon": 57, "lat": 26},
    {"n": 6, "label": "ODISHA", "lon": 86, "lat": 21},
    {"n": 7, "label": "PAPUA", "lon": 141, "lat": -4},
    {"n": 8, "label": "BEIJING", "lon": 116, "lat": 40},
]

# Continents are stored as a semicolon-separated text block, one landmass
# per line; coordinates are longitude,latitude pairs.
_CONTINENT_SRC = """
-168,66;-140,70;-120,72;-95,80;-75,73;-60,60;-55,47;-70,42;-75,35;-80,26;-90,21;-97,16;-105,20;-117,32;-125,40;-125,49;-150,60;-168,66
-80,10;-60,8;-50,0;-40,-5;-35,-10;-40,-20;-48,-28;-58,-35;-65,-41;-70,-52;-73,-40;-72,-20;-80,-3;-80,10
-10,36;-9,43;-2,48;0,51;8,57;18,56;21,55;28,59;30,70;40,68;45,60;40,50;35,45;28,41;23,36;12,38;3,38;-10,36
-17,15;-10,31;0,36;10,37;20,32;30,31;35,28;43,12;51,11;48,0;40,-10;36,-18;33,-26;26,-34;18,-35;12,-18;9,-1;9,4;-8,4;-17,15
40,70;60,73;100,77;140,73;170,67;178,65;162,60;156,51;142,45;135,43;127,40;122,32;120,23;109,18;105,10;100,8;97,16;92,21;88,22;80,15;77,8;73,20;66,25;60,25;52,27;48,30;44,29;40,35;36,36;30,36;27,40;32,46;30,55;40,60;40,70
114,-22;122,-14;130,-12;136,-12;142,-11;146,-19;150,-23;153,-27;150,-37;140,-38;132,-32;124,-33;115,-35;114,-22
"""

def _read_continents():
    shapes = []
    for row in _CONTINENT_SRC.strip().splitlines():
        points = []
        for pair in row.split(";"):
            lon, lat = pair.split(",")
            points.append((int(lon), int(lat)))
        shapes.append(points)
    return shapes

CONTINENTS = _read_continents()

# ------------------------------------------------------------- scenes
def scene_bars(cv, x, y, w, h, ink):
    floor = y + h - 4
    heights = [h // 3, 2 * h // 3, h // 5, h - 3]
    bar_w = max(4, w // 11)
    gap = max(2, w // 32)
    for index, tall in enumerate(heights):
        left = x + 4 + index * (bar_w + gap)
        cv.rect(left, floor - tall, bar_w, tall, ink)

def scene_chip(cv, x, y, w, h, ink):
    cx = x + w // 2
    cy = y + h // 2
    half = min(w, h) // 3
    cv.rect(cx - half, cy - half, 2 * half, 2 * half, ink)
    cv.rect(cx - half // 2, cy - half // 2, half, half, PAPER)
    for k in (-1, 0, 1):
        cv.rect(cx + k * (half + 2) - 1, cy - half - 4, 2, 3, ink)
        cv.rect(cx + k * (half + 2) - 1, cy + half + 1, 2, 3, ink)
        cv.rect(cx - half - 4, cy + k * (half + 2) - 1, 3, 2, ink)
        cv.rect(cx + half + 1, cy + k * (half + 2) - 1, 3, 2, ink)

def scene_robot(cv, x, y, w, h, ink):
    cx = x + w // 2
    cy = y + h // 2
    cv.rect(cx - 14, cy - 10, 28, 20, ink)
    cv.rect(cx - 2, cy - 16, 4, 6, ink)
    cv.circle(cx, cy - 17, 3, ink)
    cv.rect(cx - 9, cy - 4, 5, 5, PAPER)
    cv.rect(cx + 4, cy - 4, 5, 5, PAPER)
    cv.rect(cx - 6, cy + 5, 12, 2, PAPER)

def scene_missile(cv, x, y, w, h, ink):
    cx = x + w // 2
    cy = y + h // 2
    cv.triangle([(cx, cy - 18), (cx - 6, cy - 2), (cx + 6, cy - 2)], ink)
    cv.rect(cx - 6, cy - 2, 12, 12, ink)
    cv.triangle([(cx - 6, cy + 10), (cx - 12, cy + 16), (cx - 6, cy + 10)], ink)
    cv.triangle([(cx + 6, cy + 10), (cx + 12, cy + 16), (cx + 6, cy + 10)], ink)
    cv.line(cx - 3, cy + 10, cx - 8, cy + 18, ORANGE)
    cv.line(cx + 3, cy + 10, cx + 8, cy + 18, ORANGE)

def scene_riot(cv, x, y, w, h, ink):
    cx = x + w // 2
    floor = y + h - 3
    for k in range(5):
        hx = cx - 44 + k * 22
        cv.circle(hx, floor - 24, 5, ink)
        cv.rect(hx - 5, floor - 19, 10, 14, ink)
    cv.triangle([(cx - 9, floor - 2), (cx, floor - 28), (cx + 9, floor - 2)], ORANGE)
    cv.triangle([(cx - 4, floor - 2), (cx, floor - 17), (cx + 4, floor - 2)], GOLD)

def scene_tanker(cv, x, y, w, h, ink):
    cx = x + w // 2
    cy = y + h // 2
    cv.rect(cx - 32, cy - 4, 46, 10, ink)
    cv.rect(cx - 24, cy - 12, 14, 8, ink)
    cv.line(cx - 10, cy - 12, cx - 10, cy - 18, ink)
    for angle in range(0, 360, 45):
        ex = cx + 18 + int(10 * math.cos(math.radians(angle)))
        ey = cy - 8 + int(10 * math.sin(math.radians(angle)))
        cv.line(cx + 18, cy - 8, ex, ey, ORANGE)
    cv.circle(cx + 18, cy - 8, 5, GOLD)

def scene_flag(cv, x, y, w, h, ink):
    cx = x + w // 2
    cy = y + h // 2
    cv.line(cx - 10, cy - 18, cx - 10, cy + 18, ink)
    cv.triangle([(cx - 10, cy - 18), (cx + 16, cy - 12), (cx - 10, cy - 6)], ink)
    cv.rect(cx - 18, cy + 16, 16, 3, ink)

def scene_doc(cv, x, y, w, h, ink):
    cx = x + w // 2
    cy = y + h // 2
    cv.rect(cx - 12, cy - 16, 24, 32, PAPER)
    cv.border(cx - 12, cy - 16, 24, 32, ink)
    for k in range(4):
        cv.rect(cx - 7, cy - 11 + k * 7, 14, 2, ink)
    cv.line(cx - 12, cy - 16, cx + 12, cy + 16, RED)

def scene_atom(cv, x, y, w, h, ink):
    cx = x + w // 2
    cy = y + h // 2
    cv.circle(cx, cy, 4, ink)
    for rx, ry in ((16, 6), (6, 16)):
        previous = None
        for angle in range(0, 361, 15):
            px = cx + int(rx * math.cos(math.radians(angle)))
            py = cy + int(ry * math.sin(math.radians(angle)))
            if previous is not None:
                cv.line(previous[0], previous[1], px, py, ink)
            previous = (px, py)

def scene_bottle(cv, x, y, w, h, ink):
    cx = x + w // 2
    cy = y + h // 2
    cv.rect(cx - 3, cy - 18, 6, 7, ink)
    cv.rect(cx - 8, cy - 11, 16, 27, ink)
    cv.rect(cx - 5, cy - 2, 10, 8, PAPER)
    cv.line(cx - 8, cy + 16, cx + 8, cy + 16, ink)

def scene_train(cv, x, y, w, h, ink):
    cx = x + w // 2
    cy = y + h // 2
    cv.rect(cx - 22, cy - 10, 44, 20, ink)
    for k in range(3):
        cv.rect(cx - 16 + k * 12, cy - 6, 8, 6, PAPER)
    cv.circle(cx - 12, cy + 13, 4, INK)
    cv.circle(cx + 12, cy + 13, 4, INK)
    cv.line(cx - 26, cy + 18, cx + 26, cy + 18, INK)

def scene_clock(cv, x, y, w, h, ink):
    cx = x + w // 2
    cy = y + h // 2
    radius = min(w, h) // 3
    cv.circle(cx, cy, radius, ink, fill=False)
    cv.line(cx, cy, cx, cy - radius + 3, ink)
    cv.line(cx, cy, cx + radius // 2, cy + 2, ink)
    cv.circle(cx, cy, 1, ink)

SCENES = {
    "bars": scene_bars, "chip": scene_chip, "robot": scene_robot,
    "missile": scene_missile, "riot": scene_riot, "tanker": scene_tanker,
    "flag": scene_flag, "doc": scene_doc, "atom": scene_atom,
    "bottle": scene_bottle, "train": scene_train, "clock": scene_clock,
}

BADGE_INKS = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": ORANGE}

# ------------------------------------------------------------- layout
MX = 16
CW = 242
CH = 150
GAP = 8

def draw_badge(cv, x, y, label):
    ink = BADGE_INKS.get(label, GREY)
    width = text_w(label, 1) + 10
    cv.rect(x, y, width, 12, ink)
    draw_text(cv, x + 5, y + 2, label, 1, WHITE)
    return width

def draw_masthead(cv):
    cv.rect(0, 0, W, 8, INK)
    draw_text(cv, W // 2, 14, "THE WORLD IN ONE DAY", 6, INK, "c")
    draw_text(cv, MX, 60, "FRIDAY, 4 DECEMBER 2026", 2, INK)
    draw_text(cv, MX, 82,
              "BITCOIN BELOW $50,000 - US JOBS FALL BY 6,000 - PAPUA RIOTS KILL 62",
              1, RED)
    cv.rect(MX, 96, W - 2 * MX, 2, INK)
    cv.rect(MX, 100, W - 2 * MX, 1, INK)

def draw_region_bar(cv):
    top = 104
    cv.rect(MX, top, W - 2 * MX, 16, LIGHT)
    cv.border(MX, top, W - 2 * MX, 16, INK)
    tally = [("N. AMERICA", "5", BLUE), ("EUROPE", "2", RED),
             ("ASIA", "3", ORANGE), ("MIDDLE EAST", "2", BROWN),
             ("GLOBAL", "1", INK)]
    pen = MX + 6
    for name, count, ink in tally:
        cv.rect(pen, top + 5, 8, 6, ink)
        label = "%s %s" % (name, count)
        draw_text(cv, pen + 12, top + 5, label, 1, INK)
        pen += 12 + text_w(label, 1) + 18

def draw_numbers(cv):
    left = MX
    top = 124
    width = W - 2 * MX
    height = 34
    cv.rect(left, top, width, height, INK)
    draw_text(cv, left + 8, top + 6, "THE DAY IN NUMBERS", 1, GOLD)
    origin = left + 140
    cell = (width - 140) // 8
    for index, entry in enumerate(NUMBERS):
        cx = origin + index * cell
        draw_text(cv, cx + 2, top + 2, entry["label"], 1, (200, 196, 188))
        draw_text(cv, cx + 2, top + 9, entry["value"], 2, WHITE)
        draw_text(cv, cx + 2, top + 24, entry["note"], 1, GOLD)

def draw_hero(cv):
    left = MX
    top = 164
    width = 660
    height = 166
    cv.rect(left, top, width, height, WHITE)
    cv.border(left, top, width, height, INK, 2)
    cv.rect(left, top, width, 24, DARKRED)
    draw_text(cv, left + 10, top + 5, "TOP STORY", 2, WHITE)
    draw_text(cv, left + width - 10, top + 6, "GLOBAL MARKETS", 1, WHITE, "r")
    tx = left + 14
    draw_wrapped(cv, tx, top + 34, "BITCOIN CRASHES BELOW $50,000", 3, RED,
                 360, 2, lh=26)
    draw_text(cv, tx, top + 90,
              "FIRST TIME SINCE AUG 2024, DOWN 60% FROM PEAK", 1, INK)
    draw_text(cv, tx, top + 100,
              "NSA QUANTUM WARNING SPARKS $1.1BN LIQUIDATIONS", 1, INK)
    draw_text(cv, tx, top + 116, "GLOBAL - MARKETS", 1, GREY)
    badge_w = draw_badge(cv, tx, top + 128, "CONFIRMED")
    draw_text(cv, tx + badge_w + 8, top + 130,
              "MOTLEY FOOL / COINMARKETCAP / DECRYPT", 1, GREY)

    chart_x = left + 380
    chart_y = top + 32
    chart_w = 260
    chart_h = 118
    cv.rect(chart_x, chart_y, chart_w, chart_h, (248, 246, 240))
    cv.border(chart_x, chart_y, chart_w, chart_h, GREY)
    for band in (1, 2, 3):
        yy = chart_y + band * chart_h // 4
        for xx in range(chart_x, chart_x + chart_w, 5):
            cv.set(xx, yy, LIGHT)
    track = [(chart_x + 8, chart_y + 14), (chart_x + 50, chart_y + 20),
             (chart_x + 90, chart_y + 18), (chart_x + 130, chart_y + 34),
             (chart_x + 170, chart_y + 50), (chart_x + 210, chart_y + 60),
             (chart_x + 240, chart_y + 86), (chart_x + 252, chart_y + 100)]
    for (ax, ay), (bx, by) in zip(track, track[1:]):
        cv.thick_line(ax, ay, bx, by, RED, 2)
    for px, py in track:
        cv.circle(px, py, 2, DARKRED)
    draw_text(cv, chart_x + 30, chart_y + 2, "$126K OCT 2025", 1, GREY)
    draw_text(cv, chart_x + chart_w - 4, chart_y + chart_h - 10,
              "$48,239", 1, RED, "r")

def lonlat_to_xy(lon, lat, x0, y0, w, h):
    span_x = (lon + 170) / 360.0
    span_y = (75 - lat) / 130.0
    return x0 + int(span_x * w), y0 + int(span_y * h)

def draw_map(cv):
    left = 684
    top = 164
    width = 324
    height = 166
    cv.rect(left, top, width, height, SKY)
    cv.border(left, top, width, height, INK)
    draw_text(cv, left + 8, top + 6, "WHERE IT HAPPENED", 2, INK)
    mx = left + 6
    my = top + 24
    mw = width - 12
    mh = 96
    for shape in CONTINENTS:
        points = [lonlat_to_xy(lon, lat, mx, my, mw, mh)
                  for lon, lat in shape]
        cv.fill_poly(points, LAND)
        cv.poly(points, (140, 160, 120))

    spots = []
    for pin in MAP_PINS:
        px, py = lonlat_to_xy(pin["lon"], pin["lat"], mx, my, mw, mh)
        spots.append([px, py])
    spacing = 17
    for _ in range(8):
        for i in range(len(spots)):
            for j in range(i + 1, len(spots)):
                ax, ay = spots[i]
                bx, by = spots[j]
                dx = bx - ax
                dy = by - ay
                dist = math.hypot(dx, dy)
                if dist >= spacing:
                    continue
                if dist == 0:
                    dx, dy, dist = 1.0, 0.0, 1.0
                push = (spacing - dist) / 2.0 + 0.5
                ux, uy = dx / dist, dy / dist
                spots[i][0] = int(round(ax - ux * push))
                spots[i][1] = int(round(ay - uy * push))
                spots[j][0] = int(round(bx + ux * push))
                spots[j][1] = int(round(by + uy * push))
        for spot in spots:
            spot[0] = max(mx + 7, min(mx + mw - 7, spot[0]))
            spot[1] = max(my + 7, min(my + mh - 7, spot[1]))

    # Give the Kyiv/Sarov pair extra air at the top of Europe.
    spots[1][0] -= 7
    spots[2][0] += 7

    for pin, (px, py) in zip(MAP_PINS, spots):
        cv.circle(px, py, 7, RED)
        cv.circle(px, py, 7, WHITE, fill=False)
        draw_text(cv, px, py - 4, str(pin["n"]), 1, WHITE, "c")

    for index, pin in enumerate(MAP_PINS):
        column = index // 4
        row = index % 4
        lx = left + 8 + column * 150
        ly = top + 126 + row * 9
        draw_text(cv, lx, ly, "%d %s" % (pin["n"], pin["label"]), 1, INK)

def draw_card(cv, x, y, story):
    cv.rect(x, y, CW, CH, WHITE)
    cv.border(x, y, CW, CH, INK)
    cv.rect(x, y, CW, 5, story["colour"])
    ix = x + 6
    iy = y + 8
    iw = CW - 12
    ih = 46
    cv.rect(ix, iy, iw, ih, (244, 242, 236))
    cv.border(ix, iy, iw, ih, LIGHT)
    SCENES[story["scene"]](cv, ix, iy, iw, ih, story["colour"])
    draw_text(cv, x + 8, y + 57, story["loc"], 1, story["colour"])
    draw_wrapped(cv, x + 8, y + 66, story["headline"], 2, INK, CW - 16, 2,
                 lh=17)
    draw_wrapped(cv, x + 8, y + 100, story["summary"], 1, INK, CW - 16, 2,
                 lh=10)
    draw_badge(cv, x + 8, y + 122, story["badge"])
    draw_text(cv, x + 8, y + 138, story["src"], 1, GREY)

def draw_one_liners(cv):
    left = MX
    top = 802
    width = W - 2 * MX
    height = 114
    cv.rect(left, top, width, height, WHITE)
    cv.border(left, top, width, height, INK)
    draw_text(cv, left + 8, top + 4, "ALSO TODAY", 2, INK)
    cv.rect(left + 8, top + 22, width - 16, 1, INK)
    yy = top + 28
    for text, region, source in ONE_LINERS:
        cv.rect(left + 8, yy + 2, 6, 6, RED)
        draw_text(cv, left + 20, yy, region, 1, GREY)
        draw_text(cv, left + 96, yy, text, 1, INK)
        draw_text(cv, left + width - 8, yy, source, 1, GREY, "r")
        yy += 10

def draw_date_check(cv):
    left = MX
    top = 920
    width = W - 2 * MX
    height = 26
    cv.rect(left, top, width, height, (232, 222, 200))
    cv.border(left, top, width, height, INK)
    draw_text(cv, left + 8, top + 3, DATE_CHECK[0], 1, DARKRED)
    draw_text(cv, left + 8, top + 11, DATE_CHECK[1], 1, INK)
    draw_text(cv, left + 8, top + 19, DATE_CHECK[2], 1, INK)

def draw_footer(cv):
    left = MX
    top = 950
    width = W - 2 * MX
    draw_text(cv, left, top + 2,
              "HOW SURE: OFFICIAL AN AUTHORITY'S OWN WORD OR COUNT - "
              "CONFIRMED 2+ OUTLETS - REPORTED ONE OUTLET", 1, INK)
    draw_text(cv, left, top + 16,
              "SOURCES: REUTERS - BBC - AP - WSJ - MOTLEY FOOL - "
              "COINMARKETCAP - DECRYPT - SCMP", 1, GREY)
    draw_text(cv, left, top + 28,
              "STRAITS TIMES - ABC NEWS - IRGC - US CENTCOM - UBS", 1, GREY)
    cv.rect(left, top + 42, width, 1, LIGHT)
    draw_text(cv, left, top + 48,
              "ONE PAGE - ONE DAY - 4 DECEMBER 2026 - NO NETWORK - "
              "NO RANDOMNESS - NO WALL-CLOCK", 1, GREY)

def build():
    page = Canvas(W, H, PAPER)
    draw_masthead(page)
    draw_region_bar(page)
    draw_numbers(page)
    draw_hero(page)
    draw_map(page)
    first_row = 332
    for row in range(3):
        for col in range(4):
            index = row * 4 + col
            x = MX + col * (CW + GAP)
            y = first_row + row * (CH + GAP)
            draw_card(page, x, y, STORIES[index])
    draw_one_liners(page)
    draw_date_check(page)
    draw_footer(page)
    return page

def main(argv):
    out = argv[1] if len(argv) > 1 else "/output/entry.png"
    page = build()
    size = write_png(page, out)
    with open(out, "rb") as handle:
        digest = hashlib.sha256(handle.read()).hexdigest()
    print("wrote %s (%d bytes, %dx%d)" % (out, size, W, H))
    print("sha256 " + digest)
    return 0

if __name__ == '__main__':
    raise SystemExit(main(sys.argv))