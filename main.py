"""Wordless picture: Santa's reindeer caught napping in the sleigh.

Draws one 1024x1024 PNG to /output/entry.png with Pillow shapes only.
Faceless reindeer curled asleep inside the waiting sleigh, head on the
gift sack, blanket pulled up, harness half on: one bell strap across
the body, its mate dangling unbuckled over the sleigh side, and the
empty traces drooping into the snow. No words anywhere.
"""

import math
import os
import random

from PIL import Image, ImageDraw

S = 2  # supersample, downscaled at the end for clean edges
W = 1024 * S


def p(points):
    return [(x * S, y * S) for x, y in points]


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def line(d, points, fill, width):
    d.line(p(points), fill=fill, width=width * S, joint="curve")
    for x, y in (points[0], points[-1]):
        r = width * S / 2
        d.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=fill)


def ellipse_rot(base, cx, cy, rx, ry, angle, fill):
    layer = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), fill=fill)
    layer = layer.rotate(angle, resample=Image.BICUBIC, center=(cx * S, cy * S))
    base.alpha_composite(layer)


def curve_points(x0, y0, x1, y1, sag, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        x = x0 + (x1 - x0) * t
        y = y0 + (y1 - y0) * t + sag * 4 * t * (1 - t)
        pts.append((x, y))
    return pts


def main():
    rng = random.Random(20261220)
    img = Image.new("RGBA", (W, W), (16, 28, 66, 255))
    d = ImageDraw.Draw(img, "RGBA")

    # Night sky gradient
    for y in range(1024):
        t = y / 1024
        r = int(13 + 26 * t)
        g = int(24 + 44 * t)
        b = int(64 + 62 * t)
        d.line([(0, y * S), (W, y * S)], fill=(r, g, b, 255), width=S)

    # Stars
    for _ in range(150):
        x, y = rng.uniform(10, 1014), rng.uniform(10, 640)
        r = rng.uniform(1.2, 3.4)
        a = rng.randint(110, 255)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 246, 214, a))
    for x, y, r in [(120, 110, 13), (620, 84, 11), (470, 190, 9), (905, 330, 10)]:
        line(d, [(x - r, y), (x + r, y)], (255, 240, 190, 220), 3)
        line(d, [(x, y - r), (x, y + r)], (255, 240, 190, 220), 3)

    # Moon with a soft halo, top right
    for r, a in [(112, 22), (92, 34), (78, 48)]:
        d.ellipse(box(852 - r, 148 - r, 852 + r, 148 + r), fill=(255, 238, 180, a))
    d.ellipse(box(852 - 68, 148 - 68, 852 + 68, 148 + 68), fill=(252, 240, 196, 255))
    for x, y, r in [(830, 124, 12), (878, 168, 9), (848, 186, 7), (886, 116, 6)]:
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(238, 220, 168, 255))

    # Pine silhouettes at the edges
    def pine(cx, base_y, h, color):
        w = h * 0.34
        for i in range(3):
            ty = base_y - h + i * h * 0.30
            by = ty + h * 0.46
            ww = w * (0.55 + 0.24 * i)
            d.polygon(p([(cx, ty), (cx - ww, by), (cx + ww, by)]), fill=color)
        d.rectangle(box(cx - 9, base_y - 6, cx + 9, base_y + 26), fill=color)

    pine(58, 800, 430, (18, 52, 58, 255))
    pine(140, 812, 300, (22, 64, 70, 255))
    pine(972, 806, 390, (18, 52, 58, 255))
    pine(902, 820, 260, (22, 64, 70, 255))

    # Snow ground
    d.polygon(p([(0, 796), (240, 758), (560, 782), (820, 756), (1024, 788),
                 (1024, 1024), (0, 1024)]), fill=(238, 244, 252, 255))
    d.polygon(p([(0, 880), (340, 846), (720, 872), (1024, 850),
                 (1024, 1024), (0, 1024)]), fill=(222, 233, 248, 255))
    for _ in range(90):
        x, y = rng.uniform(8, 1016), rng.uniform(790, 1010)
        r = rng.uniform(1.4, 3.2)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 255, 255, 200))

    # Empty traces drooping from the sleigh front into the snow:
    # nobody is hitched up, the sleigh is waiting.
    line(d, curve_points(838, 640, 986, 842, 66), (122, 72, 34, 255), 11)
    line(d, curve_points(824, 676, 934, 858, 58), (146, 90, 42, 255), 11)
    d.ellipse(box(972, 830, 998, 856), outline=(212, 160, 52, 255), width=7 * S)
    d.ellipse(box(920, 846, 946, 872), outline=(212, 160, 52, 255), width=7 * S)

    # Sleigh runners and struts (gold)
    line(d, [(196, 876), (700, 876), (812, 862), (880, 812), (896, 752)],
         (212, 160, 52, 255), 17)
    line(d, [(252, 874), (286, 796)], (190, 138, 44, 255), 15)
    line(d, [(560, 874), (576, 796)], (190, 138, 44, 255), 15)
    line(d, [(770, 856), (742, 788)], (190, 138, 44, 255), 15)

    # Gift sack pillow at the back of the sleigh, gifts peeking out
    d.rounded_rectangle(box(206, 408, 300, 516), radius=14 * S, fill=(46, 110, 178, 255))
    line(d, [(253, 408), (253, 516)], (250, 205, 92, 255), 12)
    line(d, [(206, 462), (300, 462)], (250, 205, 92, 255), 12)
    d.rounded_rectangle(box(296, 392, 386, 492), radius=14 * S, fill=(196, 52, 64, 255))
    line(d, [(341, 392), (341, 492)], (250, 205, 92, 255), 12)
    ellipse_rot(img, 340, 556, 150, 126, 8, (34, 116, 72, 255))
    d = ImageDraw.Draw(img, "RGBA")
    ellipse_rot(img, 312, 528, 106, 84, 8, (44, 138, 86, 255))
    d = ImageDraw.Draw(img, "RGBA")
    line(d, [(300, 486), (352, 512), (408, 490)], (24, 88, 54, 255), 13)

    # Reindeer body curled up inside the sleigh, spilling over the rim
    brown = (156, 92, 46, 255)
    brown_dark = (128, 72, 34, 255)
    cream = (238, 206, 160, 255)
    ellipse_rot(img, 600, 548, 252, 148, -6, brown)
    d = ImageDraw.Draw(img, "RGBA")
    ellipse_rot(img, 618, 592, 196, 104, -6, (172, 106, 56, 255))
    d = ImageDraw.Draw(img, "RGBA")
    # Haunch curve and tucked hind leg
    d.arc(box(636, 452, 876, 692), start=300, end=120, fill=brown_dark, width=13 * S)
    ellipse_rot(img, 742, 640, 96, 44, 18, brown_dark)
    d = ImageDraw.Draw(img, "RGBA")

    # Neck sweeping down to the sack pillow
    line(d, [(470, 500), (408, 478), (356, 476)], brown, 108)
    # Head resting sideways on the sack, faceless: no eye, nose or mouth
    ellipse_rot(img, 318, 472, 112, 82, 14, brown)
    d = ImageDraw.Draw(img, "RGBA")
    ellipse_rot(img, 248, 506, 54, 38, 24, cream)  # plain muzzle, no nostril
    d = ImageDraw.Draw(img, "RGBA")
    ellipse_rot(img, 330, 442, 76, 52, 14, (172, 106, 56, 255))
    d = ImageDraw.Draw(img, "RGBA")

    # Big antlers rising from the sleeping head
    antler = (216, 178, 120, 255)
    line(d, [(356, 404), (372, 318), (398, 238), (438, 172)], antler, 21)
    line(d, [(380, 300), (330, 252), (292, 196)], antler, 16)
    line(d, [(404, 232), (470, 196), (528, 188)], antler, 15)
    line(d, [(372, 318), (438, 288), (492, 292)], antler, 14)
    line(d, [(300, 410), (292, 322), (272, 244), (232, 184)], antler, 19)
    line(d, [(288, 310), (228, 272), (178, 230)], antler, 15)
    line(d, [(274, 240), (206, 224), (152, 232)], antler, 14)
    # Santa hat flopped over one antler, pom-pom dangling
    d.polygon(p([(398, 252), (470, 300), (540, 330), (470, 356), (410, 318)]),
              fill=(196, 40, 48, 255))
    line(d, [(402, 258), (414, 322)], (250, 246, 238, 255), 26)
    d.ellipse(box(522, 312, 574, 364), fill=(250, 246, 238, 255))

    # Checkered blanket pulled over the rear half of the body, grid clipped
    blanket = [(590, 446), (660, 414), (770, 420), (840, 484), (852, 606),
               (760, 672), (612, 668), (552, 552)]
    bl = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bl)
    bd.polygon(p(blanket), fill=(178, 44, 52, 255))
    for i in range(6):
        x = 570 + i * 56
        bd.line(p([(x, 408), (x + 30, 680)]), fill=(238, 222, 196, 170), width=15 * S)
    for i in range(5):
        y = 440 + i * 56
        bd.line(p([(540, y), (866, y - 22)]), fill=(238, 222, 196, 170), width=15 * S)
    mask = Image.new("L", (W, W), 0)
    ImageDraw.Draw(mask).polygon(p(blanket), fill=255)
    bl.putalpha(mask)
    img.alpha_composite(bl)
    d = ImageDraw.Draw(img, "RGBA")
    line(d, blanket + [blanket[0]], (146, 32, 40, 255), 10)

    # Harness half on: one bell strap across the chest...
    line(d, [(492, 428), (540, 540), (566, 656)], (140, 34, 40, 255), 34)
    for x, y in [(506, 470), (526, 530), (546, 592), (560, 642)]:
        d.ellipse(box(x - 21, y - 21, x + 21, y + 21), fill=(246, 196, 66, 255))
        d.ellipse(box(x - 21, y - 21, x + 21, y + 21),
                  outline=(196, 140, 30, 255), width=5 * S)
        line(d, [(x - 13, y + 8), (x + 13, y + 8)], (150, 100, 20, 255), 6)

    # Sleigh body in front, deep red with a gold rim and trim
    d.polygon(p([(196, 612), (806, 612), (862, 560), (884, 640), (846, 768),
                 (742, 806), (300, 806), (214, 748), (186, 664)]),
              fill=(178, 34, 44, 255))
    d.polygon(p([(196, 612), (806, 612), (862, 560), (876, 612), (820, 664),
                 (214, 664), (186, 664)]), fill=(204, 52, 60, 255))
    line(d, [(190, 618), (812, 618), (866, 562)], (246, 196, 66, 255), 15)
    line(d, [(228, 742), (820, 742)], (246, 196, 66, 200), 9)
    for x in range(300, 800, 92):
        d.ellipse(box(x - 13, 700 - 13, x + 13, 700 + 13), fill=(246, 196, 66, 255))
    # Curled prow scroll at the front
    d.arc(box(806, 508, 906, 608), start=90, end=430, fill=(212, 160, 52, 255),
          width=19 * S)
    d.ellipse(box(840, 540, 872, 572), fill=(246, 196, 66, 255))

    # Front leg draped over the sleigh side, hoof dangling, fully out cold
    line(d, [(520, 640), (512, 736), (522, 812)], brown, 56)
    ellipse_rot(img, 526, 830, 34, 22, 8, (66, 42, 28, 255))
    d = ImageDraw.Draw(img, "RGBA")
    line(d, [(526, 812), (526, 848)], (40, 26, 18, 255), 7)

    # ...and its mate dangling unbuckled over the side, bell swinging free
    line(d, curve_points(612, 622, 664, 812, -34), (140, 34, 40, 255), 30)
    d.rounded_rectangle(box(626, 790, 692, 852), radius=10 * S,
                        outline=(246, 196, 66, 255), width=11 * S)
    d.ellipse(box(678, 838, 728, 888), fill=(246, 196, 66, 255))
    d.ellipse(box(678, 838, 728, 888), outline=(196, 140, 30, 255), width=5 * S)
    line(d, [(690, 872), (716, 872)], (150, 100, 20, 255), 6)

    # Warm lantern hanging on the prow, still lit, still waiting
    line(d, [(880, 612), (880, 632)], (90, 58, 30, 255), 8)
    d.rounded_rectangle(box(858, 636, 902, 700), radius=12 * S,
                        fill=(255, 214, 110, 255), outline=(120, 76, 34, 255),
                        width=8 * S)
    d.ellipse(box(870, 652, 890, 686), fill=(255, 244, 196, 255))

    # Breath bubbles rising from the muzzle: asleep, wordlessly
    for x, y, r, a in [(196, 486, 17, 190), (162, 440, 24, 160), (118, 384, 33, 130)]:
        d.ellipse(box(x - r, y - r, x + r, y + r),
                  fill=(226, 240, 252, a), outline=(255, 255, 255, 220),
                  width=5 * S)

    # Falling snow over everything
    for _ in range(130):
        x, y = rng.uniform(6, 1018), rng.uniform(6, 1018)
        r = rng.uniform(2.0, 5.2)
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=(255, 255, 255, 215))

    out = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    os.makedirs("/output", exist_ok=True)
    out.save("/output/entry.png", optimize=True)


if __name__ == "__main__":
    main()
