#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

Draws one square picture (1024x1024 PNG) with nothing but the Python
standard library and writes it to /output/entry.png.

The scene: a mug lies on its side, coffee is everywhere, and the cat
sits beside the evidence with one wet paw, looking at the ceiling.
The cat clearly did not knock over that mug.
"""
import math
import os
import struct
import zlib

W = H = 1024
PIXELS = bytearray(W * H * 3)


def clamp(v):
    return max(0, min(255, int(v)))


def blend(x, y, color, alpha=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for c in range(3):
            PIXELS[i + c] = clamp(PIXELS[i + c] * (1 - alpha) + color[c] * alpha)


def rect(x0, y0, x1, y1, color, alpha=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, alpha)


def ellipse(cx, cy, rx, ry, color, alpha=1.0):
    for y in range(max(0, cy - ry), min(H, cy + ry + 1)):
        t = (y - cy) / ry
        span = int(rx * math.sqrt(max(0.0, 1 - t * t)))
        for x in range(max(0, cx - span), min(W, cx + span + 1)):
            blend(x, y, color, alpha)


def circle(cx, cy, r, color, alpha=1.0):
    ellipse(cx, cy, r, r, color, alpha)


def ring(cx, cy, r, width, color, alpha=1.0, a0=0.0, a1=360.0):
    steps = max(24, int(r * 6))
    for s in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * s / steps)
        for d in range(-width // 2, width // 2 + 1):
            blend(int(cx + (r + d) * math.cos(a)),
                  int(cy + (r + d) * math.sin(a)), color, alpha)


def line(x0, y0, x1, y1, width, color, alpha=1.0):
    dist = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(dist + 1):
        x = x0 + (x1 - x0) * s / dist
        y = y0 + (y1 - y0) * s / dist
        circle(int(x), int(y), width // 2, color, alpha)


def polygon(points, color, alpha=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        for i in range(len(points)):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % len(points)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                blend(x, y, color, alpha)


def gradient_wall():
    top = (246, 231, 205)
    bottom = (232, 203, 164)
    for y in range(H):
        t = y / H
        color = tuple(clamp(top[c] + (bottom[c] - top[c]) * t) for c in range(3))
        rect(0, y, W, y + 1, color)


def draw_window():
    rect(96, 84, 430, 430, (255, 250, 238))
    rect(116, 104, 410, 410, (168, 205, 224))
    rect(116, 300, 410, 410, (146, 190, 214))
    circle(338, 168, 42, (255, 226, 130))
    ellipse(196, 176, 66, 26, (255, 255, 255), 0.9)
    ellipse(244, 158, 48, 22, (255, 255, 255), 0.9)
    rect(254, 104, 272, 410, (255, 250, 238))
    rect(116, 248, 410, 266, (255, 250, 238))
    polygon([(116, 410), (410, 410), (410, 366), (330, 322),
             (250, 366), (180, 330), (116, 372)], (118, 164, 120))
    rect(80, 430, 446, 452, (214, 178, 132))


def draw_shelf():
    rect(610, 210, 952, 232, (176, 128, 84))
    rect(610, 232, 952, 240, (150, 106, 66))
    for i, color in enumerate([(196, 84, 72), (84, 132, 180),
                               (96, 168, 110), (232, 184, 84)]):
        x = 640 + i * 52
        rect(x, 138, x + 38, 210, color)
        rect(x + 6, 150, x + 32, 160, (255, 246, 226), 0.75)
    ellipse(896, 196, 34, 16, (170, 92, 64))
    polygon([(872, 196), (920, 196), (908, 232), (884, 232)], (190, 106, 74))
    for dx, dy in [(-26, -44), (0, -58), (26, -44), (-12, -30), (14, -30)]:
        line(896, 192, 896 + dx, 192 + dy, 7, (86, 150, 92))
        ellipse(896 + dx, 188 + dy, 16, 9, (104, 172, 106))


def draw_table():
    rect(0, 700, W, H, (188, 138, 92))
    rect(0, 700, W, 724, (206, 158, 106))
    for y in (780, 862, 944):
        rect(0, y, W, y + 5, (164, 116, 74), 0.55)
    for x in range(40, W, 190):
        rect(x, 724, x + 4, H, (170, 122, 80), 0.35)
    ellipse(512, 760, 470, 42, (120, 80, 48), 0.18)


COFFEE = (92, 54, 32)
COFFEE_LIGHT = (128, 82, 48)
FUR = (238, 150, 72)
FUR_DARK = (205, 112, 48)
CREAM = (255, 238, 214)


def draw_spill():
    # The evidence: a generous coffee puddle spreading from the mug.
    ellipse(330, 838, 268, 62, COFFEE, 0.92)
    ellipse(210, 806, 150, 40, COFFEE, 0.9)
    ellipse(470, 872, 190, 44, COFFEE, 0.88)
    ellipse(330, 830, 210, 44, COFFEE_LIGHT, 0.55)
    ellipse(150, 880, 74, 20, COFFEE, 0.85)
    ellipse(590, 812, 64, 18, COFFEE, 0.8)
    for cx, cy, r in [(96, 786, 13), (636, 872, 11), (540, 918, 14),
                       (128, 928, 10), (676, 796, 8), (420, 946, 9)]:
        ellipse(cx, cy, r * 2, r, COFFEE, 0.85)
    # A drip trail wandering away, as if nobody in particular walked off.
    for i in range(7):
        ellipse(560 + i * 34, 884 + (i % 2) * 26, 15, 8, COFFEE, 0.55)


def draw_mug():
    # Mug on its side, mouth facing left, coffee pouring out of it.
    polygon([(196, 742), (196, 838), (392, 856), (392, 724)],
            (214, 74, 66))
    polygon([(196, 742), (392, 724), (392, 758), (196, 776)],
            (232, 102, 90))
    ellipse(196, 790, 30, 50, (240, 226, 208))
    ellipse(196, 790, 21, 40, COFFEE)
    ellipse(392, 790, 20, 66, (190, 60, 54))
    # Handle, now pointing at the ceiling in surrender.
    ring(330, 700, 44, 17, (214, 74, 66), 1.0, 180, 360)
    # A white stripe and a little paw print the mug came with.
    polygon([(250, 736), (286, 733), (286, 848), (250, 844)],
            (255, 246, 232), 0.9)
    ellipse(338, 800, 17, 13, (255, 246, 232), 0.9)
    for dx in (-20, -7, 7, 20):
        circle(338 + dx, 776, 6, (255, 246, 232), 0.9)
    # Last drops leaving the mouth.
    ellipse(150, 818, 42, 14, COFFEE)
    circle(118, 846, 9, COFFEE)


def draw_cat_body():
    # Sitting upright, very dignified, beside the scene of the crime.
    ellipse(782, 884, 178, 58, (120, 80, 48), 0.25)          # shadow
    polygon([(660, 920), (690, 640), (760, 560), (850, 560),
             (920, 650), (936, 920)], FUR)                     # torso
    ellipse(798, 800, 118, 150, FUR)
    ellipse(798, 826, 76, 112, CREAM)                          # belly
    ellipse(676, 902, 74, 40, FUR)                             # haunch
    ellipse(922, 902, 66, 38, FUR)
    # Stripes on the back.
    for i, y in enumerate((640, 692, 744)):
        line(700 + i * 8, y, 758, y + 26, 13, FUR_DARK, 0.8)
        line(896 - i * 8, y, 840, y + 26, 13, FUR_DARK, 0.8)
    # Tail curled around the front, tip twitching.
    ring(798, 916, 150, 34, FUR, 1.0, 8, 172)
    ring(798, 916, 150, 34, FUR_DARK, 0.55, 118, 146)
    ellipse(656, 884, 34, 24, FUR_DARK)
    # Front legs: one dry and proper, one suspiciously wet.
    polygon([(724, 760), (758, 760), (756, 918), (722, 918)], FUR)
    polygon([(836, 760), (870, 760), (874, 918), (840, 918)], FUR)
    ellipse(739, 926, 34, 18, CREAM)
    ellipse(858, 926, 34, 18, CREAM)
    ellipse(858, 930, 30, 14, COFFEE, 0.75)                    # wet paw
    for dx in (-16, 0, 16):
        line(858 + dx, 918, 858 + dx, 934, 4, COFFEE, 0.8)
    # Wet paw prints leading from the puddle to exactly here.
    for cx, cy in [(646, 918), (700, 948)]:
        ellipse(cx, cy, 17, 12, COFFEE, 0.6)
        for dx in (-18, -6, 6, 18):
            circle(cx + dx, cy - 16, 5, COFFEE, 0.6)


def draw_cat_head():
    # Ears first, so the head can overlap their bases.
    polygon([(682, 470), (700, 348), (788, 428)], FUR)
    polygon([(914, 470), (896, 348), (808, 428)], FUR)
    polygon([(702, 448), (712, 382), (762, 428)], (244, 170, 160))
    polygon([(894, 448), (884, 382), (834, 428)], (244, 170, 160))
    ellipse(798, 512, 142, 122, FUR)
    ellipse(798, 566, 92, 66, CREAM)                           # muzzle
    # Forehead stripes.
    for dx in (-44, 0, 44):
        line(798 + dx, 398, 798 + dx, 438, 11, FUR_DARK, 0.85)
    # Eyes looking up and to the left: anywhere but at the mug.
    for cx in (736, 860):
        ellipse(cx, 500, 34, 38, (255, 255, 255))
        circle(cx - 13, 484, 17, (74, 140, 92))
        circle(cx - 13, 484, 8, (30, 30, 34))
        circle(cx - 19, 476, 5, (255, 255, 255))
        ring(cx, 500, 36, 5, FUR_DARK, 0.7, 190, 350)
    # Raised innocent eyebrows.
    line(700, 446, 768, 434, 8, FUR_DARK, 0.8)
    line(828, 434, 896, 446, 8, FUR_DARK, 0.8)
    # Nose and a small, blameless mouth.
    polygon([(782, 548), (814, 548), (798, 566)], (226, 120, 128))
    ring(782, 566, 17, 5, (150, 84, 70), 1.0, 20, 160)
    ring(814, 566, 17, 5, (150, 84, 70), 1.0, 20, 160)
    # Whiskers, untouched by coffee. Somehow.
    for side in (-1, 1):
        for i, dy in enumerate((-14, 2, 18)):
            line(798 + side * 52, 556 + dy,
                 798 + side * (150 + i * 12), 540 + dy * 2,
                 4, (120, 96, 80), 0.75)
    # One coffee spot on the cheek. The cat has no comment.
    ellipse(884, 560, 13, 9, COFFEE, 0.8)
    circle(902, 584, 5, COFFEE, 0.7)


# A tiny 5x7 bitmap font, just enough for the cat's statement.
FONT = {
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    " ": ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
}


def draw_caption(text, cx, cy, scale, color):
    width = len(text) * 6 * scale - scale
    x = cx - width // 2
    # Speech-bubble plate behind the words.
    rect(x - 26, cy - 20, x + width + 26, cy + 7 * scale + 20,
         (255, 252, 244), 0.92)
    ring(x - 26, cy - 20, 4, 4, (255, 252, 244), 0.92)
    polygon([(cx + 120, cy + 7 * scale + 20),
             (cx + 176, cy + 7 * scale + 20),
             (cx + 196, cy + 7 * scale + 64)], (255, 252, 244), 0.92)
    for ch in text:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "1":
                    rect(x + col * scale, cy + row * scale,
                         x + (col + 1) * scale, cy + (row + 1) * scale,
                         color)
        x += 6 * scale


def write_png(path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw.extend(PIXELS[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main() -> None:
    gradient_wall()
    draw_window()
    draw_shelf()
    draw_table()
    draw_spill()
    draw_mug()
    draw_cat_body()
    draw_cat_head()
    draw_caption("IT WASN'T ME.", 430, 540, 7, (96, 62, 44))
    os.makedirs("/output", exist_ok=True)
    size = write_png("/output/entry.png")
    print(f"entry.png: {W}x{H}, {size} bytes")


if __name__ == "__main__":
    main()
