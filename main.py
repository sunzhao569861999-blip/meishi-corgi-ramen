# Corgi astronaut slurping ramen in zero gravity.
# Pure-Python PNG (struct + zlib only, no PIL) so it runs in the scorer.
import math
import os
import struct
import zlib

W, H = 960, 720
buf = bytearray(W * H * 3)


def px(x, y, c, a=255):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 255:
            buf[i], buf[i + 1], buf[i + 2] = c
        else:
            t = a / 255.0
            buf[i] = int(buf[i] * (1 - t) + c[0] * t)
            buf[i + 1] = int(buf[i + 1] * (1 - t) + c[1] * t)
            buf[i + 2] = int(buf[i + 2] * (1 - t) + c[2] * t)


def rect(x0, y0, x1, y1, c, a=255):
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            px(x, y, c, a)


def ellipse(cx, cy, rx, ry, c, a=255):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                px(x, y, c, a)


def ring(cx, cy, r, thick, c, a=255):
    for y in range(int(cy - r - thick), int(cy + r + thick) + 1):
        for x in range(int(cx - r - thick), int(cx + r + thick) + 1):
            d = math.hypot(x - cx, y - cy)
            if r - thick <= d <= r + thick:
                px(x, y, c, a)


def line(x0, y0, x1, y1, thick, c, a=255):
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2))
    for i in range(n + 1):
        t = i / n
        ellipse(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, thick, thick, c, a)


def poly(pts, c, a=255):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        for i in range(len(pts)):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % len(pts)]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            rect(xs[i], y, xs[i + 1], y + 1, c, a)


def arc(cx, cy, r, a0, a1, thick, c):
    steps = 60
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        p = (cx + r * math.cos(t), cy + r * math.sin(t))
        if prev:
            line(prev[0], prev[1], p[0], p[1], thick, c)
        prev = p


def wavy(x0, y0, x1, y1, amp, waves, thick, c):
    n = 90
    prev = None
    dx, dy = x1 - x0, y1 - y0
    L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    for i in range(n + 1):
        t = i / n
        off = math.sin(t * waves * 2 * math.pi) * amp * math.sin(t * math.pi)
        p = (x0 + dx * t + nx * off, y0 + dy * t + ny * off)
        if prev:
            line(prev[0], prev[1], p[0], p[1], thick, c)
        prev = p


# ---- palette ----
NAVY = (10, 16, 44)
WALL = (38, 48, 84)
WALL2 = (52, 64, 106)
STEEL = (150, 162, 190)
STEEL_D = (96, 108, 140)
ORANGE = (232, 140, 60)
ORANGE_D = (196, 106, 38)
CREAM = (255, 244, 224)
WHITE = (250, 250, 252)
SUIT = (236, 240, 248)
SUIT_SH = (196, 206, 226)
DARK = (40, 30, 34)
PINK = (248, 150, 170)
EARTH = (52, 130, 220)
LAND = (74, 190, 110)
BROTH = (250, 196, 96)
NOODLE = (252, 222, 130)
BOWL = (214, 52, 62)
BOWL_D = (164, 34, 46)


def background():
    for y in range(H):
        t = y / H
        c = tuple(int(WALL[i] * (1 - t) + NAVY[i] * t) for i in range(3))
        rect(0, y, W, y + 1, c)
    # wall panels
    for x in (60, 300, 640, 880):
        rect(x, 0, x + 4, H, WALL2, 120)
    rect(0, 640, W, 644, WALL2, 120)
    # rivets
    for x in range(40, W, 120):
        ellipse(x, 30, 5, 5, STEEL_D)
        ellipse(x, 690, 5, 5, STEEL_D)
    # floating crumbs / bubbles
    for (x, y, r) in [(120, 120, 7), (180, 560, 9), (760, 600, 8), (860, 140, 6),
                      (90, 340, 6), (700, 90, 5), (560, 640, 7), (330, 90, 5)]:
        ring(x, y, r, 2, (170, 210, 255), 150)


def window_earth():
    cx, cy, r = 730, 250, 168
    ellipse(cx, cy, r + 26, r + 26, STEEL_D)
    ellipse(cx, cy, r + 14, r + 14, STEEL)
    ellipse(cx, cy, r, r, (6, 10, 34))
    # stars inside window
    seed = 7
    for _ in range(70):
        seed = (seed * 1103515245 + 12345) % 2147483648
        x = cx - r + (seed % (2 * r))
        seed = (seed * 1103515245 + 12345) % 2147483648
        y = cy - r + (seed % (2 * r))
        if math.hypot(x - cx, y - cy) < r - 6:
            ellipse(x, y, 2, 2, WHITE)
    # Earth, lower right of the porthole
    ex, ey, er = cx + 46, cy + 62, 118
    ellipse(ex, ey, er, er, EARTH)
    for (x, y, rx, ry) in [(ex - 52, ey - 38, 44, 26), (ex + 30, ey - 66, 34, 20),
                           (ex + 58, ey + 6, 30, 38), (ex - 20, ey + 44, 40, 24),
                           (ex - 78, ey + 20, 24, 18)]:
        ellipse(x, y, rx, ry, LAND)
    for (x, y, rx, ry) in [(ex - 30, ey - 70, 52, 13), (ex + 44, ey - 26, 58, 14),
                           (ex - 52, ey + 66, 56, 13), (ex + 20, ey + 78, 44, 11)]:
        ellipse(x, y, rx, ry, WHITE, 200)
    ellipse(ex - 44, ey - 52, 30, 16, WHITE, 90)  # shine
    ring(cx, cy, r + 8, 7, STEEL)
    for k in range(12):
        a = k * math.pi / 6
        ellipse(cx + (r + 20) * math.cos(a), cy + (r + 20) * math.sin(a), 6, 6, STEEL_D)


def corgi():
    # backpack
    rect(196, 330, 262, 500, (210, 90, 70))
    rect(196, 330, 262, 356, (176, 66, 52))
    ellipse(229, 420, 20, 20, (250, 200, 80))
    # tail (fluffy corgi bun) peeking left
    ellipse(238, 520, 40, 36, CREAM)
    ellipse(238, 520, 26, 22, WHITE)
    # suit body, tilted float
    ellipse(380, 460, 150, 118, SUIT)
    ellipse(380, 500, 150, 84, SUIT_SH)
    ellipse(392, 452, 128, 100, SUIT)
    # chest control panel
    rect(420, 420, 512, 496, (52, 64, 96))
    rect(428, 428, 504, 452, (90, 220, 190))
    for i, c in enumerate([(240, 80, 80), (250, 200, 80), (90, 200, 120)]):
        ellipse(446 + i * 30, 474, 10, 10, c)
    # belt + flag patch
    rect(268, 528, 496, 546, (214, 52, 62))
    rect(300, 420, 352, 452, (52, 110, 210))
    ellipse(326, 436, 10, 10, WHITE)
    # legs: short suit legs kicking in zero-g
    line(330, 560, 268, 630, 30, SUIT)
    ellipse(262, 638, 34, 22, ORANGE)       # paw boot
    line(452, 566, 520, 626, 30, SUIT)
    ellipse(528, 634, 34, 22, ORANGE)
    # left arm waving
    line(282, 420, 196, 330, 27, SUIT)
    ellipse(190, 322, 30, 26, ORANGE)
    ellipse(190, 322, 16, 13, CREAM)
    # right arm reaching to bowl with chopsticks
    line(500, 470, 596, 520, 27, SUIT)
    ellipse(604, 526, 30, 26, ORANGE)

    # ---- head ----
    hx, hy = 392, 272
    # ears
    poly([(hx - 108, hy - 52), (hx - 128, hy - 168), (hx - 38, hy - 104)], ORANGE)
    poly([(hx - 96, hy - 76), (hx - 108, hy - 140), (hx - 56, hy - 100)], PINK)
    poly([(hx + 108, hy - 52), (hx + 128, hy - 168), (hx + 38, hy - 104)], ORANGE)
    poly([(hx + 96, hy - 76), (hx + 108, hy - 140), (hx + 56, hy - 100)], PINK)
    ellipse(hx, hy, 128, 112, ORANGE)
    ellipse(hx, hy + 44, 84, 66, CREAM)          # muzzle blaze
    ellipse(hx, hy - 58, 40, 52, CREAM)          # forehead stripe
    # happy closed eyes
    arc(hx - 56, hy - 6, 24, math.pi * 1.08, math.pi * 1.92, 6, DARK)
    arc(hx + 56, hy - 6, 24, math.pi * 1.08, math.pi * 1.92, 6, DARK)
    # blush
    ellipse(hx - 88, hy + 34, 20, 12, PINK, 170)
    ellipse(hx + 88, hy + 34, 20, 12, PINK, 170)
    # nose + open happy mouth with tongue
    ellipse(hx, hy + 30, 20, 14, DARK)
    ellipse(hx - 6, hy + 25, 6, 4, WHITE)
    ellipse(hx, hy + 66, 34, 26, (120, 44, 52))
    ellipse(hx, hy + 80, 20, 16, PINK)
    line(hx, hy + 70, hx, hy + 92, 3, (226, 110, 140))
    # helmet glass
    ring(hx, hy - 8, 168, 10, (170, 220, 255), 220)
    arc(hx, hy - 8, 150, math.pi * 1.15, math.pi * 1.55, 9, WHITE)
    ellipse(hx - 104, hy - 104, 26, 12, WHITE, 120)


def ramen():
    bx, by = 668, 560
    # floating broth droplets
    for (x, y, r) in [(560, 420, 8), (760, 440, 7), (806, 540, 9), (540, 600, 7)]:
        ellipse(x, y, r, r, BROTH)
    # bowl
    poly([(bx - 128, by), (bx + 128, by), (bx + 84, by + 92), (bx - 84, by + 92)], BOWL)
    rect(bx - 52, by + 92, bx + 52, by + 108, BOWL_D)
    ellipse(bx, by, 128, 34, BOWL_D)
    ellipse(bx, by - 2, 116, 28, BROTH)
    # noodle mound in bowl
    for i in range(5):
        wavy(bx - 92 + i * 8, by - 8 - i * 3, bx + 92 - i * 8, by - 12 - i * 3,
             7, 5, 5, NOODLE)
    # egg + naruto + greens
    ellipse(bx - 66, by - 16, 26, 18, WHITE)
    ellipse(bx - 66, by - 16, 12, 10, (250, 170, 40))
    ellipse(bx + 66, by - 18, 20, 16, WHITE)
    arc(bx + 66, by - 18, 9, 0, math.pi * 1.7, 4, PINK)
    for (x, y) in [(bx + 10, by - 22), (bx + 34, by - 14), (bx - 24, by - 24)]:
        ellipse(x, y, 9, 6, (70, 190, 100))
    # chopsticks from paw to noodles
    line(612, 518, bx - 30, by - 96, 6, (150, 96, 52))
    line(620, 534, bx - 6, by - 92, 6, (170, 112, 62))
    # lifted noodles: wavy strands from bowl up to the corgi's mouth
    # Revised: thinner strands with tighter waves so they read as noodles, not a ladder.
    for dx in (-26, -8, 10, 28):
        wavy(bx - 18 + dx, by - 92, 430 + dx, 352, 11, 5, 4, NOODLE)
    ellipse(bx - 18, by - 96, 44, 20, NOODLE)
    # stray floating noodle curls
    arc(548, 300, 20, 0, math.pi * 1.6, 5, NOODLE)
    arc(820, 360, 16, math.pi * 0.4, math.pi * 2.0, 5, NOODLE)


def draw():
    background()
    window_earth()
    corgi()
    ramen()


def save_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    save_png(path)
    print("wrote", path, W, "x", H)


if __name__ == "__main__":
    main()
