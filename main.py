#!/usr/bin/env python3
"""Cutest Dog Picture Showdown - golden retriever puppy portrait.

Everything is drawn from scratch with the Python standard library
only. Deterministic (one fixed seed), no files read, no network.
Writes entry.png (1024x1024) next to this script and to
/output/entry.png when that path is writable.
"""

import math
import os
import random
import struct
import sys
import zlib

SIZE = 1024
RNG = random.Random(777001)


class Img:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.buf = bytearray(w * h * 3)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = c

    def get(self, x, y):
        i = (y * self.w + x) * 3
        return self.buf[i], self.buf[i + 1], self.buf[i + 2]

    def hline(self, y, x0, x1, c, alpha=1.0):
        if y < 0 or y >= self.h:
            return
        x0, x1 = max(0, x0), min(self.w - 1, x1)
        if x1 < x0:
            return
        if alpha >= 1.0:
            i = (y * self.w + x0) * 3
            self.buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)
        else:
            for x in range(x0, x1 + 1):
                i = (y * self.w + x) * 3
                for k in range(3):
                    self.buf[i + k] = int(self.buf[i + k] * (1 - alpha) + c[k] * alpha)

    def disc(self, cx, cy, r, c, alpha=1.0):
        for dy in range(-r, r + 1):
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            self.hline(cy + dy, cx - dx, cx + dx, c, alpha)

    def ell(self, cx, cy, rx, ry, c, alpha=1.0):
        for dy in range(-ry, ry + 1):
            t = 1.0 - (dy * dy) / float(ry * ry)
            dx = int(rx * math.sqrt(max(0.0, t)))
            self.hline(cy + dy, cx - dx, cx + dx, c, alpha)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h - 1, max(ys)) + 1):
            xs = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(x1 + (y - y1) / float(y2 - y1) * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.hline(y, int(xs[i]), int(xs[i + 1]), c)

    def stroke(self, x0, y0, x1, y1, w, c, alpha=1.0):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1) + 1
        for s in range(steps + 1):
            t = s / steps
            self.disc(int(x0 + (x1 - x0) * t), int(y0 + (y1 - y0) * t),
                      max(1, w // 2), c, alpha)

    def soft_disc(self, cx, cy, r, c, alpha):
        # layered translucent discs: soft edge, no hard ring
        for rr, a in ((r, alpha * 0.35), (int(r * 0.8), alpha * 0.4),
                      (int(r * 0.6), alpha * 0.45)):
            self.disc(cx, cy, rr, c, a)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# palette
SKY_A = (140, 202, 238)
SKY_B = (214, 238, 250)
HORIZ = (255, 244, 216)
SUN_Y = (255, 210, 80)
SUN_CORE = (255, 226, 120)
CLOUD = (255, 255, 255)
MEADOW = (118, 196, 106)
MEADOW_D = (84, 170, 86)
MEADOW_L = (152, 218, 132)
COAT = (238, 188, 96)
COAT_HI = (252, 214, 138)
COAT_LO = (196, 132, 52)
COAT_DK = (168, 108, 40)
EAR_C = (186, 122, 48)
EAR_DK = (146, 88, 34)
EAR_IN = (128, 74, 30)
CREAM = (253, 238, 206)
SNOUT = (250, 229, 188)
NOSE_C = (38, 26, 22)
EYE_C = (52, 32, 20)
TONGUE = (246, 132, 152)
TONGUE_D = (224, 96, 122)
BLUSH = (246, 172, 158)
PETAL = (255, 255, 255)
DAISY_C = (255, 206, 62)
LEAF_C = (88, 168, 88)

IMG = Img(SIZE, SIZE)


def sky_and_meadow():
    for y in range(640):
        if y < 430:
            t = y / 430.0
            col = mix(SKY_A, SKY_B, t)
        else:
            col = mix(SKY_B, HORIZ, (y - 430) / 210.0)
        IMG.hline(y, 0, SIZE - 1, col)
    for y in range(640, SIZE):
        IMG.hline(y, 0, SIZE - 1, mix(MEADOW_L, MEADOW_D, (y - 640) / 384.0))
    # small sun, top right, soft halo only (no pale giant ring)
    IMG.soft_disc(868, 102, 78, (255, 230, 140), 0.30)
    IMG.disc(868, 102, 48, SUN_Y)
    IMG.disc(868, 102, 38, SUN_CORE)
    # clouds kept clear of the crown and the head: left sky only,
    # plus one high cloud well above the sun
    for cx, cy, s in ((150, 108, 0.95), (96, 296, 0.62), (690, 64, 0.72)):
        IMG.ell(cx, cy, int(104 * s), int(30 * s), CLOUD)
        IMG.ell(int(cx - 52 * s), int(cy + 12 * s), int(64 * s), int(22 * s), CLOUD)
        IMG.ell(int(cx + 56 * s), int(cy + 13 * s), int(68 * s), int(22 * s), CLOUD)
    # rolling hill at the bottom
    IMG.ell(512, 1095, 780, 250, MEADOW)
    IMG.ell(512, 1115, 560, 195, MEADOW_D)


def meadow_bits():
    for _ in range(240):
        x = RNG.randint(0, SIZE - 1)
        y = RNG.randint(770, SIZE - 1)
        hgt = RNG.randint(10, 24)
        col = RNG.choice([MEADOW_L, MEADOW, (70, 150, 70)])
        IMG.poly([(x, y), (x + 3, y), (x + 1, y - hgt)], col)
    for cx, cy, s in ((118, 884, 1.0), (908, 902, 0.9), (208, 962, 1.05),
                      (836, 972, 1.0), (58, 792, 0.8), (952, 802, 0.8),
                      (338, 992, 0.9), (682, 988, 0.9)):
        for k in range(6):
            a = math.radians(k * 60)
            IMG.disc(int(cx + 13 * s * math.cos(a)), int(cy + 13 * s * math.sin(a)),
                     int(8 * s), PETAL)
        IMG.disc(cx, cy, int(8 * s), DAISY_C)


def fur_strokes(cx, cy, rx, ry, n, shades):
    """Short curved-ish strokes following the outward direction,
    so the coat reads as fur instead of a flat fill."""
    for _ in range(n):
        ang = RNG.uniform(0, 2 * math.pi)
        rr = math.sqrt(RNG.random())
        x = cx + int(rx * rr * math.cos(ang))
        y = cy + int(ry * rr * math.sin(ang))
        ln = RNG.randint(5, 11)
        # stroke runs outward from the centre, slightly fanned
        da = ang + RNG.uniform(-0.35, 0.35)
        x1 = int(x + ln * math.cos(da))
        y1 = int(y + ln * math.sin(da) * 0.9)
        IMG.stroke(x, y, x1, y1, RNG.choice((1, 2, 2)), RNG.choice(shades), 0.55)


def shade_head():
    # layered shading: bright wash top-left, warm shadow low-right
    # and a darker rim where the head meets the sky
    IMG.ell(430, 380, 190, 150, COAT_HI, 0.28)
    IMG.ell(620, 600, 200, 150, COAT_LO, 0.22)
    IMG.ell(300, 520, 90, 170, COAT_LO, 0.20)
    IMG.ell(724, 520, 90, 170, COAT_LO, 0.20)
    IMG.ell(512, 700, 220, 90, COAT_LO, 0.18)
    IMG.ell(512, 300, 200, 90, COAT_HI, 0.25)


def ears():
    for ex, sgn in ((238, 1), (786, -1)):
        IMG.ell(ex, 470, 96, 192, EAR_C)
        # rim light on the outer edge, shadow where ear meets head
        IMG.ell(ex - 58 * sgn, 430, 34, 130, COAT_HI, 0.30)
        IMG.ell(ex + 52 * sgn, 520, 42, 140, EAR_DK, 0.30)
        # inner ear: dark pocket on the OUTER (visible) side of the
        # ear, so the head drawn later does not cover it
        IMG.ell(ex - 56 * sgn, 480, 34, 132, EAR_IN)
        IMG.ell(ex - 56 * sgn, 470, 22, 96, (110, 62, 26), 0.55)
        IMG.ell(ex - 56 * sgn, 430, 17, 56, (150, 96, 40), 0.5)
        fur_strokes(ex - 56 * sgn, 480, 30, 124, 70,
                    [EAR_DK, EAR_IN, (170, 108, 44)])
        # ear-tip highlight
        IMG.ell(ex, 300, 44, 34, COAT_HI, 0.35)


def puppy():
    # body, tucked under the chin
    IMG.ell(512, 890, 332, 232, COAT)
    IMG.ell(512, 872, 300, 196, COAT_HI, 0.55)
    IMG.ell(512, 960, 260, 130, COAT_LO, 0.22)
    fur_strokes(512, 890, 300, 200, 180, [COAT_HI, COAT_LO, COAT])
    # chest tuft: pale fluffy wedge between the paws
    IMG.ell(512, 838, 130, 74, CREAM, 0.9)
    fur_strokes(512, 838, 120, 66, 40, [CREAM, COAT_HI, (240, 210, 150)])

    ears()

    # head with layered shading, then fur texture on top
    IMG.disc(512, 470, 300, COAT)
    shade_head()
    fur_strokes(512, 470, 285, 280, 380, [COAT_HI, COAT_LO, COAT])
    # forehead tuft between the eyes
    fur_strokes(512, 330, 90, 46, 50, [COAT_HI, COAT_LO])

    # snout: pale muzzle with its own soft shadow under the nose
    IMG.ell(512, 622, 192, 132, SNOUT)
    IMG.ell(512, 602, 152, 96, CREAM)
    IMG.ell(512, 690, 130, 52, (238, 205, 150), 0.5)

    # eyes: big, round, glossy
    for ex in (392, 632):
        IMG.disc(ex, 430, 62, (255, 255, 255))
        IMG.disc(ex, 432, 54, EYE_C)
        IMG.disc(ex - 4, 426, 47, (38, 22, 14))
        IMG.disc(ex - 18, 408, 16, (255, 255, 255))
        IMG.disc(ex + 16, 448, 8, (255, 255, 255))
        IMG.ell(ex, 352, 54, 15, COAT_HI)  # brow highlight
    # blush
    IMG.ell(330, 560, 52, 30, BLUSH, 0.55)
    IMG.ell(694, 560, 52, 30, BLUSH, 0.55)

    # nose: rounded, not angular. A wide rounded shape built from
    # overlapping discs, glossy highlight, two nostrils, and a
    # philtrum line joining it to the open mouth below.
    IMG.disc(512, 556, 52, NOSE_C)
    IMG.ell(512, 566, 64, 36, NOSE_C)
    IMG.ell(512, 578, 48, 26, (52, 36, 30))
    IMG.ell(488, 548, 20, 11, (150, 140, 135), 0.85)  # shine
    IMG.ell(466, 566, 12, 7, (20, 14, 12))            # nostrils
    IMG.ell(558, 566, 12, 7, (20, 14, 12))
    IMG.stroke(512, 596, 512, 626, 5, NOSE_C)         # philtrum

    # open mouth: dark interior, tongue growing out of it, so the
    # tongue reads as part of the mouth, not a stuck-on oval
    IMG.ell(512, 664, 82, 58, (74, 32, 30))
    IMG.ell(512, 652, 66, 38, (58, 24, 24))
    IMG.ell(512, 688, 56, 50, TONGUE)
    IMG.ell(512, 668, 50, 34, (250, 152, 168))
    IMG.ell(512, 700, 26, 30, TONGUE_D)
    IMG.stroke(512, 664, 512, 726, 3, TONGUE_D)       # tongue groove
    IMG.ell(500, 672, 12, 7, (255, 190, 200), 0.8)   # tongue shine
    # mouth corners curve up into a smile
    IMG.stroke(434, 650, 452, 668, 4, (74, 32, 30))
    IMG.stroke(590, 650, 572, 668, 4, (74, 32, 30))

    # paws: fully inside the frame (bottom edge at y=988),
    # with clear, thick toe lines
    for pcx in (380, 644):
        IMG.ell(pcx, 930, 108, 58, CREAM)
        IMG.ell(pcx, 916, 88, 38, (255, 246, 220))
        IMG.ell(pcx, 962, 90, 26, (238, 210, 160), 0.45)
        for dx in (-38, 0, 38):
            IMG.stroke(pcx + dx, 906, pcx + dx, 952, 4, (168, 128, 88))


def daisy(cx, cy, s, tilt=0.0):
    for k in range(8):
        a = math.radians(k * 45 + tilt)
        IMG.disc(int(cx + 17 * s * math.cos(a)), int(cy + 17 * s * math.sin(a)),
                 int(10 * s), PETAL)
    IMG.disc(cx, cy, int(10 * s), DAISY_C)
    IMG.disc(cx - 3, cy - 3, int(4 * s), (255, 226, 120))


def crown():
    for cx, cy, ang in ((330, 238, -35), (512, 192, 0), (694, 238, 35)):
        IMG.poly([(cx, cy), (cx + 26, cy - 18), (cx + 46, cy + 6)], LEAF_C)
    for cx, cy, s in ((330, 226, 1.05), (420, 196, 1.15), (512, 186, 1.2),
                      (604, 196, 1.15), (694, 226, 1.05)):
        daisy(cx, cy, s)


def render():
    sky_and_meadow()
    meadow_bits()
    puppy()
    crown()


# ---------------------------------------------------------------- png out

def png_bytes():
    raw = bytearray()
    for y in range(SIZE):
        raw.append(0)
        raw += IMG.buf[(y * SIZE * 3):(y * SIZE * 3) + SIZE * 3]

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 6))
            + chunk(b"IEND", b""))


def main():
    render()
    data = png_bytes()
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    targets = [here]
    out_path = os.environ.get("OUTPUT_PATH", "/output/entry.png")
    if os.path.abspath(out_path) != os.path.abspath(here):
        targets.append(out_path)
    for path in targets:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "wb") as f:
                f.write(data)
            print("wrote %s (%d bytes)" % (path, len(data)))
        except OSError as exc:
            print("could not write %s: %s" % (path, exc), file=sys.stderr)
    print("size: %d bytes, %dx%d" % (len(data), SIZE, SIZE))


if __name__ == "__main__":
    main()
