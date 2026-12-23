#!/usr/bin/env python3
"""Caught Red-Pawed: an original, deterministic, code-drawn cartoon.

A guilty dog sits beside the Christmas turkey it has just demolished,
wearing a crooked halo, gravy on its chin, cranberry paw prints leading
straight to it, blaming the cat. Drawn entirely with Pillow shapes at
2x supersample, then downscaled to exactly 1024x1024.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

S = 2                      # supersample factor
W = H = 1024
OUT = 1024
MAX_BYTES = 1_048_576

INK = (62, 34, 22)
WALL_TOP = (96, 44, 52)
WALL_BOT = (140, 70, 62)
FLOOR = (122, 74, 44)
FLOOR_D = (98, 56, 32)
CREAM = (255, 240, 214)
DOG = (216, 150, 84)
DOG_D = (172, 108, 54)
DOG_L = (240, 190, 128)
EAR = (128, 74, 40)
RED = (196, 36, 44)
RED_D = (150, 24, 34)
GREEN = (34, 110, 62)
GREEN_D = (22, 82, 46)
GOLD = (250, 196, 64)
TURKEY = (186, 104, 48)
TURKEY_D = (140, 70, 30)
TURKEY_L = (224, 148, 80)
GRAVY = (120, 70, 34)
GREY = (110, 112, 124)
GREY_D = (78, 80, 94)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def pts(seq):
    return [(sc(x), sc(y)) for x, y in seq]


def ell(d, x0, y0, x1, y1, fill=None, outline=None, width=1):
    d.ellipse(box(x0, y0, x1, y1), fill=fill, outline=outline,
              width=max(1, int(sc(width))))


def circ(d, cx, cy, r, fill=None, outline=None, width=1):
    ell(d, cx - r, cy - r, cx + r, cy + r, fill, outline, width)


def poly(d, seq, fill=None, outline=None, width=1):
    d.polygon(pts(seq), fill=fill)
    if outline:
        d.line(pts(seq + [seq[0]]), fill=outline, width=max(1, int(sc(width))),
               joint="curve")


def line(d, seq, fill=INK, width=4):
    d.line(pts(seq), fill=fill, width=max(1, int(sc(width))), joint="curve")
    for x, y in (seq[0], seq[-1]):
        circ(d, x, y, width / 2, fill=fill)


def rrect(d, x0, y0, x1, y1, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box(x0, y0, x1, y1), radius=sc(r), fill=fill,
                        outline=outline, width=max(1, int(sc(width))))


def rot_ell_pts(cx, cy, rx, ry, deg, n=48):
    a = math.radians(deg)
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        x, y = rx * math.cos(t), ry * math.sin(t)
        out.append((cx + x * math.cos(a) - y * math.sin(a),
                    cy + x * math.sin(a) + y * math.cos(a)))
    return out


def rot_ell(d, cx, cy, rx, ry, deg, fill=None, outline=None, width=1):
    poly(d, rot_ell_pts(cx, cy, rx, ry, deg), fill, outline, width)


def blob_pts(cx, cy, rx, ry, wobble, seed=0, n=40):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        k = 1 + wobble * math.sin(3 * t + seed) + 0.5 * wobble * math.sin(7 * t + seed * 2)
        out.append((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t)))
    return out


def arc(d, x0, y0, x1, y1, a0, a1, fill=INK, width=5):
    d.arc(box(x0, y0, x1, y1), a0, a1, fill=fill, width=max(1, int(sc(width))))


def star(d, cx, cy, r, fill=GOLD, outline=INK, rot=-90):
    seq = []
    for i in range(10):
        rr = r if i % 2 == 0 else r * 0.45
        t = math.radians(rot + i * 36)
        seq.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    poly(d, seq, fill, outline, 3)


def paw(d, cx, cy, size, deg, color, outline=None):
    """A paw print: main pad plus four toes, rotated by deg."""
    a = math.radians(deg)
    def place(dx, dy):
        return (cx + dx * math.cos(a) - dy * math.sin(a),
                cy + dx * math.sin(a) + dy * math.cos(a))
    x, y = place(0, size * 0.25)
    rot_ell(d, x, y, size * 0.52, size * 0.42, deg, fill=color,
            outline=outline, width=2)
    for dx, dy, r in ((-0.62, -0.28, 0.24), (-0.22, -0.52, 0.27),
                      (0.22, -0.52, 0.27), (0.62, -0.28, 0.24)):
        x, y = place(dx * size, dy * size)
        rot_ell(d, x, y, r * size, r * size * 1.25, deg, fill=color,
                outline=outline, width=2)


def font(size):
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                 "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"):
        if os.path.exists(path):
            return ImageFont.truetype(path, int(sc(size)))
    return ImageFont.load_default()


# ---------------------------------------------------------------- scene parts
def room(d):
    for y in range(H):                      # warm wall gradient
        t = y / H
        c = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                  for i in range(3))
        d.line([(0, sc(y)), (sc(W), sc(y))], fill=c, width=S)
    # wallpaper dots
    for gx in range(40, W, 86):
        for gy in range(36, 660, 86):
            circ(d, gx + (30 if (gy // 86) % 2 else 0), gy, 4,
                 fill=(168, 96, 84))
    # garland swag across the top
    for i in range(41):
        x = i * 25.6
        y = 26 + 44 * abs(math.sin(math.pi * x / 512))
        circ(d, x, y, 13, fill=GREEN_D)
        circ(d, x - 4, y - 4, 8, fill=GREEN)
    for i, x in enumerate(range(64, W, 128)):
        y = 26 + 44 * abs(math.sin(math.pi * x / 512))
        circ(d, x, y + 16, 11, fill=[RED, GOLD, (80, 160, 230)][i % 3],
             outline=INK, width=2)
        circ(d, x - 4, y + 12, 3.5, fill=(255, 255, 255))
    # floor
    d.rectangle(box(0, 672, W, H), fill=FLOOR)
    for i, y in enumerate(range(700, H, 54)):
        line(d, [(0, y), (W, y)], fill=FLOOR_D, width=3)
        for x in range((i * 173) % 340, W, 340):
            line(d, [(x, y), (x - 18, y + 54)], fill=FLOOR_D, width=3)
    line(d, [(0, 672), (W, 672)], fill=INK, width=5)
    # rug under the crime scene
    rot_ell(d, 520, 888, 470, 118, 0, fill=(150, 40, 48), outline=INK, width=4)
    rot_ell(d, 520, 888, 428, 96, 0, outline=(232, 190, 120), width=5)
    rot_ell(d, 520, 888, 372, 74, 0, outline=(232, 190, 120), width=3)


def tree(d):
    cx = 148
    rrect(d, cx - 34, 640, cx + 34, 700, 8, fill=(110, 66, 38),
          outline=INK, width=4)
    tiers = [(118, 560, 196), (104, 452, 168), (88, 348, 140),
             (68, 252, 108), (44, 168, 74)]
    for top_y, bot_y, half in [(t[1] - t[2], t[1], t[0]) for t in tiers]:
        pass
    for half, bot_y, height in [(196, 668, 210), (168, 560, 196),
                                (140, 452, 182), (108, 352, 168),
                                (72, 262, 150)]:
        seq = []
        steps = 9
        for i in range(steps + 1):          # scalloped left edge
            t = i / steps
            seq.append((cx - half * t + (14 if i % 2 else -6),
                        bot_y - height + height * t))
        for i in range(steps, -1, -1):      # scalloped right edge
            t = i / steps
            seq.append((cx + half * t + (-14 if i % 2 else 6),
                        bot_y - height + height * t))
        poly(d, seq, fill=GREEN, outline=GREEN_D, width=4)
    # string lights, deterministic zigzag
    cols = [RED, GOLD, (90, 180, 240), (255, 130, 180)]
    k = 0
    for row, (y, half) in enumerate([(600, 168), (500, 142), (402, 116),
                                     (312, 88), (232, 56)]):
        xs = [cx - half + i * (2 * half / 6) for i in range(7)]
        line(d, [(x, y + 16 * math.sin(i * 1.7)) for i, x in enumerate(xs)],
             fill=(40, 60, 40), width=3)
        for x in xs:
            yy = y + 16 * math.sin(xs.index(x) * 1.7)
            circ(d, x, yy + 10, 11, fill=cols[k % 4], outline=INK, width=2)
            circ(d, x - 3, yy + 6, 3, fill=(255, 255, 255))
            k += 1
    for x, y, c in [(96, 640, RED), (206, 616, GOLD), (120, 520, (90, 180, 240)),
                    (196, 470, RED), (104, 420, GOLD), (178, 372, (255, 130, 180)),
                    (128, 300, RED), (172, 262, GOLD)]:
        circ(d, x, y, 15, fill=c, outline=INK, width=3)
        circ(d, x - 5, y - 5, 4, fill=(255, 255, 255))
    star(d, cx, 108, 40)
    # presents, one already unwrapped by somebody
    for x, y, w, h, c, rib in [(36, 700, 92, 62, (44, 110, 160), GOLD),
                               (196, 714, 84, 54, RED, CREAM),
                               (104, 748, 70, 46, (120, 70, 160), GOLD)]:
        rrect(d, x, y, x + w, y + h, 6, fill=c, outline=INK, width=4)
        line(d, [(x + w / 2, y), (x + w / 2, y + h)], fill=rib, width=9)
        line(d, [(x, y + h / 2), (x + w, y + h / 2)], fill=rib, width=7)
    poly(d, [(238, 792), (292, 762), (306, 800), (262, 818)], fill=RED,
         outline=INK, width=3)              # torn wrapping paper
    circ(d, 322, 812, 16, fill=GOLD, outline=INK, width=3)   # escaped bauble
    circ(d, 316, 806, 4, fill=(255, 255, 255))


def table_and_cat(d):
    # overturned chair behind the table
    poly(d, [(286, 640), (330, 512), (362, 522), (330, 648)], fill=(110, 66, 38),
         outline=INK, width=4)
    line(d, [(300, 648), (252, 724)], fill=(110, 66, 38), width=15)
    line(d, [(336, 640), (356, 728)], fill=(110, 66, 38), width=15)
    # table, cloth sliding off toward the dog
    poly(d, [(330, 520), (742, 478), (772, 528), (356, 578)],
         fill=(146, 92, 54), outline=INK, width=5)
    for x, y in [(372, 566), (724, 520)]:
        poly(d, [(x, y), (x + 34, y - 4), (x + 26, y + 168), (x - 4, y + 168)],
             fill=(120, 72, 40), outline=INK, width=4)
    poly(d, [(330, 520), (742, 478), (772, 528), (716, 612), (664, 556),
             (612, 634), (556, 566), (500, 626), (448, 556), (396, 612),
             (356, 578)], fill=CREAM, outline=INK, width=4)
    for x, y in [(420, 540), (520, 528), (620, 514), (700, 504)]:
        circ(d, x, y, 7, fill=RED)          # cloth holly dots
    paw(d, 606, 556, 27, 24, RED)           # red paw print ON the cloth
    # surviving dishes: one upright plate, one tipped bowl spilling cranberry
    rot_ell(d, 452, 502, 58, 20, -6, fill=(245, 245, 250), outline=INK, width=4)
    rot_ell(d, 452, 500, 38, 12, -6, outline=(170, 180, 200), width=3)
    poly(d, [(548, 470), (632, 458), (614, 502), (566, 506)], fill=(44, 110, 160),
         outline=INK, width=4)
    poly(d, blob_pts(632, 506, 28, 12, 0.25, 1), fill=RED)   # sauce spill
    line(d, [(624, 498), (636, 532), (632, 560)], fill=RED, width=9)
    for x, y in [(500, 486), (516, 478), (694, 470)]:        # stray peas
        circ(d, x, y, 8, fill=(86, 168, 74), outline=INK, width=2)
    # candles knocked sideways, still smug
    rot_ell(d, 392, 494, 34, 13, 18, fill=(250, 246, 230), outline=INK, width=3)
    circ(d, 362, 486, 8, fill=GOLD, outline=INK, width=2)

    # --- the cat, sitting on the table, pointing at the culprit ---
    cx, cy = 408, 408
    poly(d, [(cx - 52, cy + 96), (cx + 54, cy + 96), (cx + 40, cy + 6),
             (cx - 38, cy + 6)], fill=GREY, outline=INK, width=4)   # body
    line(d, [(cx - 46, cy + 88), (cx - 96, cy + 62), (cx - 104, cy + 6)],
         fill=GREY_D, width=17)                                      # tail
    line(d, [(cx - 46, cy + 88), (cx - 96, cy + 62), (cx - 104, cy + 6)],
         fill=GREY, width=11)
    poly(d, [(cx - 44, cy - 34), (cx - 40, cy - 88), (cx - 6, cy - 52)],
         fill=GREY, outline=INK, width=4)                           # ears
    poly(d, [(cx + 44, cy - 34), (cx + 40, cy - 88), (cx + 6, cy - 52)],
         fill=GREY, outline=INK, width=4)
    poly(d, [(cx - 36, cy - 44), (cx - 34, cy - 72), (cx - 14, cy - 50)],
         fill=(245, 170, 180))
    poly(d, [(cx + 36, cy - 44), (cx + 34, cy - 72), (cx + 14, cy - 50)],
         fill=(245, 170, 180))
    circ(d, cx, cy - 18, 52, fill=GREY, outline=INK, width=4)       # head
    for dx in (-26, 0, 26):                                         # stripes
        line(d, [(cx + dx, cy - 66), (cx + dx, cy - 48)], fill=GREY_D, width=6)
    # one eye serenely shut, the other open and side-eyeing the dog:
    # the cat knows exactly who did it
    arc(d, cx - 38, cy - 34, cx - 8, cy - 6, 200, 340, fill=INK, width=5)
    ell(d, cx + 10, cy - 34, cx + 40, cy - 8, fill=(255, 255, 255),
         outline=INK, width=4)
    circ(d, cx + 31, cy - 21, 8, fill=INK)
    circ(d, cx + 28, cy - 25, 3, fill=(255, 255, 255))
    line(d, [(cx + 8, cy - 38), (cx + 42, cy - 34)], fill=INK, width=5)
    poly(d, [(cx - 7, cy - 8), (cx + 7, cy - 8), (cx, cy + 2)], fill=(220, 110, 130),
         outline=INK, width=2)
    arc(d, cx - 20, cy - 4, cx + 2, cy + 16, 20, 150, fill=INK, width=4)
    arc(d, cx - 2, cy - 4, cx + 20, cy + 16, 30, 160, fill=INK, width=4)
    for sgn in (-1, 1):
        for dy in (-2, 8):
            line(d, [(cx + sgn * 30, cy + dy), (cx + sgn * 72, cy + dy - 6)],
                 fill=INK, width=3)
    # pointing foreleg, aimed straight at the dog, ink underlay first
    # so the accusation reads against the pale tablecloth
    line(d, [(cx + 34, cy + 44), (cx + 108, cy + 20)], fill=INK, width=27)
    line(d, [(cx + 34, cy + 44), (cx + 108, cy + 20)], fill=GREY, width=19)
    circ(d, cx + 114, cy + 18, 16, fill=GREY, outline=INK, width=4)
    line(d, [(cx + 124, cy + 14), (cx + 150, cy + 9)], fill=INK, width=14)
    line(d, [(cx + 124, cy + 14), (cx + 150, cy + 9)], fill=GREY, width=8)
    ell(d, cx - 44, cy + 84, cx - 6, cy + 104, fill=GREY, outline=INK, width=4)
    ell(d, cx + 8, cy + 84, cx + 46, cy + 104, fill=GREY, outline=INK, width=4)


def turkey_and_mess(d):
    # gravy puddle + scattered veg on the rug
    poly(d, blob_pts(452, 872, 196, 52, 0.16, 2), fill=GRAVY)
    poly(d, blob_pts(430, 862, 150, 38, 0.16, 5), fill=(146, 92, 48))
    # broken platter halves
    poly(d, [(262, 852), (430, 826), (446, 862), (300, 896), (258, 878)],
         fill=(245, 245, 250), outline=INK, width=4)
    poly(d, [(470, 830), (612, 842), (596, 884), (478, 872)],
         fill=(232, 236, 246), outline=INK, width=4)
    line(d, [(430, 826), (452, 848), (438, 864), (462, 884)], fill=INK, width=4)
    # the demolished turkey, on its back, one drumstick gone
    rot_ell(d, 448, 776, 158, 104, -8, fill=TURKEY, outline=INK, width=6)
    rot_ell(d, 420, 742, 104, 62, -14, fill=TURKEY_L)
    rot_ell(d, 478, 796, 92, 54, -6, fill=TURKEY_D)
    # crisped skin scoring on the near side
    for x, y in [(512, 826), (546, 800), (478, 844)]:
        arc(d, x - 24, y - 18, x + 24, y + 18, 30, 150, fill=TURKEY_D, width=6)
    # cavity + stuffing spilling
    rot_ell(d, 470, 748, 52, 34, -10, fill=(96, 48, 22), outline=INK, width=4)
    for x, y, r in [(452, 742, 15), (478, 736, 13), (492, 756, 12), (462, 762, 12)]:
        circ(d, x, y, r, fill=(226, 178, 106), outline=INK, width=2)
    # surviving drumstick, bone up
    line(d, [(352, 720), (300, 648)], fill=TURKEY_D, width=44)
    line(d, [(352, 720), (306, 656)], fill=TURKEY, width=34)
    line(d, [(300, 648), (282, 612)], fill=CREAM, width=15)
    circ(d, 272, 606, 15, fill=CREAM, outline=INK, width=3)
    circ(d, 292, 600, 15, fill=CREAM, outline=INK, width=3)
    # stub where the other drumstick was, bone snapped clean
    line(d, [(548, 716), (584, 676)], fill=TURKEY_D, width=38)
    line(d, [(548, 716), (578, 682)], fill=TURKEY, width=28)
    line(d, [(584, 676), (600, 654)], fill=CREAM, width=13)
    circ(d, 606, 648, 12, fill=CREAM, outline=INK, width=3)
    # holly sprig garnish, the only survivor of the presentation
    for dx, dy, a in [(-26, 0, -30), (26, 0, 30), (0, -20, 0)]:
        rot_ell(d, 448 + dx, 700 + dy, 30, 13, a, fill=GREEN,
                outline=INK, width=3)
    for dx, dy in [(-10, 6), (10, 6), (0, -8)]:
        circ(d, 448 + dx, 700 + dy, 10, fill=RED, outline=INK, width=2)
    # garnish chaos: peas, carrots, cranberries, a fork stuck in the rug
    for x, y in [(300, 902), (344, 920), (560, 908), (618, 886), (268, 828),
                 (640, 838), (398, 932), (512, 930)]:
        circ(d, x, y, 11, fill=(86, 168, 74), outline=INK, width=3)
        circ(d, x - 3, y - 4, 3, fill=(190, 230, 170))
    for x, y, a in [(286, 866, 24), (596, 922, -18), (656, 792, 40)]:
        rot_ell(d, x, y, 40, 13, a, fill=(240, 128, 44), outline=INK, width=3)
        line(d, [(x + 34 * math.cos(math.radians(a)),
                  y + 34 * math.sin(math.radians(a))),
                 (x + 56 * math.cos(math.radians(a)),
                  y + 56 * math.sin(math.radians(a)) - 8)], fill=GREEN, width=7)
    for x, y in [(330, 836), (580, 856), (626, 900), (250, 900)]:
        circ(d, x, y, 10, fill=RED, outline=INK, width=2)
    line(d, [(238, 760), (272, 824)], fill=(190, 196, 208), width=9)
    for dx in (-12, 0, 12):
        line(d, [(238 + dx, 760), (232 + dx, 726)], fill=(190, 196, 208), width=6)
    # broken plate shards + a rolling sprout
    poly(d, [(664, 906), (716, 890), (724, 920), (680, 932)], fill=(245, 245, 250),
         outline=INK, width=3)
    circ(d, 742, 928, 17, fill=(110, 180, 90), outline=INK, width=3)
    arc(d, 730, 916, 754, 940, 40, 300, fill=GREEN_D, width=3)


def dog(d):
    cx = 796
    # tail, tinsel wrapped, thumping guiltily
    line(d, [(cx + 128, 842), (cx + 196, 800), (cx + 188, 724)],
         fill=DOG_D, width=40)
    line(d, [(cx + 128, 842), (cx + 196, 800), (cx + 188, 724)],
         fill=DOG, width=30)
    for x, y in [(cx + 176, 788), (cx + 192, 752), (cx + 188, 718)]:
        circ(d, x, y, 9, fill=GOLD, outline=INK, width=2)
    # haunches + body
    ell(d, cx - 178, 736, cx - 40, 918, fill=DOG, outline=INK, width=6)
    ell(d, cx + 40, 736, cx + 178, 918, fill=DOG, outline=INK, width=6)
    poly(d, [(cx - 138, 916), (cx + 138, 916), (cx + 104, 560), (cx - 104, 560)],
         fill=DOG, outline=INK, width=6)
    ell(d, cx - 84, 626, cx + 84, 912, fill=DOG_L)          # belly
    # front legs; right paw planted in cranberry sauce
    for sgn in (-1, 1):
        poly(d, [(cx + sgn * 96 - 30, 916), (cx + sgn * 96 + 30, 916),
                 (cx + sgn * 84 + 24, 700), (cx + sgn * 84 - 24, 700)],
             fill=DOG, outline=INK, width=5)
        line(d, [(cx + sgn * 96 - 22, 724), (cx + sgn * 96 - 26, 884)],
             fill=DOG_D, width=6)
        ell(d, cx + sgn * 96 - 52, 888, cx + sgn * 96 + 52, 938,
            fill=DOG_L, outline=INK, width=5)
        for dx in (-26, 0, 26):
            line(d, [(cx + sgn * 96 + dx, 906), (cx + sgn * 96 + dx, 928)],
                 fill=INK, width=4)
    poly(d, blob_pts(cx + 96, 930, 56, 15, 0.25, 6), fill=RED)  # sauce puddle
    paw(d, cx + 96, 912, 24, 8, RED_D)                      # sauce on the paw
    # raised left paw: "who, me?" wave, drumstick hidden behind it
    line(d, [(cx - 118, 640), (cx - 196, 540)], fill=DOG, width=52)
    line(d, [(cx - 118, 640), (cx - 196, 540)], fill=INK, width=3)
    # the missing drumstick, clutched behind the raised paw
    line(d, [(cx - 214, 520), (cx - 262, 446)], fill=TURKEY_D, width=46)
    line(d, [(cx - 214, 520), (cx - 256, 454)], fill=TURKEY, width=36)
    line(d, [(cx - 262, 446), (cx - 282, 410)], fill=CREAM, width=15)
    circ(d, cx - 292, 404, 15, fill=CREAM, outline=INK, width=3)
    circ(d, cx - 272, 396, 15, fill=CREAM, outline=INK, width=3)
    circ(d, cx - 202, 524, 46, fill=DOG_L, outline=INK, width=6)
    for dx, dy in [(-30, -26), (0, -36), (30, -26)]:
        circ(d, cx - 202 + dx, 524 + dy, 15, fill=DOG_L, outline=INK, width=4)
    paw(d, cx - 202, 532, 30, -14, (196, 120, 110))         # pink pads
    # Christmas collar with bells
    arc(d, cx - 118, 512, cx + 118, 640, 18, 162, fill=RED, width=30)
    arc(d, cx - 118, 512, cx + 118, 640, 18, 162, fill=INK, width=3)
    for x, y in [(cx - 78, 596), (cx, 618), (cx + 78, 596)]:
        circ(d, x, y, 17, fill=GOLD, outline=INK, width=3)
        line(d, [(x - 12, y + 4), (x + 12, y + 4)], fill=INK, width=3)
    # ---- head ----
    # ears flattened sideways in guilt
    rot_ell(d, cx - 168, 372, 118, 52, 38, fill=EAR, outline=INK, width=6)
    rot_ell(d, cx + 168, 372, 118, 52, -38, fill=EAR, outline=INK, width=6)
    rot_ell(d, cx - 176, 384, 84, 32, 38, fill=(160, 98, 56))
    rot_ell(d, cx + 176, 384, 84, 32, -38, fill=(160, 98, 56))
    ell(d, cx - 168, 196, cx + 168, 572, fill=DOG, outline=INK, width=7)
    ell(d, cx - 150, 300, cx - 60, 470, fill=DOG_L)         # cheek light
    # white forehead blaze
    poly(d, [(cx - 30, 208), (cx + 30, 208), (cx + 16, 330), (cx - 16, 330)],
         fill=CREAM)
    # crooked halo, held on by sheer optimism
    rot_ell(d, cx + 26, 150, 92, 26, -13, outline=(120, 84, 10), width=17)
    rot_ell(d, cx + 26, 150, 92, 26, -13, outline=GOLD, width=11)
    line(d, [(cx + 6, 172), (cx - 2, 204)], fill=(120, 84, 10), width=4)
    # worried guilty eyebrows: inner ends lifted, outer ends drooping,
    # deliberately uneven so the "innocent" act looks performed
    line(d, [(cx - 122, 292), (cx - 84, 268), (cx - 38, 258)], fill=INK, width=12)
    line(d, [(cx + 38, 252), (cx + 84, 264), (cx + 122, 288)], fill=INK, width=12)
    # huge shifty eyes, pupils slid hard toward the cat it is blaming,
    # with a drooping upper lid on the far eye for extra panic
    for sgn in (-1, 1):
        ex = cx + sgn * 74
        ell(d, ex - 52, 300, ex + 52, 424, fill=(255, 255, 255),
             outline=INK, width=6)
        circ(d, ex - 30, 352, 27, fill=(52, 32, 20))
        circ(d, ex - 30, 352, 15, fill=(18, 12, 10))
        circ(d, ex - 39, 342, 8, fill=(255, 255, 255))
        circ(d, ex - 20, 364, 4, fill=(255, 255, 255))
        arc(d, ex - 52, 300, ex + 52, 424, 200, 340, fill=INK, width=7)
        arc(d, ex - 42, 386, ex + 42, 438, 25, 155, fill=(172, 108, 54), width=5)
    poly(d, [(cx + 24, 302), (cx + 124, 310), (cx + 118, 344),
             (cx + 66, 330), (cx + 28, 340)], fill=DOG)
    line(d, [(cx + 28, 340), (cx + 66, 330), (cx + 118, 344)], fill=INK, width=6)
    # muzzle
    ell(d, cx - 108, 414, cx + 108, 566, fill=CREAM, outline=INK, width=5)
    ell(d, cx - 46, 414, cx + 46, 478, fill=(38, 26, 24), outline=INK, width=4)
    ell(d, cx - 30, 424, cx - 2, 444, fill=(110, 92, 92))
    line(d, [(cx, 478), (cx, 502)], fill=INK, width=5)
    # forced innocent grin: a wobbly clenched smile, narrower and
    # lopsided, with only a few tooth seams so it reads as a grimace
    # rather than a barred window; one corner trembles upward
    poly(d, [(cx - 72, 508), (cx - 38, 498), (cx + 8, 502), (cx + 52, 496),
             (cx + 80, 506), (cx + 68, 536), (cx + 24, 548), (cx - 30, 546),
             (cx - 66, 534)], fill=(255, 255, 255), outline=INK, width=5)
    line(d, [(cx - 66, 524), (cx - 24, 519), (cx + 28, 521), (cx + 72, 515)],
         fill=(150, 116, 96), width=3)
    for dx, dy in [(-38, 500), (2, 503), (42, 499)]:
        line(d, [(cx + dx, dy), (cx + dx - 3, 543)], fill=(120, 92, 78), width=3)
    arc(d, cx - 104, 470, cx - 62, 530, 90, 230, fill=INK, width=6)
    arc(d, cx + 62, 470, cx + 104, 530, 310, 90, fill=INK, width=6)
    line(d, [(cx + 84, 500), (cx + 98, 490)], fill=INK, width=5)
    line(d, [(cx + 88, 514), (cx + 104, 510)], fill=INK, width=4)
    # gravy on the chin in two glossy smears with a highlight, one
    # drip mid-fall onto the collar bell
    poly(d, blob_pts(cx - 56, 560, 36, 13, 0.22, 3), fill=GRAVY)
    poly(d, blob_pts(cx + 60, 556, 30, 12, 0.22, 7), fill=GRAVY)
    line(d, [(cx - 72, 556), (cx - 44, 552)], fill=(196, 132, 74), width=5)
    line(d, [(cx + 30, 554), (cx + 30, 594)], fill=GRAVY, width=11)
    circ(d, cx + 30, 604, 10, fill=GRAVY)
    circ(d, cx + 26, 600, 3, fill=(220, 160, 100))
    # cranberry sauce wiped across one cheek: a flat glossy smear
    # with no drip, so it cannot be mistaken for a wound
    rot_ell(d, cx + 122, 454, 30, 13, -14, fill=RED)
    line(d, [(cx + 104, 448), (cx + 128, 442)], fill=(240, 120, 120), width=5)
    circ(d, cx + 146, 466, 5, fill=RED)
    # sweat drops of panic
    for x, y in [(cx - 186, 268), (cx + 192, 300), (cx - 168, 208)]:
        poly(d, [(x, y - 26), (x + 15, y + 10), (x - 15, y + 10)],
             fill=(140, 205, 245), outline=INK, width=3)
        circ(d, x, y + 8, 13, fill=(140, 205, 245), outline=INK, width=3)


def foreground(d):
    # gravy paw-print trail across the rug: turkey -> dog, the
    # smoking gun, pale and large enough that each pad and toe
    # reads as a paw print against the red rug
    paw(d, 512, 900, 32, 78, (250, 216, 156), outline=(110, 62, 30))
    paw(d, 592, 928, 33, 84, (250, 216, 156), outline=(110, 62, 30))
    paw(d, 668, 896, 32, 72, (250, 216, 156), outline=(110, 62, 30))
    # caption ribbon
    rrect(d, 252, 952, 772, 1014, 30, fill=CREAM, outline=INK, width=5)
    poly(d, [(252, 966), (206, 952), (222, 1000), (252, 1002)], fill=RED,
         outline=INK, width=4)
    poly(d, [(772, 966), (818, 952), (802, 1000), (772, 1002)], fill=RED,
         outline=INK, width=4)
    text = "IT WAS THE CAT."
    f = font(46)
    tw = d.textlength(text, font=f) / S
    d.text((sc(512 - tw / 2), sc(960)), text, font=f, fill=INK)


def main():
    img = Image.new("RGB", (W * S, H * S), WALL_BOT)
    d = ImageDraw.Draw(img)
    room(d)
    tree(d)
    table_and_cat(d)
    turkey_and_mess(d)
    dog(d)
    foreground(d)
    img = img.resize((OUT, OUT), Image.LANCZOS)

    written = []
    for path in ("output/entry.png", "/output/entry.png"):
        try:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            img.save(path, "PNG", optimize=True)
            written.append(path)
        except OSError:
            pass
    if not written:
        raise SystemExit("could not write entry.png anywhere")
    for path in written:
        with Image.open(path) as check:
            assert check.size == (OUT, OUT), check.size
        size = os.path.getsize(path)
        assert size <= MAX_BYTES, size
        print(f"{path}: {OUT}x{OUT}, {size} bytes")


if __name__ == "__main__":
    main()
