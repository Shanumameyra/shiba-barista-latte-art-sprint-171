#!/usr/bin/env python3
"""Shiba Barista Latte Art Sprint - deterministic offline illustration.

Draws a focused Shiba Inu barista pouring latte art into a ceramic cup
with Pillow only. Rendered at 2x and downscaled for smooth edges.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2
W = H = 1024


def P(v):
    return int(round(v * S))


def pts(seq):
    return [(P(x), P(y)) for x, y in seq]


def box(x0, y0, x1, y1):
    return [P(x0), P(y0), P(x1), P(y1)]


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for n in names:
        try:
            return ImageFont.truetype(n, P(size))
        except OSError:
            pass
    return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def bez(p0, p1, p2, p3, n=48):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append((
            u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0],
            u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1],
        ))
    return out


def thick(d, seq, color, width, joint="curve"):
    d.line(pts(seq), fill=color, width=P(width), joint=joint)
    for x, y in (seq[0], seq[-1]):
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=color)


def ellipse_rot(base, cx, cy, rx, ry, angle, color):
    """Draw a rotated ellipse on its own layer and paste it."""
    pad = int(max(rx, ry) + 4)
    layer = Image.new("RGBA", (P(pad * 2), P(pad * 2)), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(pad - rx, pad - ry, pad + rx, pad + ry), fill=color)
    layer = layer.rotate(angle, resample=Image.BICUBIC, expand=False)
    base.alpha_composite(layer, (P(cx - pad), P(cy - pad)))


def heart(d, cx, cy, r, color):
    d.ellipse(box(cx - r, cy - r * 0.75, cx, cy + r * 0.25), fill=color)
    d.ellipse(box(cx, cy - r * 0.75, cx + r, cy + r * 0.25), fill=color)
    d.polygon(pts([(cx - r * 0.92, cy - r * 0.05), (cx + r * 0.92, cy - r * 0.05),
                   (cx, cy + r * 1.05)]), fill=color)


def sparkle(d, cx, cy, r, color):
    d.polygon(pts([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22),
                   (cx + r, cy), (cx + r * 0.22, cy + r * 0.22),
                   (cx, cy + r), (cx - r * 0.22, cy + r * 0.22),
                   (cx - r, cy), (cx - r * 0.22, cy - r * 0.22)]), fill=color)


INK = (74, 44, 28)
ORANGE = (222, 133, 55)
ORANGE_D = (190, 102, 38)
CREAM = (255, 240, 214)
CREAM_D = (244, 214, 168)
TEAL = (28, 110, 108)
TEAL_D = (18, 82, 84)
RED = (196, 62, 52)


def background(img, d):
    # warm wall gradient
    for y in range(H):
        t = y / H
        c = lerp((255, 236, 205), (247, 196, 142), t)
        d.line([(0, P(y)), (P(W), P(y))], fill=c, width=P(2))
    # soft sun glow upper right
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse(box(560, -260, 1240, 420), fill=(255, 214, 150, 110))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(P(60))))
    d = ImageDraw.Draw(img)
    # wall tiles / panels
    for x in range(64, W, 128):
        d.line(pts([(x, 0), (x, 720)]), fill=(240, 204, 158), width=P(3))
    d.line(pts([(0, 712), (W, 712)]), fill=(226, 176, 122), width=P(5))

    # chalk menu board, top left
    d.rounded_rectangle(box(44, 52, 330, 322), radius=P(18), fill=(43, 72, 66),
                        outline=(120, 76, 42), width=P(12))
    d.text((P(187), P(96)), "MENU", font=font(34), fill=(255, 240, 200), anchor="mm")
    d.line(pts([(84, 126), (290, 126)]), fill=(255, 240, 200), width=P(3))
    items = [("pup cup", "3"), ("latte", "5"), ("focus", "free")]
    for i, (name, price) in enumerate(items):
        y = 162 + i * 52
        d.text((P(74), P(y)), name, font=font(26, bold=False),
               fill=(235, 245, 235), anchor="lm")
        d.text((P(206), P(y)), price, font=font(26), fill=(255, 214, 140), anchor="rm")
    # chalk underline flourish under the last item
    thick(d, bez((74, 296), (120, 306), (170, 306), (206, 296)),
          (255, 214, 140), 4)

    # wooden cafe sign, top right
    d.rounded_rectangle(box(668, 54, 980, 150), radius=P(16), fill=(122, 76, 42),
                        outline=(92, 54, 28), width=P(6))
    d.rounded_rectangle(box(682, 66, 966, 138), radius=P(12),
                        outline=(255, 220, 170), width=P(3))
    d.text((P(824), P(102)), "SHIBA CAFÉ", font=font(42),
           fill=(255, 238, 205), anchor="mm")

    # hanging lamps
    for cx in (628,):
        d.line(pts([(cx, 0), (cx, 78)]), fill=INK, width=P(5))
        d.polygon(pts([(cx - 52, 132), (cx + 52, 132), (cx + 24, 76), (cx - 24, 76)]),
                  fill=TEAL_D)
        d.ellipse(box(cx - 20, 118, cx + 20, 152), fill=(255, 214, 120))
        halo = Image.new("RGBA", img.size, (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        hd.ellipse(box(cx - 95, 55, cx + 95, 245), fill=(255, 205, 110, 55))
        img.alpha_composite(halo.filter(ImageFilter.GaussianBlur(P(28))))
    d = ImageDraw.Draw(img)

    # shelf with jars behind, right
    d.rectangle(box(700, 330, 992, 348), fill=(140, 90, 50))
    for i, (jx, col) in enumerate([(724, (176, 108, 58)), (806, (120, 74, 40)),
                                   (888, (196, 140, 80))]):
        d.rounded_rectangle(box(jx, 252, jx + 66, 332), radius=P(10),
                            fill=(245, 232, 210), outline=(170, 130, 90), width=P(3))
        d.rounded_rectangle(box(jx + 6, 282, jx + 60, 326), radius=P(8), fill=col)
        d.rectangle(box(jx + 4, 240, jx + 62, 256), fill=TEAL_D)
    # short bunting strand, clear of the sign and lamps
    cols = [RED, (240, 170, 60), TEAL, (240, 120, 90)]
    rope = bez((338, 24), (410, 60), (480, 60), (548, 20), 40)
    thick(d, rope, (150, 105, 65), 4)
    for i in range(5):
        x, y = rope[4 + i * 6]
        d.polygon(pts([(x - 17, y), (x + 17, y), (x, y + 36)]), fill=cols[i % 4])
    return d


def counter(img, d):
    # counter front + top
    d.rectangle(box(0, 736, W, H), fill=(146, 92, 52))
    for x in range(0, W, 170):
        d.line(pts([(x, 770), (x, H)]), fill=(126, 76, 42), width=P(5))
    d.rectangle(box(0, 706, W, 742), fill=(186, 128, 74))
    d.rectangle(box(0, 706, W, 718), fill=(214, 160, 102))
    # scattered coffee beans on the counter top
    for bx, by, ang in [(120, 730, 25), (172, 722, -30), (520, 730, 40),
                        (880, 726, -20), (940, 734, 35)]:
        ellipse_rot(img, bx, by, 15, 10, ang, (92, 54, 30))
        d = ImageDraw.Draw(img)
        a = math.radians(ang)
        thick(d, [(bx - 11 * math.cos(a), by + 11 * math.sin(a)),
                  (bx + 11 * math.cos(a), by - 11 * math.sin(a))],
              (60, 34, 18), 3)
    return d


def shiba(img, d):
    # tail curl peeking left of body
    thick(d, bez((258, 660), (150, 650), (128, 540), (196, 500)), ORANGE, 64)
    thick(d, bez((196, 500), (226, 478), (258, 500), (252, 540)), CREAM, 44)
    # torso (shirt) behind counter
    d.rounded_rectangle(box(238, 470, 580, 780), radius=P(90), fill=(250, 246, 236))
    # apron
    d.polygon(pts([(312, 520), (512, 520), (552, 780), (272, 780)]), fill=TEAL)
    d.polygon(pts([(312, 520), (512, 520), (524, 610), (300, 610)]), fill=TEAL_D)
    d.line(pts([(330, 520), (352, 452)]), fill=TEAL_D, width=P(20))
    d.line(pts([(494, 520), (472, 452)]), fill=TEAL_D, width=P(20))
    # apron pocket with a tiny paw print
    d.rounded_rectangle(box(356, 648, 470, 736), radius=P(14),
                        outline=(255, 240, 214), width=P(5))
    d.ellipse(box(392, 690, 434, 722), fill=CREAM)
    for dx, dy in [(-30, -14), (-11, -24), (10, -24), (29, -14)]:
        d.ellipse(box(413 + dx - 8, 694 + dy - 7, 413 + dx + 8, 694 + dy + 7),
                  fill=CREAM)
    # name tag
    d.rounded_rectangle(box(326, 556, 406, 596), radius=P(8), fill=(255, 226, 160))
    d.text((P(366), P(577)), "MOMO", font=font(24), fill=INK, anchor="mm")
    # red neckerchief
    d.polygon(pts([(330, 470), (496, 470), (413, 556)]), fill=RED)
    d.ellipse(box(388, 452, 438, 494), fill=(168, 46, 40))

    # ears
    d.polygon(pts([(268, 300), (252, 128), (392, 212)]), fill=ORANGE_D)
    d.polygon(pts([(552, 300), (570, 128), (430, 212)]), fill=ORANGE_D)
    d.polygon(pts([(286, 272), (280, 176), (358, 224)]), fill=(250, 190, 150))
    d.polygon(pts([(534, 272), (542, 176), (464, 224)]), fill=(250, 190, 150))

    # head
    d.ellipse(box(222, 188, 600, 540), fill=ORANGE)
    # cream cheeks / muzzle mask (classic shiba urajiro)
    d.ellipse(box(262, 330, 560, 545), fill=CREAM)
    d.ellipse(box(222, 300, 380, 500), fill=CREAM)
    d.ellipse(box(442, 300, 600, 500), fill=CREAM)
    d.ellipse(box(292, 200, 530, 400), fill=ORANGE)  # orange cap of head back on top
    # forehead cream blaze between eyes
    d.polygon(pts([(392, 250), (432, 250), (420, 360), (404, 360)]), fill=CREAM)

    # barista cap, tilted
    cap = Image.new("RGBA", img.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(cap)
    cd.pieslice(box(300, 118, 540, 300), start=180, end=360, fill=TEAL)
    cd.rounded_rectangle(box(282, 198, 558, 238), radius=P(20), fill=TEAL_D)
    cd.ellipse(box(398, 108, 442, 146), fill=RED)
    cap = cap.rotate(6, resample=Image.BICUBIC, center=(P(411), P(220)))
    img.alpha_composite(cap)
    d = ImageDraw.Draw(img)
    # tiny paw badge on cap
    d.ellipse(box(398, 196, 426, 220), fill=CREAM)
    for dx, dy in [(-20, -10), (-7, -17), (7, -17), (20, -10)]:
        d.ellipse(box(412 + dx - 5, 200 + dy - 5, 412 + dx + 5, 200 + dy + 5),
                  fill=CREAM)

    # focused eyebrows, angled down toward the cup (to the right/down)
    thick(d, [(300, 322), (366, 340)], INK, 13)
    thick(d, [(458, 340), (524, 322)], INK, 13)
    # eyes looking down-right at the pour
    for ex in (334, 490):
        d.ellipse(box(ex - 27, 352, ex + 27, 408), fill=(255, 255, 255))
        d.ellipse(box(ex - 4, 366, ex + 30, 406), fill=(52, 32, 20))
        d.ellipse(box(ex + 8, 372, ex + 20, 386), fill=(255, 255, 255))
        d.arc(box(ex - 27, 348, ex + 27, 410), start=180, end=350, fill=INK, width=P(6))
    # cream brow dots (shiba markings)
    d.ellipse(box(312, 306, 356, 330), fill=CREAM)
    d.ellipse(box(468, 306, 512, 330), fill=CREAM)
    thick(d, [(300, 318), (366, 336)], INK, 12)
    thick(d, [(458, 336), (524, 318)], INK, 12)

    # nose + muzzle
    d.ellipse(box(372, 428, 452, 478), fill=(58, 36, 26))
    d.ellipse(box(388, 436, 416, 452), fill=(150, 110, 95))
    thick(d, [(412, 476), (412, 496)], INK, 6)
    d.arc(box(368, 462, 412, 512), start=20, end=150, fill=INK, width=P(6))
    d.arc(box(412, 462, 456, 512), start=30, end=160, fill=INK, width=P(6))
    # tongue poking out sideways: peak concentration
    d.rounded_rectangle(box(440, 486, 500, 534), radius=P(22), fill=(244, 130, 140),
                        outline=(205, 92, 105), width=P(4))
    thick(d, [(470, 494), (470, 522)], (205, 92, 105), 4)
    # blush
    for bx in (282, 542):
        blush = Image.new("RGBA", img.size, (0, 0, 0, 0))
        bd = ImageDraw.Draw(blush)
        bd.ellipse(box(bx - 34, 428, bx + 34, 468), fill=(248, 150, 120, 110))
        img.alpha_composite(blush.filter(ImageFilter.GaussianBlur(P(10))))
    d = ImageDraw.Draw(img)
    # one bead of sweat: the sprint is real
    d.polygon(pts([(586, 300), (566, 344), (606, 344)]), fill=(140, 200, 235))
    d.ellipse(box(566, 330, 606, 366), fill=(140, 200, 235))
    d.ellipse(box(576, 338, 590, 354), fill=(220, 242, 252))
    return d


def cup_and_pour(img, d):
    # soft shadow under saucer
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse(box(520, 884, 972, 962), fill=(70, 38, 16, 90))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(P(14))))
    d = ImageDraw.Draw(img)

    # saucer
    d.ellipse(box(528, 862, 964, 952), fill=(240, 234, 220))
    d.ellipse(box(528, 862, 964, 952), outline=(196, 178, 150), width=P(4))
    d.ellipse(box(596, 880, 896, 934), fill=(226, 214, 192))

    # cup body (big ceramic cup, foreground right)
    body = bez((556, 706), (566, 842), (640, 912), (746, 912), 32) + \
        bez((746, 912), (852, 912), (926, 842), (936, 706), 32)
    d.polygon(pts(body), fill=(32, 122, 124))
    # cup shading + highlight stripe
    shade = bez((820, 706), (900, 760), (900, 860), (820, 908), 24) + \
        bez((820, 908), (880, 850), (880, 760), (850, 706), 24)
    d.polygon(pts(shade), fill=(24, 96, 100))
    thick(d, bez((606, 736), (616, 812), (648, 868), (692, 892)), (120, 200, 198), 20)
    # paw print decal on cup
    d.ellipse(box(706, 826, 762, 870), fill=CREAM)
    for dx, dy in [(-42, -20), (-15, -34), (14, -34), (41, -20)]:
        d.ellipse(box(734 + dx - 11, 832 + dy - 10, 734 + dx + 11, 832 + dy + 10),
                  fill=CREAM)
    # handle
    d.arc(box(884, 724, 1010, 868), start=270, end=90, fill=(24, 96, 100), width=P(34))
    d.arc(box(884, 724, 1010, 868), start=270, end=90, fill=(46, 140, 142), width=P(18))

    # coffee surface
    d.ellipse(box(556, 644, 936, 768), fill=(250, 246, 236))       # rim
    d.ellipse(box(574, 654, 918, 758), fill=(122, 72, 38))         # coffee
    d.ellipse(box(596, 664, 896, 748), fill=(146, 90, 48))         # crema glow
    # latte-art rosetta: symmetric cream leaves along a stem
    cx, cy = 746, 706
    thick(d, [(cx, cy + 36), (cx, cy - 28)], (255, 244, 220), 8)
    for i in range(4):
        yy = cy + 28 - i * 15
        spread = 104 - i * 20
        thick(d, bez((cx, yy), (cx - spread * 0.5, yy - 16),
                     (cx - spread, yy - 6), (cx - spread * 0.9, yy + 10)),
              (255, 244, 220), 11)
        thick(d, bez((cx, yy), (cx + spread * 0.5, yy - 16),
                     (cx + spread, yy - 6), (cx + spread * 0.9, yy + 10)),
              (255, 244, 220), 11)
    heart(d, cx, cy - 32, 20, (255, 244, 220))

    # milk stream from the pitcher spout tip into the art
    thick(d, bez((740, 600), (744, 634), (745, 664), (746, 694)),
          (255, 252, 244), 9)
    thick(d, bez((740, 600), (744, 634), (745, 664), (746, 694)),
          (255, 255, 255), 4)
    d.ellipse(box(728, 688, 764, 706), fill=(255, 248, 230))

    # steel milk pitcher, hand-tilted: spout tip lands at (740, 600)
    # handle (left side, paw grips here)
    d.arc(box(516, 446, 640, 584), start=90, end=270, fill=(110, 118, 128), width=P(24))
    # tapered body leaning toward the cup
    d.polygon(pts([(596, 450), (764, 498), (722, 628), (612, 592)]),
              fill=(196, 204, 212))
    d.polygon(pts([(700, 482), (764, 498), (722, 628), (682, 614)]),
              fill=(158, 168, 180))
    d.polygon(pts([(614, 466), (650, 476), (642, 594), (622, 588)]),
              fill=(232, 238, 244))
    # spout: clear triangular lip whose tip pours the stream
    d.polygon(pts([(730, 492), (806, 542), (740, 602), (714, 540)]),
              fill=(178, 188, 198))
    d.polygon(pts([(742, 520), (786, 546), (740, 602)]), fill=(150, 160, 172))
    # tilted rim + milk surface
    ellipse_rot(img, 680, 472, 92, 27, -16, (120, 128, 138))
    ellipse_rot(img, 680, 472, 80, 20, -16, (255, 250, 240))
    d = ImageDraw.Draw(img)
    thick(d, [(612, 592), (722, 628)], (110, 118, 128), 8)

    # pouring arm: orange sleeve of fur from body to pitcher handle + paw
    thick(d, bez((520, 624), (560, 548), (576, 500), (592, 472)), ORANGE, 74)
    thick(d, bez((520, 624), (560, 548), (576, 500), (592, 472)), ORANGE_D, 74)
    thick(d, bez((528, 616), (564, 544), (580, 500), (594, 474)), ORANGE, 58)
    # paw wrapped over the handle
    d.ellipse(box(548, 424, 644, 508), fill=ORANGE)
    d.ellipse(box(566, 452, 626, 508), fill=CREAM)
    for i, tx in enumerate((574, 600, 626)):
        d.ellipse(box(tx - 15, 420, tx + 15, 464), fill=ORANGE)
        thick(d, [(tx, 446), (tx, 462)], ORANGE_D, 4)

    # other paw steadying the saucer, with a folded towel
    d.polygon(pts([(452, 742), (566, 742), (586, 812), (472, 812)]), fill=(250, 246, 236))
    d.line(pts([(470, 768), (574, 768)]), fill=RED, width=P(7))
    d.line(pts([(476, 790), (580, 790)]), fill=RED, width=P(7))
    thick(d, bez((300, 700), (380, 726), (450, 742), (506, 756)), ORANGE, 66)
    d.ellipse(box(478, 718, 574, 792), fill=ORANGE)
    d.ellipse(box(496, 744, 556, 792), fill=CREAM)
    for tx in (508, 534, 558):
        thick(d, [(tx, 756), (tx, 774)], ORANGE_D, 4)

    # steam curls
    for sx, ph in [(628, 0), (864, 2)]:
        curl = [(sx + 13 * math.sin((t / 40) * math.pi * 2 + ph), 638 - t * 2.2)
                for t in range(41)]
        thick(d, curl, (255, 250, 238), 8)
    # sparkles of a job well poured
    sparkle(d, 806, 596, 26, (255, 196, 70))
    sparkle(d, 636, 612, 18, (255, 214, 110))
    sparkle(d, 900, 640, 16, (255, 196, 70))
    return d


def foreground(img, d):
    # croissant on a plate, bottom left
    d.ellipse(box(56, 884, 330, 964), fill=(240, 234, 220))
    d.ellipse(box(56, 884, 330, 964), outline=(196, 178, 150), width=P(4))
    for i, (cx, cy, rx, ry, ang) in enumerate([
            (118, 916, 42, 26, 30), (168, 902, 48, 32, 12),
            (222, 902, 48, 32, -12), (272, 916, 42, 26, -30)]):
        ellipse_rot(img, cx, cy, rx, ry, ang, (216, 150, 78) if i % 2 else (198, 128, 60))
    d = ImageDraw.Draw(img)
    for cx in (150, 196, 242):
        thick(d, bez((cx, 880), (cx + 8, 902), (cx + 8, 920), (cx, 938)),
              (160, 96, 42), 6)
    # order ticket pinned by the cup: the joke
    d.rounded_rectangle(box(342, 846, 522, 962), radius=P(8), fill=(255, 252, 244),
                        outline=(210, 196, 170), width=P(3))
    d.ellipse(box(420, 852, 444, 876), fill=RED)
    d.text((P(432), P(902)), "one latte,", font=font(24, bold=False),
           fill=INK, anchor="mm")
    d.text((P(432), P(934)), "extra focus!", font=font(23), fill=RED, anchor="mm")
    # vignette
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.ellipse(box(-260, -260, W + 260, H + 260), fill=(0, 0, 0, 0))
    vig = vig.filter(ImageFilter.GaussianBlur(P(80)))
    return d


def render():
    img = Image.new("RGBA", (P(W), P(H)), (255, 236, 205, 255))
    d = ImageDraw.Draw(img)
    d = background(img, d)
    d = shiba(img, d)
    d = counter(img, d)
    d = cup_and_pour(img, d)
    d = foreground(img, d)
    return img.convert("RGB").resize((W, H), Image.LANCZOS)


def main():
    img = render()
    for path in ("/output/entry.png", "entry.png"):
        try:
            folder = os.path.dirname(path)
            if folder:
                os.makedirs(folder, exist_ok=True)
            img.save(path, "PNG", optimize=True)
            print("wrote", path, img.size)
            return
        except OSError:
            continue


if __name__ == "__main__":
    main()
