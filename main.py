"""World's Worst Alarm Clock: Wake the Cat.

A frantic little alarm clock -- bells shaking, megaphone out, sweat flying,
standing on tiptoe on a stack of books -- screams at a huge orange cat that
is blissfully asleep in earmuffs, one paw draped over the clock's snooze
button. Caption-free, drawn with a tiny stdlib rasteriser (2x supersampled
scanline shapes, hand-rolled PNG) so the entry is one deterministic file.
"""

import math
import os
import struct
import zlib

S = 2                      # supersample factor
W = H = 1024
CW, CH = W * S, H * S
canvas = bytearray(CW * CH * 3)


def _set_span(y, x0, x1, rgb):
    if y < 0 or y >= CH:
        return
    x0 = max(0, x0)
    x1 = min(CW - 1, x1)
    if x1 < x0:
        return
    row = y * CW * 3
    canvas[row + x0 * 3: row + (x1 + 1) * 3] = bytes(rgb) * (x1 - x0 + 1)


def fill_rect(x, y, w, h, rgb):
    for yy in range(int(y * S), int((y + h) * S)):
        _set_span(yy, int(x * S), int((x + w) * S) - 1, rgb)


def ellipse(cx, cy, rx, ry, rgb):
    for yy in range(int((cy - ry) * S), int((cy + ry) * S) + 1):
        t = ((yy / S - cy) / ry) ** 2
        if t >= 1:
            continue
        dx = rx * math.sqrt(1 - t)
        _set_span(yy, int((cx - dx) * S), int((cx + dx) * S), rgb)


def circle(cx, cy, r, rgb):
    ellipse(cx, cy, r, r, rgb)


def polygon(points, rgb):
    ys = [p[1] for p in points]
    for yy in range(int(min(ys) * S), int(max(ys) * S) + 1):
        y = yy / S
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            _set_span(yy, int(nodes[i] * S), int(nodes[i + 1] * S), rgb)


def line(x1, y1, x2, y2, width, rgb):
    """Thick line as a quad with round caps."""
    dx, dy = x2 - x1, y2 - y1
    length = math.hypot(dx, dy) or 1
    nx, ny = -dy / length * width / 2, dx / length * width / 2
    polygon([(x1 + nx, y1 + ny), (x2 + nx, y2 + ny),
             (x2 - nx, y2 - ny), (x1 - nx, y1 - ny)], rgb)
    circle(x1, y1, width / 2, rgb)
    circle(x2, y2, width / 2, rgb)


def arc(cx, cy, r, a0, a1, width, rgb):
    steps = max(8, int(abs(a1 - a0) * r / 4))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / steps
        circle(cx + r * math.cos(a), cy + r * math.sin(a), width / 2, rgb)


def ring(cx, cy, r, width, rgb):
    arc(cx, cy, r, 0, math.tau, width, rgb)


def rounded_rect(x, y, w, h, r, rgb):
    fill_rect(x + r, y, w - 2 * r, h, rgb)
    fill_rect(x, y + r, w, h - 2 * r, rgb)
    for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                   (x + r, y + h - r), (x + w - r, y + h - r)):
        circle(cx, cy, r, rgb)


# Palette
NAVY = (24, 28, 58)
NAVY2 = (38, 44, 84)
WALL = (52, 58, 104)
FLOOR = (74, 52, 66)
CREAM = (255, 243, 214)
RED = (226, 62, 62)
DARKRED = (168, 38, 48)
ORANGE = (244, 141, 46)
ORANGE_D = (214, 105, 28)
ORANGE_L = (255, 183, 102)
TEAL = (38, 166, 154)
TEAL_D = (26, 128, 120)
INK = (32, 28, 44)
WHITE = (255, 255, 255)
GOLD = (255, 196, 64)
PINK = (255, 150, 160)
BLUE = (120, 200, 255)


def background():
    for y in range(H):
        t = y / H
        rgb = tuple(int(NAVY[i] + (WALL[i] - NAVY[i]) * t) for i in range(3))
        fill_rect(0, y, W, 1, rgb)
    fill_rect(0, 820, W, 204, FLOOR)
    ellipse(512, 905, 470, 78, (96, 64, 84))          # rug
    ellipse(512, 905, 400, 60, (112, 76, 98))
    # Window with moon and stars, top left
    rounded_rect(56, 52, 252, 300, 26, (16, 20, 44))
    rounded_rect(72, 68, 220, 268, 18, (30, 40, 92))
    circle(228, 138, 44, (255, 238, 178))
    circle(208, 124, 40, (30, 40, 92))
    for x, y, r in ((110, 110, 5), (150, 190, 4), (96, 260, 5), (262, 240, 4),
                    (190, 300, 4), (120, 320, 3), (268, 96, 3)):
        circle(x, y, r, (255, 246, 200))
    line(182, 68, 182, 336, 10, (16, 20, 44))
    line(72, 202, 292, 202, 10, (16, 20, 44))
    # Bunting of sleepy stars across the top right
    for x, y in ((470, 84), (610, 64), (750, 84), (880, 60), (970, 96)):
        circle(x, y, 7, GOLD)
        line(x - 16, y, x + 16, y, 5, GOLD)
        line(x, y - 16, x, y + 16, 5, GOLD)


def bed_and_cat():
    # Bed: frame, mattress, pillow, blanket
    rounded_rect(430, 690, 560, 150, 30, (122, 78, 58))
    rounded_rect(420, 640, 580, 90, 34, (240, 234, 222))
    rounded_rect(760, 560, 230, 120, 48, WHITE)       # pillow
    rounded_rect(770, 570, 210, 100, 42, (244, 238, 255))
    # Cat body curled on the bed, huge and unbothered
    ellipse(690, 655, 265, 118, ORANGE)
    ellipse(690, 690, 250, 88, ORANGE_L)
    # Tail curling round the front
    arc(520, 690, 88, math.radians(100), math.radians(330), 42, ORANGE)
    arc(520, 690, 88, math.radians(150), math.radians(210), 44, ORANGE_D)
    arc(520, 690, 88, math.radians(255), math.radians(300), 44, ORANGE_D)
    # Body stripes
    for x, a in ((560, -0.5), (640, -0.25), (720, 0.0)):
        arc(x, 640, 62, math.radians(200), math.radians(320), 17, ORANGE_D)
    # Blanket pulled up to the chin
    polygon([(470, 730), (960, 700), (985, 820), (450, 835)], TEAL)
    polygon([(470, 730), (960, 700), (968, 745), (462, 772)], TEAL_D)
    for x, y in ((560, 790), (680, 770), (800, 795), (905, 765), (620, 820),
                 (760, 825), (880, 820)):
        circle(x, y, 13, (120, 220, 205))
    # Head resting on the pillow
    circle(845, 585, 118, ORANGE)
    polygon([(758, 512), (742, 408), (828, 470)], ORANGE)   # ears
    polygon([(905, 468), (972, 392), (962, 512)], ORANGE)
    polygon([(766, 496), (758, 438), (806, 472)], PINK)
    polygon([(916, 470), (954, 424), (948, 494)], PINK)
    for x in (800, 845, 890):                                # forehead stripes
        line(x, 478, x, 512, 13, ORANGE_D)
    ellipse(845, 648, 72, 48, ORANGE_L)                      # muzzle
    polygon([(828, 622), (862, 622), (845, 640)], (226, 92, 110))  # nose
    arc(822, 640, 24, math.radians(15), math.radians(140), 7, INK)  # smile
    arc(868, 640, 24, math.radians(40), math.radians(165), 7, INK)
    # Blissfully closed eyes
    arc(788, 578, 30, math.radians(15), math.radians(165), 10, INK)
    arc(902, 578, 30, math.radians(15), math.radians(165), 10, INK)
    circle(748, 622, 24, (255, 170, 140))                    # cheeks
    circle(942, 622, 24, (255, 170, 140))
    for x1, y1, x2, y2 in ((730, 630, 640, 612), (732, 652, 646, 656),
                            (958, 630, 1010, 612), (956, 652, 1012, 658)):
        line(x1, y1, x2, y2, 5, (255, 220, 190))             # whiskers
    # Earmuffs: the cat has come prepared
    arc(845, 560, 132, math.radians(185), math.radians(355), 26, RED)
    ellipse(722, 585, 34, 52, RED)
    ellipse(722, 585, 20, 36, DARKRED)
    ellipse(968, 585, 34, 52, RED)
    ellipse(968, 585, 20, 36, DARKRED)
    # One paw draped forward, reaching for the snooze button
    line(600, 640, 392, 512, 58, ORANGE)
    circle(392, 512, 40, ORANGE)
    for dx in (-22, 0, 22):
        line(392 + dx, 486, 392 + dx, 512, 7, ORANGE_D)
    # Sleep bubbles drifting up
    for x, y, r in ((930, 400, 16), (968, 340, 24), (1000, 268, 34)):
        ring(x, y, r, 7, (190, 220, 255))


def clock():
    # Stack of books it stands on, on tiptoe
    rounded_rect(150, 800, 260, 44, 10, (88, 110, 190))
    rounded_rect(172, 758, 220, 44, 10, (196, 84, 96))
    rounded_rect(196, 718, 176, 42, 10, (84, 170, 130))
    # Legs straining upward
    line(252, 640, 238, 724, 26, INK)
    line(330, 640, 352, 716, 26, INK)
    ellipse(232, 730, 34, 14, INK)
    ellipse(360, 724, 34, 14, INK)
    # Bells, mid-shake, with motion arcs
    line(230, 392, 204, 322, 16, INK)
    line(362, 392, 388, 310, 16, INK)
    for cx, cy, tilt in ((196, 300, -0.5), (392, 286, 0.5)):
        ellipse(cx, cy, 66, 46, GOLD)
        ellipse(cx, cy + 16, 66, 30, (232, 168, 40))
        circle(cx + tilt * 30, cy - 34, 13, INK)
    for r in (86, 116):
        arc(196, 300, r, math.radians(150), math.radians(250), 9, BLUE)
        arc(392, 286, r, math.radians(-70), math.radians(30), 9, BLUE)
    # Hammer between the bells, blurred by speed
    line(294, 392, 262, 292, 15, INK)
    circle(258, 284, 22, RED)
    line(294, 392, 330, 296, 11, (150, 150, 170))
    circle(334, 288, 17, (240, 130, 130))
    # Body leaning hard toward the cat
    circle(294, 512, 158, RED)
    circle(294, 512, 158 - 16, DARKRED)
    circle(294, 512, 128, CREAM)
    # Snooze button on top -- under the cat's paw
    rounded_rect(262, 338, 64, 30, 14, TEAL)
    # Hour ticks
    for i in range(12):
        a = i * math.tau / 12
        r1, r2 = (104, 120) if i % 3 == 0 else (110, 120)
        line(294 + r1 * math.cos(a), 512 + r1 * math.sin(a),
             294 + r2 * math.cos(a), 512 + r2 * math.sin(a),
             11 if i % 3 == 0 else 6, INK)
    # Hands at nearly seven, trembling
    line(294, 512, 294, 428, 15, INK)
    line(294, 512, 362, 548, 12, INK)
    circle(294, 512, 15, RED)
    # Face: wide panicked eyes, shouting mouth
    circle(248, 478, 21, WHITE)
    circle(340, 478, 21, WHITE)
    circle(256, 478, 9, INK)          # pupils locked on the cat
    circle(348, 478, 9, INK)
    line(222, 442, 272, 456, 11, INK)  # strained brows
    line(366, 442, 316, 456, 11, INK)
    ellipse(294, 584, 34, 42, (120, 30, 40))   # open shouting mouth
    ellipse(294, 606, 22, 18, PINK)
    circle(214, 548, 20, (255, 170, 150))
    circle(374, 548, 20, (255, 170, 150))
    # Arm with a megaphone aimed at the cat's earmuff
    line(420, 560, 520, 520, 30, RED)
    circle(524, 518, 20, CREAM)
    polygon([(520, 492), (648, 438), (648, 596), (520, 546)], GOLD)
    ellipse(648, 517, 20, 79, (232, 168, 40))
    ellipse(648, 517, 11, 58, (150, 96, 24))
    rounded_rect(500, 500, 34, 40, 10, DARKRED)
    for r in (46, 80, 114):            # sound waves bouncing off
        arc(668, 517, r, math.radians(-42), math.radians(42), 10, BLUE)
    # Other arm waving a tiny flag of surrender... no: shaking a bell
    line(168, 560, 96, 478, 30, RED)
    circle(92, 472, 20, CREAM)
    polygon([(66, 472), (92, 400), (122, 472)], GOLD)
    circle(94, 478, 12, INK)
    for r in (52, 84):
        arc(94, 440, r, math.radians(140), math.radians(300), 8, BLUE)
    # Sweat drops flying
    for x, y in ((150, 380), (448, 372), (120, 452), (470, 452)):
        polygon([(x, y - 26), (x - 13, y + 8), (x + 13, y + 8)], BLUE)
        circle(x, y + 8, 13, BLUE)


def snooze_paw():
    # Drawn last: the sleeping cat's paw stretches over and presses snooze.
    line(580, 612, 326, 362, 54, ORANGE)
    line(580, 612, 326, 362, 54, ORANGE)
    circle(326, 358, 42, ORANGE)
    ellipse(326, 372, 30, 18, ORANGE_L)
    for dx in (-24, 0, 24):
        line(326 + dx, 330, 326 + dx, 356, 7, ORANGE_D)


def render():
    background()
    bed_and_cat()
    clock()
    snooze_paw()
    # Downsample 2x2 and encode PNG
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        top = (2 * y) * CW * 3
        bot = (2 * y + 1) * CW * 3
        for x in range(W):
            i = top + 6 * x
            j = bot + 6 * x
            raw += bytes((
                (canvas[i] + canvas[i + 3] + canvas[j] + canvas[j + 3]) // 4,
                (canvas[i + 1] + canvas[i + 4] + canvas[j + 1] + canvas[j + 4]) // 4,
                (canvas[i + 2] + canvas[i + 5] + canvas[j + 2] + canvas[j + 5]) // 4,
            ))

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    out = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    with open(out, "wb") as fh:
        fh.write(png)


if __name__ == "__main__":
    render()
