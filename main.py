#!/usr/bin/env python3
"""Draw a one-page picture of Saturday 5 December 2026 world news.

Standard library only. A small RGB canvas, thick-stroke vector lettering
defined below, simple shape illustrations, and a hand-written PNG encoder
(zlib + struct) make the output deterministic with no network or assets.
"""
import math
import os
import struct
import zlib

W = H = 1024
INK = (23, 32, 43)
PAPER = (247, 241, 227)
WHITE = (255, 253, 247)
NAVY = (18, 43, 72)
RED = (190, 48, 42)
AMBER = (232, 145, 32)
TEAL = (18, 120, 122)
GREEN = (43, 128, 74)
BLUE = (43, 96, 168)
PURPLE = (104, 72, 148)
GREY = (96, 104, 112)
PALE = (233, 224, 202)


class Canvas:
    def __init__(self, colour):
        self.px = bytearray(colour * (W * H))

    def set(self, x, y, colour):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        x0, y0 = max(0, int(x)), max(0, int(y))
        x1, y1 = min(W, int(x + w)), min(H, int(y + h))
        row = bytes(colour) * max(0, x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.px[i:i + len(row)] = row

    def frame(self, x, y, w, h, colour, t=3):
        self.rect(x, y, w, t, colour)
        self.rect(x, y + h - t, w, t, colour)
        self.rect(x, y, t, h, colour)
        self.rect(x + w - t, y, t, h, colour)

    def disc(self, cx, cy, r, colour):
        r = float(r)
        for yy in range(int(cy - r - 1), int(cy + r + 2)):
            for xx in range(int(cx - r - 1), int(cx + r + 2)):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, colour)

    def ring(self, cx, cy, r, colour, t=4):
        steps = max(24, int(r * 8))
        for k in range(steps + 1):
            a = 2 * math.pi * k / steps
            self.disc(cx + r * math.cos(a), cy + r * math.sin(a), t / 2, colour)

    def line(self, x0, y0, x1, y1, colour, t=4):
        dist = math.hypot(x1 - x0, y1 - y0)
        steps = max(1, int(dist * 2))
        for k in range(steps + 1):
            f = k / steps
            self.disc(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, t / 2, colour)

    def poly(self, pts, colour):
        ys = [p[1] for p in pts]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            hits = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if (y0 <= yy < y1) or (y1 <= yy < y0):
                    hits.append(x0 + (yy - y0) * (x1 - x0) / (y1 - y0))
            hits.sort()
            for a, b in zip(hits[::2], hits[1::2]):
                self.rect(int(a), yy, int(b - a) + 1, 1, colour)

    def path(self, pts, colour, t=4, close=False):
        seq = list(pts) + ([pts[0]] if close else [])
        for (x0, y0), (x1, y1) in zip(seq, seq[1:]):
            self.line(x0, y0, x1, y1, colour, t)


# Stroke glyphs on a 4-by-6 grid (x right, y down), drawn with round joints.
GLYPHS = {
    "A": [[(0, 6), (2, 0), (4, 6)], [(0.9, 4), (3.1, 4)]],
    "B": [[(0, 0), (0, 6)], [(0, 0), (2.8, 0), (4, 1.4), (2.8, 3), (0, 3)],
          [(2.8, 3), (4, 4.5), (2.8, 6), (0, 6)]],
    "C": [[(4, 1.2), (2.6, 0), (1.2, 0), (0, 1.8), (0, 4.2), (1.2, 6), (2.6, 6), (4, 4.8)]],
    "D": [[(0, 0), (0, 6)], [(0, 0), (2.4, 0), (4, 1.8), (4, 4.2), (2.4, 6), (0, 6)]],
    "E": [[(4, 0), (0, 0), (0, 6), (4, 6)], [(0, 3), (3.2, 3)]],
    "F": [[(4, 0), (0, 0), (0, 6)], [(0, 3), (3.2, 3)]],
    "G": [[(4, 1.2), (2.6, 0), (1.2, 0), (0, 1.8), (0, 4.2), (1.2, 6), (3, 6),
           (4, 4.8), (4, 3.4), (2.4, 3.4)]],
    "H": [[(0, 0), (0, 6)], [(4, 0), (4, 6)], [(0, 3), (4, 3)]],
    "I": [[(1, 0), (3, 0)], [(2, 0), (2, 6)], [(1, 6), (3, 6)]],
    "J": [[(4, 0), (4, 4.8), (3, 6), (1, 6), (0, 4.8)]],
    "K": [[(0, 0), (0, 6)], [(4, 0), (0.2, 3.4)], [(1.4, 2.4), (4, 6)]],
    "L": [[(0, 0), (0, 6), (4, 6)]],
    "M": [[(0, 6), (0, 0), (2, 3), (4, 0), (4, 6)]],
    "N": [[(0, 6), (0, 0), (4, 6), (4, 0)]],
    "O": [[(1.2, 0), (2.8, 0), (4, 1.6), (4, 4.4), (2.8, 6), (1.2, 6),
           (0, 4.4), (0, 1.6), (1.2, 0)]],
    "P": [[(0, 6), (0, 0), (2.8, 0), (4, 1.4), (2.8, 3), (0, 3)]],
    "Q": [[(1.2, 0), (2.8, 0), (4, 1.6), (4, 4.4), (2.8, 6), (1.2, 6),
           (0, 4.4), (0, 1.6), (1.2, 0)], [(2.4, 4), (4, 6)]],
    "R": [[(0, 6), (0, 0), (2.8, 0), (4, 1.4), (2.8, 3), (0, 3)], [(2, 3), (4, 6)]],
    "S": [[(4, 1.2), (2.6, 0), (1.2, 0), (0, 1.4), (0.8, 2.8), (3.2, 3.4),
           (4, 4.6), (2.8, 6), (1.2, 6), (0, 4.8)]],
    "T": [[(0, 0), (4, 0)], [(2, 0), (2, 6)]],
    "U": [[(0, 0), (0, 4.6), (1.2, 6), (2.8, 6), (4, 4.6), (4, 0)]],
    "V": [[(0, 0), (2, 6), (4, 0)]],
    "W": [[(0, 0), (0.9, 6), (2, 2.6), (3.1, 6), (4, 0)]],
    "X": [[(0, 0), (4, 6)], [(4, 0), (0, 6)]],
    "Y": [[(0, 0), (2, 3), (4, 0)], [(2, 3), (2, 6)]],
    "Z": [[(0, 0), (4, 0), (0, 6), (4, 6)]],
    "0": [[(1.4, 0), (2.6, 0), (3.8, 1.6), (3.8, 4.4), (2.6, 6), (1.4, 6),
           (0.2, 4.4), (0.2, 1.6), (1.4, 0)]],
    "1": [[(1, 1.2), (2.6, 0), (2.6, 6)], [(1, 6), (4, 6)]],
    "2": [[(0, 1.6), (1.2, 0), (2.8, 0), (4, 1.6), (0, 6), (4, 6)]],
    "3": [[(0, 1.2), (1.2, 0), (2.8, 0), (4, 1.5), (2.4, 3), (4, 4.5),
           (2.8, 6), (1.2, 6), (0, 4.8)]],
    "4": [[(3, 6), (3, 0), (0, 4), (4, 4)]],
    "5": [[(4, 0), (0, 0), (0, 2.8), (2.8, 2.8), (4, 4.2), (2.8, 6),
           (1.2, 6), (0, 4.8)]],
    "6": [[(4, 1.2), (2.2, 0), (0.4, 2.4), (0, 4.6), (1.2, 6), (2.8, 6),
           (4, 4.6), (2.8, 3.2), (0.2, 3.6)]],
    "7": [[(0, 0), (4, 0), (1.6, 6)]],
    "8": [[(1.2, 0), (2.8, 0), (4, 1.4), (2.6, 3), (1.4, 3), (0, 1.4), (1.2, 0)],
          [(1.4, 3), (2.6, 3), (4, 4.6), (2.8, 6), (1.2, 6), (0, 4.6), (1.4, 3)]],
    "9": [[(0, 4.8), (1.8, 6), (3.6, 3.6), (4, 1.4), (2.8, 0), (1.2, 0),
           (0, 1.4), (1.2, 2.8), (3.8, 2.4)]],
    " ": [], ".": [[(2, 5.4), (2, 6)]], ",": [[(2.4, 5), (1.8, 6.2)]],
    ":": [[(2, 1.2), (2, 1.8)], [(2, 4.4), (2, 5)]],
    "-": [[(0.4, 3), (3.6, 3)]], "'": [[(2, 0), (2, 1.4)]],
    "/": [[(4, 0), (0, 6)]], "+": [[(2, 1), (2, 5)], [(0, 3), (4, 3)]],
    "!": [[(2, 0), (2, 4.2)], [(2, 5.4), (2, 6)]],
}


def text_width(s, size):
    return len(s) * size * 0.84 if s else 0


def draw_text(cv, s, x, y, size, colour, bold=0.16, align="left"):
    """y is the top of the cap height; size is cap height in pixels."""
    s = s.upper()
    if align == "center":
        x -= text_width(s, size) / 2
    elif align == "right":
        x -= text_width(s, size)
    u = size / 6.0
    thick = max(2.0, size * bold)
    for ch in s:
        for stroke in GLYPHS.get(ch, []):
            pts = [(x + gx * u, y + gy * u) for gx, gy in stroke]
            cv.path(pts, colour, thick)
        x += size * 0.84
    return x


def lines(cv, rows, x, y, size, colour, gap=1.28, bold=0.17):
    for row in rows:
        draw_text(cv, row, x, y, size, colour, bold)
        y += size * gap
    return y


def kicker(cv, label, x, y, colour):
    cv.rect(x, y, 14, 14, colour)
    draw_text(cv, label, x + 24, y - 2, 19, colour, 0.18)


def icon_tree(cv, cx, cy):
    cv.rect(cx - 7, cy + 52, 14, 30, (110, 72, 42))
    for i, (half, top) in enumerate([(58, 18), (46, -22), (33, -58)]):
        cv.poly([(cx - half, cy + top + 52), (cx + half, cy + top + 52),
                 (cx, cy + top)], GREEN if i % 2 == 0 else (35, 105, 62))
    for dx, dy, c in [(-30, 34, RED), (24, 22, AMBER), (-14, -8, AMBER),
                      (18, -28, RED), (0, -66, AMBER)]:
        cv.disc(cx + dx, cy + dy, 7, c)
    # small drone, upper right of the tree
    dx, dy = cx + 92, cy - 62
    cv.rect(dx - 18, dy - 7, 36, 14, INK)
    for ox, oy in [(-26, -16), (26, -16), (-26, 16), (26, 16)]:
        cv.line(dx, dy, dx + ox, dy + oy, INK, 5)
        cv.ring(dx + ox, dy + oy, 11, GREY, 4)
    cv.disc(dx, dy, 6, RED)


def icon_mine(cv, cx, cy):
    cv.poly([(cx - 74, cy + 58), (cx - 18, cy - 42), (cx + 26, cy + 8),
             (cx + 52, cy - 30), (cx + 78, cy + 58)], (139, 104, 72))
    cv.poly([(cx - 30, cy + 58), (cx - 30, cy + 6), (cx, cy - 18),
             (cx + 30, cy + 6), (cx + 30, cy + 58)], (52, 42, 36))
    cv.disc(cx, cy + 24, 13, AMBER)
    cv.line(cx - 62, cy - 52, cx - 18, cy - 10, INK, 7)
    cv.path([(cx - 78, cy - 38), (cx - 58, cy - 62), (cx - 34, cy - 58)], GREY, 7)


def icon_tunnel(cv, cx, cy):
    cv.rect(cx - 78, cy - 52, 156, 112, (112, 116, 120))
    arch = [(cx - 52, cy + 60), (cx - 52, cy - 8)]
    for k in range(13):
        a = math.pi - math.pi * k / 12
        arch.append((cx + 52 * math.cos(a), cy - 8 - 42 * math.sin(a)))
    arch.append((cx + 52, cy + 60))
    cv.poly(arch, (38, 36, 38))
    for dx, s, c in [(-24, 34, RED), (0, 48, AMBER), (24, 30, RED)]:
        cv.poly([(cx + dx - 15, cy + 58), (cx + dx, cy + 58 - s),
                 (cx + dx + 15, cy + 58)], c)
    cv.rect(cx - 70, cy + 58, 140, 7, INK)


def icon_columns(cv, cx, cy):
    cv.poly([(cx - 64, cy - 34), (cx + 64, cy - 34), (cx, cy - 72)], NAVY)
    cv.rect(cx - 64, cy - 30, 128, 10, NAVY)
    for dx in (-46, -16, 16, 46):
        cv.rect(cx + dx - 7, cy - 14, 14, 62, BLUE)
    cv.rect(cx - 64, cy + 50, 128, 12, NAVY)
    # five-point star in the pediment
    pts = []
    for k in range(10):
        r = 17 if k % 2 == 0 else 7
        a = -math.pi / 2 + k * math.pi / 5
        pts.append((cx + r * math.cos(a), cy - 48 + r * math.sin(a)))
    cv.poly(pts, WHITE)


def icon_ballot(cv, cx, cy):
    cv.rect(cx - 62, cy - 6, 124, 72, TEAL)
    cv.rect(cx - 62, cy - 6, 124, 14, (12, 88, 92))
    cv.rect(cx - 34, cy - 58, 68, 54, WHITE)
    cv.frame(cx - 34, cy - 58, 68, 54, INK, 4)
    cv.path([(cx - 18, cy - 30), (cx - 4, cy - 16), (cx + 20, cy - 46)], GREEN, 8)
    for dx in (-38, 0, 38):
        cv.disc(cx + dx, cy + 34, 12, AMBER)
        cv.ring(cx + dx, cy + 34, 12, INK, 3)


def icon_ball(cv, cx, cy):
    cv.disc(cx, cy, 58, WHITE)
    cv.ring(cx, cy, 58, INK, 5)
    pts = []
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        pts.append((cx + 24 * math.cos(a), cy + 24 * math.sin(a)))
    cv.poly(pts, INK)
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        cv.line(cx + 24 * math.cos(a), cy + 24 * math.sin(a),
                cx + 56 * math.cos(a), cy + 56 * math.sin(a), INK, 4)


def card(cv, x, y, w, h, accent):
    cv.rect(x + 6, y + 7, w, h, PALE)
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, 8, accent)
    cv.frame(x, y, w, h, INK, 3)


def story_card(cv, x, y, accent, label, headline, sub, icon):
    card(cv, x, y, 472, 196, accent)
    kicker(cv, label, x + 24, y + 20, accent)
    lines(cv, headline, x + 24, y + 52, 24.5, INK, 1.3, 0.18)
    lines(cv, sub, x + 24, y + 134, 16, GREY, 1.35, 0.15)
    icon(cv, x + 392, y + 104)


def compose():
    cv = Canvas(PAPER)
    # Masthead: the day itself, impossible to miss.
    cv.rect(0, 0, W, 134, NAVY)
    cv.rect(0, 134, W, 8, RED)
    draw_text(cv, "THE WORLD IN ONE DAY", W // 2, 16, 27, AMBER, 0.17, "center")
    draw_text(cv, "SATURDAY 5 DECEMBER 2026", W // 2, 56, 45, WHITE, 0.18, "center")

    # Lead story, full width.
    card(cv, 32, 158, 960, 212, RED)
    kicker(cv, "UKRAINE - WAR", 58, 178, RED)
    lines(cv, ["DRONE HITS CROWD BY", "CHRISTMAS TREE"], 58, 206, 42, INK, 1.22, 0.18)
    draw_text(cv, "ZAPORIZHZHIA: 5 HURT, INCL. 2 CHILDREN", 58, 312, 20, RED, 0.16)
    draw_text(cv, "RUSSIAN STRIKES KILL 8, WOUND 59 IN A DAY", 58, 340, 18, GREY, 0.15)
    icon_tree(cv, 838, 258)

    # Four stories, two by two: Asia, Asia, Americas, Africa.
    story_card(cv, 32, 386, AMBER, "PAKISTAN",
               ["MINE SIEGE", "ENDS IN BLOOD"],
               ["REKO DIQ: 8 HOSTAGES", "KILLED, 1,000+ FREED"], icon_mine)
    story_card(cv, 520, 386, RED, "CHINA",
               ["TUNNEL FIRE", "KILLS 26"],
               ["FUJIAN: BUS TRAPPED", "BEHIND BURNING TRUCK"], icon_tunnel)
    story_card(cv, 32, 598, BLUE, "UNITED STATES",
               ["HASAN EXECUTED", "BY FIRING SQUAD"],
               ["FORT HOOD: FIRST US", "EXECUTION SINCE 1961"], icon_columns)
    story_card(cv, 520, 598, TEAL, "GAMBIA - ELECTION",
               ["GAMBIA VOTES", "FOR PRESIDENT"],
               ["BARROW SEEKS 3RD TERM", "FIRST WOMAN RUNS TOO"], icon_ballot)

    # Sport strip.
    cv.rect(32, 810, 960, 128, NAVY)
    cv.rect(32, 810, 960, 8, GREEN)
    icon_ball(cv, 112, 878)
    kicker(cv, "SPORT - ENGLAND", 196, 830, AMBER)
    draw_text(cv, "CHELSEA 3-0 LIVERPOOL", 196, 856, 37, WHITE, 0.18)
    draw_text(cv, "MAN UTD 3-1 COVENTRY AFTER PROTEST DELAY", 196, 906, 18,
              (196, 214, 232), 0.15)

    cv.rect(32, 954, 960, 3, RED)
    draw_text(cv, "SATURDAY 5 DECEMBER 2026 - SIX STORIES, ONE DAY",
              W // 2, 968, 19, GREY, 0.15, "center")
    return cv


def png_bytes(cv):
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw += cv.px[yy * stride:(yy + 1) * stride]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    out_dir = (os.environ.get("OUTPUT_DIR")
               or os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(png_bytes(compose()))


if __name__ == "__main__":
    main()
