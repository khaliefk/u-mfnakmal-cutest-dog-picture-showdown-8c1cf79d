#!/usr/bin/env python3
"""Cutest Dog Picture Showdown - entry program.

Draws one cute golden retriever puppy portrait with a daisy flower
crown, using only the Python standard library. No network, no files
read, no randomness that changes between runs (fixed seed).

Writes /output/entry.png (the path the grader checks) and also a copy
named entry.png next to this script, so the repository itself holds the
picture it generates.
"""

import math
import os
import random
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- canvas

buf = bytearray(W * H * 3)


def _row(y):
    return y * W * 3


def px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = _row(y) + x * 3
        buf[i], buf[i + 1], buf[i + 2] = color


def hspan(y, x0, x1, color):
    """Fill a horizontal run of pixels on row y."""
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = _row(y) + x0 * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def blend_hspan(y, x0, x1, color, alpha):
    """Fill a run, blending over what is already there."""
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    for x in range(x0, x1 + 1):
        i = _row(y) + x * 3
        buf[i] = int(buf[i] * (1 - alpha) + color[0] * alpha)
        buf[i + 1] = int(buf[i + 1] * (1 - alpha) + color[1] * alpha)
        buf[i + 2] = int(buf[i + 2] * (1 - alpha) + color[2] * alpha)


def circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        hspan(cy + dy, cx - dx, cx + dx, color)


def blend_circle(cx, cy, r, color, alpha):
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        blend_hspan(cy + dy, cx - dx, cx + dx, color, alpha)


def ellipse(cx, cy, rx, ry, color):
    for dy in range(-ry, ry + 1):
        t = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * math.sqrt(max(0.0, t)))
        hspan(cy + dy, cx - dx, cx + dx, color)


def blend_ellipse(cx, cy, rx, ry, color, alpha):
    for dy in range(-ry, ry + 1):
        t = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * math.sqrt(max(0.0, t)))
        blend_hspan(cy + dy, cx - dx, cx + dx, color, alpha)


def poly(points, color):
    """Scanline fill of a simple polygon."""
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H - 1, max(ys)) + 1):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                t = (y - y1) / float(y2 - y1)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            hspan(y, int(xs[i]), int(xs[i + 1]), color)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ---------------------------------------------------------------- palette

SKY_TOP = (146, 205, 240)
SKY_MID = (205, 235, 250)
HORIZON = (255, 243, 214)
SUN = (255, 214, 90)
SUN_HALO = (255, 232, 150)
CLOUD = (255, 255, 255)
GRASS = (124, 200, 110)
GRASS_DARK = (88, 175, 88)
GRASS_LIGHT = (150, 218, 130)
FUR = (240, 190, 95)
FUR_LIGHT = (250, 210, 130)
FUR_DARK = (205, 140, 58)
EAR = (190, 125, 50)
EAR_INNER = (160, 100, 45)
CREAM = (252, 236, 205)
MUZZLE = (250, 228, 185)
NOSE = (45, 30, 25)
EYE = (58, 36, 22)
TONGUE = (244, 130, 150)
TONGUE_DARK = (228, 100, 125)
BLUSH = (245, 170, 160)
PETAL = (255, 255, 255)
DAISY_Y = (255, 205, 60)
LEAF = (90, 170, 90)


def draw_background():
    for y in range(H):
        if y < 620:
            t = y / 620.0
            c = lerp(SKY_TOP, HORIZON, t * t * 0.6 + t * 0.4) if y < 420 else lerp(SKY_MID, HORIZON, (y - 420) / 200.0)
            hspan(y, 0, W - 1, c)
        else:
            t = (y - 620) / 404.0
            hspan(y, 0, W - 1, lerp(GRASS_LIGHT, GRASS_DARK, t))
    # sun with halo
    blend_circle(830, 140, 150, SUN_HALO, 0.35)
    blend_circle(830, 140, 115, SUN_HALO, 0.45)
    circle(830, 140, 82, SUN)
    circle(830, 140, 70, (255, 222, 110))
    # clouds
    for cx, cy, s in [(180, 130, 1.0), (330, 200, 0.7), (700, 90, 0.8), (120, 330, 0.6)]:
        ellipse(int(cx), int(cy), int(110 * s), int(34 * s), CLOUD)
        ellipse(int(cx - 55 * s), int(cy + 12 * s), int(70 * s), int(26 * s), CLOUD)
        ellipse(int(cx + 60 * s), int(cy + 14 * s), int(75 * s), int(26 * s), CLOUD)
    # grass hill curve
    for y in range(620, H):
        pass
    # rolling hill: darker green mound at the bottom
    ellipse(512, 1080, 760, 260, GRASS)
    ellipse(512, 1100, 560, 200, GRASS_DARK)


def draw_grass_details(rng):
    # grass blades
    for _ in range(260):
        x = rng.randint(0, W - 1)
        y = rng.randint(760, H - 1)
        hgt = rng.randint(10, 26)
        col = rng.choice([GRASS_LIGHT, GRASS, (70, 150, 70)])
        poly([(x, y), (x + 3, y), (x + 1, y - hgt)], col)
    # little daisies on the grass
    for cx, cy, s in [(120, 880, 1.0), (905, 900, 0.9), (210, 960, 1.1),
                      (830, 970, 1.0), (60, 790, 0.8), (950, 800, 0.8),
                      (340, 990, 0.9), (680, 985, 0.9)]:
        for ang in range(0, 360, 60):
            a = math.radians(ang)
            circle(int(cx + 13 * s * math.cos(a)), int(cy + 13 * s * math.sin(a)),
                   int(8 * s), PETAL)
        circle(cx, cy, int(8 * s), DAISY_Y)


def draw_puppy(rng):
    # shoulders / body, tucked up under the chin so head and body join
    ellipse(512, 880, 330, 230, FUR)
    ellipse(512, 860, 300, 195, FUR_LIGHT)
    # floppy ears behind the head
    ellipse(238, 470, 95, 190, EAR)
    ellipse(786, 470, 95, 190, EAR)
    ellipse(258, 480, 55, 140, EAR_INNER)
    ellipse(766, 480, 55, 140, EAR_INNER)
    # head
    circle(512, 470, 300, FUR)
    # soft shading at the head edges
    blend_circle(512, 470, 300, FUR_DARK, 0.0)
    ellipse(512, 560, 265, 210, FUR_LIGHT)
    # muzzle
    ellipse(512, 620, 190, 130, MUZZLE)
    ellipse(512, 600, 150, 95, CREAM)
    # nose
    poly([(452, 545), (572, 545), (545, 600), (512, 612), (479, 600)], NOSE)
    ellipse(512, 565, 58, 26, NOSE)
    circle(490, 556, 10, (120, 110, 110))
    # tongue
    ellipse(512, 700, 62, 78, TONGUE)
    ellipse(512, 668, 58, 40, TONGUE)
    ellipse(512, 716, 30, 34, TONGUE_DARK)
    # eyes: big, round, glossy
    for ex in (392, 632):
        circle(ex, 430, 62, (255, 255, 255))
        circle(ex, 432, 54, EYE)
        circle(ex - 4, 426, 48, (40, 24, 16))
        circle(ex - 18, 408, 16, (255, 255, 255))
        circle(ex + 16, 448, 8, (255, 255, 255))
    # eyebrows
    ellipse(392, 348, 52, 14, FUR_LIGHT)
    ellipse(632, 348, 52, 14, FUR_LIGHT)
    # blush cheeks
    blend_ellipse(330, 560, 52, 30, BLUSH, 0.55)
    blend_ellipse(694, 560, 52, 30, BLUSH, 0.55)
    # fur speckles for texture
    for _ in range(500):
        ang = rng.uniform(0, 2 * math.pi)
        r = rng.uniform(180, 292)
        x = int(512 + r * math.cos(ang))
        y = int(470 + r * math.sin(ang) * 0.95)
        px(x, y, FUR_DARK if rng.random() < 0.5 else FUR_LIGHT)
    # paws at the bottom
    ellipse(380, 990, 110, 70, CREAM)
    ellipse(644, 990, 110, 70, CREAM)
    for dx in (-40, 0, 40):
        for cx in (380 + dx, 644 + dx):
            for yy in range(955, 1005):
                px(cx, yy, (200, 170, 130))


def draw_daisy(cx, cy, s, tilt=0.0):
    for k in range(6):
        a = math.radians(k * 60 + tilt)
        circle(int(cx + 16 * s * math.cos(a)), int(cy + 16 * s * math.sin(a)),
               int(11 * s), PETAL)
    circle(cx, cy, int(10 * s), DAISY_Y)
    circle(cx - 3, cy - 3, int(4 * s), (255, 225, 120))


def draw_crown():
    # leaves first, then daisies along the forehead arc
    for cx, cy, ang in [(330, 235, -35), (512, 190, 0), (694, 235, 35)]:
        poly([(cx, cy), (cx + 26, cy - 18), (cx + 44, cy + 6)], LEAF)
    for cx, cy, s in [(330, 225, 1.05), (420, 195, 1.15), (512, 185, 1.2),
                      (604, 195, 1.15), (694, 225, 1.05)]:
        draw_daisy(cx, cy, s)


def draw():
    rng = random.Random(20261201)
    draw_background()
    draw_grass_details(rng)
    draw_puppy(rng)
    draw_crown()


# ---------------------------------------------------------------- png out

def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[_row(y):_row(y) + W * 3]
    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def main():
    draw()
    data = png_bytes()
    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    targets = [out_path]
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    if os.path.abspath(out_path) != os.path.abspath(here):
        targets.append(here)
    for path in targets:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            print("wrote %s (%d bytes)" % (path, len(data)))
        except OSError as exc:
            print("could not write %s: %s" % (path, exc), file=sys.stderr)
    print("size: %d bytes, %dx%d" % (len(data), W, H))


if __name__ == "__main__":
    main()
