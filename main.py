#!/usr/bin/env python3
"""Draw the make.fun entry image: an innocent cat beside a sofa full of evidence.

Procedural Pillow illustration, rendered at 2x and downscaled to 1200x900
for smooth edges. No text, no collage: one continuous scene.
"""

import math
import os
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

W, H = 1200, 900
S = 2  # supersampling factor


def sc(v):
    return int(round(v * S))


def box(b):
    return tuple(sc(v) for v in b)


def pts(p):
    return [(sc(x), sc(y)) for x, y in p]


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def bezier(p0, p1, p2, n=40):
    out = []
    for i in range(n + 1):
        t = i / n
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        out.append((x, y))
    return out


def vgrad_layer(w, h, top, bottom):
    """Vertical gradient RGBA layer of pixel size w x h."""
    layer = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(layer)
    for y in range(h):
        d.line([(0, y), (w, y)], fill=lerp(top, bottom, y / max(h - 1, 1)) + (255,))
    return layer


def grad_rounded(img, b, radius, top, bottom, outline=None, outline_w=2):
    x0, y0, x1, y1 = box(b)
    layer = vgrad_layer(x1 - x0, y1 - y0, top, bottom)
    mask = Image.new("L", layer.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        [0, 0, layer.size[0] - 1, layer.size[1] - 1], radius=sc(radius), fill=255
    )
    img.paste(layer, (x0, y0), mask)
    if outline:
        ImageDraw.Draw(img, "RGBA").rounded_rectangle(
            box(b), radius=sc(radius), outline=outline + (255,), width=sc(outline_w)
        )


def soft_shadow(img, b, alpha=90, blur=14):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box(b), fill=(40, 22, 10, alpha))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(sc(blur))))


def fur_strokes(d, region, n, colors, rng, length=(7, 15), width=2, alpha=150):
    """Short hair strokes scattered inside an ellipse region (x0,y0,x1,y1)."""
    x0, y0, x1, y1 = region
    cx, cy, rx, ry = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
    for _ in range(n):
        ang = rng.uniform(0, math.tau)
        r = math.sqrt(rng.random()) * 0.92
        x, y = cx + math.cos(ang) * rx * r, cy + math.sin(ang) * ry * r
        a = rng.uniform(-0.7, 0.7) + (0.5 if x > cx else -0.5)
        ln = rng.uniform(*length)
        col = rng.choice(colors)
        d.line(
            pts([(x, y), (x + math.sin(a) * ln, y + math.cos(a) * ln)]),
            fill=col + (alpha,),
            width=sc(width),
        )


def fur_tuft(d, cx, cy, scale, rng, colors=((246, 178, 94), (253, 238, 218), (232, 145, 58))):
    """A little clump of shed cat hair."""
    for _ in range(16):
        x = cx + rng.uniform(-14, 14) * scale
        y = cy + rng.uniform(-4, 4) * scale
        a = rng.uniform(-1.2, 1.2)
        ln = rng.uniform(8, 18) * scale
        d.line(
            pts([(x, y), (x + math.sin(a) * ln, y - abs(math.cos(a)) * ln * 0.45)]),
            fill=rng.choice(colors) + (210,),
            width=sc(2),
        )


def claw_scratches(d, x, y, length=95, lean=14, count=4, gap=15):
    """Parallel claw tears with pale stuffing showing through."""
    for i in range(count):
        sx = x + i * gap
        curve = bezier((sx, y), (sx + lean * 0.4, y + length * 0.55), (sx + lean, y + length))
        # one solid tapered tear per claw: wide at the top where the claw
        # dug in, narrowing to a point, pale stuffing inside a dark edge
        for half_w, col in ((6.5, (18, 58, 54)), (4.2, (250, 240, 214))):
            left, right = [], []
            for j, (cx, cy) in enumerate(curve):
                w = half_w * (1 - j / (len(curve) - 1)) ** 0.8
                left.append((cx - w, cy))
                right.append((cx + w, cy))
            d.polygon(pts(left + right[::-1]), fill=col + (255,))
    # a couple of stuffing puffs escaping, unevenly placed
    for px, py in ((x + 6, y + 2), (x + gap * (count - 1) - 4, y + 10)):
        for dx, dy, r in ((0, 0, 6), (-6, 4, 4), (6, 3, 4)):
            d.ellipse(box((px + dx - r, py + dy - r, px + dx + r, py + dy + r)),
                      fill=(252, 246, 228, 255))


def draw_room(img, d, rng):
    # wall gradient
    wall = vgrad_layer(sc(W), sc(665), (246, 228, 199), (233, 205, 168))
    img.paste(wall, (0, 0))
    # soft window light from upper left
    light = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(light).ellipse(box((-260, -300, 620, 520)), fill=(255, 244, 205, 70))
    img.alpha_composite(light.filter(ImageFilter.GaussianBlur(sc(60))))
    d = ImageDraw.Draw(img, "RGBA")
    # wall panel moulding
    for b in ((70, 60, 1130, 600),):
        d.rounded_rectangle(box(b), radius=sc(8), outline=(214, 184, 142, 120), width=sc(3))
    # framed picture: sun over hills (no text)
    d.rounded_rectangle(box((196, 84, 438, 268)), radius=sc(6), fill=(122, 82, 48, 255))
    d.rounded_rectangle(box((210, 98, 424, 254)), radius=sc(4), fill=(250, 238, 214, 255))
    d.ellipse(box((330, 118, 392, 180)), fill=(240, 166, 74, 255))
    d.polygon(pts([(210, 254), (210, 196), (300, 150), (368, 210), (424, 176), (424, 254)]),
              fill=(96, 140, 110, 255))
    d.polygon(pts([(210, 254), (268, 202), (352, 238), (424, 214), (424, 254)]),
              fill=(62, 108, 88, 255))
    # small round wall clock-free art: concentric arcs
    d.ellipse(box((508, 96, 640, 228)), fill=(122, 82, 48, 255))
    d.ellipse(box((518, 106, 630, 218)), fill=(247, 233, 205, 255))
    for r, col in ((44, (196, 96, 62)), (32, (232, 145, 58)), (20, (62, 122, 114))):
        d.ellipse(box((574 - r, 162 - r, 574 + r, 162 + r)), outline=col + (255,), width=sc(7))
    # baseboard
    d.rectangle(box((0, 632, W, 668)), fill=(250, 240, 220, 255))
    d.rectangle(box((0, 632, W, 640)), fill=(222, 198, 162, 255))
    # wooden floor with plank seams
    floor = vgrad_layer(sc(W), sc(H - 668), (186, 130, 82), (146, 96, 56))
    img.paste(floor, (0, sc(668)))
    d = ImageDraw.Draw(img, "RGBA")
    for i, y in enumerate(range(668, H, 46)):
        d.line(pts([(0, y), (W, y)]), fill=(120, 76, 42, 160), width=sc(2))
        for x in range((i * 173) % 300, W, 300):
            d.line(pts([(x, y), (x, y + 46)]), fill=(120, 76, 42, 120), width=sc(2))
    # rug: layered ellipses + diamond border
    d.ellipse(box((70, 688, 1130, 902)), fill=(168, 74, 56, 255))
    d.ellipse(box((96, 700, 1104, 892)), fill=(196, 102, 70, 255))
    d.ellipse(box((150, 716, 1050, 880)), fill=(238, 214, 178, 255))
    d.ellipse(box((196, 730, 1004, 866)), fill=(226, 196, 152, 255))
    for i in range(28):
        a = i / 28 * math.tau
        x, y = 600 + math.cos(a) * 452, 796 + math.sin(a) * 72
        d.polygon(pts([(x, y - 9), (x + 11, y), (x, y + 9), (x - 11, y)]),
                  fill=(168, 74, 56, 200))
    return ImageDraw.Draw(img, "RGBA")


def draw_plant(img, d):
    # potted plant peeking from behind the left arm
    for ang, ln in ((-0.9, 150), (-0.5, 185), (-0.15, 205), (0.25, 175), (0.6, 140)):
        tip = (92 + math.sin(ang) * ln, 560 - math.cos(ang) * ln)
        mid = (92 + math.sin(ang) * ln * 0.45, 560 - math.cos(ang) * ln * 0.6)
        d.line(pts(bezier((92, 560), mid, tip)), fill=(52, 104, 66, 255), width=sc(5))
        for t in (0.45, 0.7, 0.95):
            lx = 92 + math.sin(ang) * ln * t
            ly = 560 - math.cos(ang) * ln * t
            d.ellipse(box((lx - 26, ly - 12, lx + 26, ly + 12)), fill=(74, 138, 86, 255))
    d.polygon(pts([(52, 548), (132, 548), (120, 636), (64, 636)]), fill=(176, 92, 58, 255))
    d.rounded_rectangle(box((46, 534, 138, 562)), radius=sc(6), fill=(196, 108, 68, 255))


def draw_sofa(img, rng):
    d = ImageDraw.Draw(img, "RGBA")
    soft_shadow(img, (110, 742, 930, 838), alpha=110, blur=16)
    d = ImageDraw.Draw(img, "RGBA")
    # legs
    for x in (196, 800):
        d.polygon(pts([(x, 738), (x + 34, 738), (x + 27, 806), (x + 7, 806)]),
                  fill=(110, 70, 40, 255))
    # back frame + cushions
    grad_rounded(img, (150, 322, 872, 640), 42, (43, 108, 100), (30, 78, 73))
    for b in ((188, 350, 498, 578), (522, 350, 834, 578)):
        grad_rounded(img, b, 34, (66, 142, 132), (44, 108, 100),
                     outline=(28, 72, 67), outline_w=3)
        inset = (b[0] + 16, b[1] + 16, b[2] - 16, b[3] - 16)
        d.rounded_rectangle(box(inset), radius=sc(26), outline=(90, 164, 152, 130), width=sc(3))
        # button tufts
        for bx in (b[0] + 80, (b[0] + b[2]) / 2, b[2] - 80):
            for by in (b[1] + 74, b[1] + 152):
                d.ellipse(box((bx - 7, by - 7, bx + 7, by + 7)), fill=(30, 78, 73, 255))
                d.ellipse(box((bx - 3, by - 4, bx + 2, by + 1)), fill=(96, 170, 158, 255))
    # seat base / front face
    grad_rounded(img, (164, 556, 858, 756), 30, (52, 124, 115), (34, 86, 80))
    # seat cushions
    for b in ((196, 560, 502, 678), (518, 560, 828, 678)):
        grad_rounded(img, b, 26, (78, 156, 145), (52, 122, 113),
                     outline=(30, 78, 73), outline_w=3)
        d.rounded_rectangle(box((b[0] + 13, b[1] + 11, b[2] - 13, b[3] - 13)),
                            radius=sc(20), outline=(112, 184, 170, 110), width=sc(3))
    d = ImageDraw.Draw(img, "RGBA")

    # --- evidence 1: cat-shaped indentation curled into the right seat cushion
    dent = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(dent)
    dd.ellipse(box((588, 588, 752, 668)), fill=(22, 58, 54, 205))          # curled body
    dd.ellipse(box((698, 572, 782, 652)), fill=(22, 58, 54, 205))          # head
    dd.polygon(pts([(706, 590), (712, 552), (738, 580)]), fill=(22, 58, 54, 205))  # ears
    dd.polygon(pts([(742, 578), (766, 548), (774, 588)]), fill=(22, 58, 54, 205))
    dd.ellipse(box((648, 632, 706, 664)), fill=(22, 58, 54, 205))          # tucked paw
    dd.line(pts(bezier((596, 648), (664, 684), (752, 652))), fill=(22, 58, 54, 205), width=sc(19))
    img.alpha_composite(dent.filter(ImageFilter.GaussianBlur(sc(3))))
    d = ImageDraw.Draw(img, "RGBA")
    # rim light along the lower edge sells the depression; a faint top
    # shadow line keeps the cat silhouette readable
    d.arc(box((588, 588, 752, 668)), start=15, end=165, fill=(150, 212, 196, 190), width=sc(5))
    d.arc(box((698, 572, 782, 652)), start=20, end=160, fill=(150, 212, 196, 170), width=sc(4))
    d.arc(box((588, 588, 752, 668)), start=195, end=345, fill=(18, 50, 46, 160), width=sc(4))
    fur_strokes(d, (600, 592, 770, 660), 38,
                [(246, 178, 94), (253, 238, 218)], rng, length=(6, 11), alpha=170)

    # throw pillow, upright on the left seat, dusted with cat hair
    pillow = Image.new("RGBA", (sc(210), sc(210)), (0, 0, 0, 0))
    pd = ImageDraw.Draw(pillow)
    pd.rounded_rectangle(box((8, 8, 202, 202)), radius=sc(38), fill=(224, 164, 60, 255))
    pd.rounded_rectangle(box((24, 24, 186, 186)), radius=sc(30),
                         outline=(190, 128, 36, 255), width=sc(4))
    pd.ellipse(box((94, 94, 116, 116)), fill=(190, 128, 36, 255))
    fur_strokes(pd, (20, 20, 190, 190), 18, [(246, 178, 94), (253, 238, 218)], rng,
                length=(6, 11), alpha=160)
    pillow = pillow.rotate(9, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(pillow, (sc(196), sc(420)))
    d = ImageDraw.Draw(img, "RGBA")

    # armrests (drawn over cushion edges)
    for b in ((118, 448, 240, 748), (782, 448, 904, 748)):
        grad_rounded(img, b, 46, (60, 134, 124), (36, 92, 85),
                     outline=(26, 68, 63), outline_w=3)
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle(box((b[0] + 16, b[1] + 16, b[2] - 16, b[1] + 76)),
                            radius=sc(30), fill=(96, 172, 160, 48))
    d = ImageDraw.Draw(img, "RGBA")

    # --- evidence 2: claw scratches shredding the left armrest, stuffing out
    claw_scratches(d, 146, 578, length=92, lean=24, count=4, gap=16)
    # --- evidence 3: more scratches raked across the seat front
    claw_scratches(d, 566, 692, length=46, lean=32, count=4, gap=17)

    # --- evidence 4: shed fur tufts on seat, arm and floor
    fur_tuft(d, 452, 618, 1.0, rng)
    fur_tuft(d, 842, 486, 0.9, rng)
    fur_tuft(d, 262, 646, 0.85, rng)
    fur_tuft(d, 700, 700, 1.0, rng)
    return d


def draw_fallen_cushion(img, rng):
    """Evidence 5: a cushion knocked onto the rug, upside down."""
    soft_shadow(img, (282, 778, 548, 852), alpha=105, blur=12)
    layer = Image.new("RGBA", (sc(278), sc(196)), (0, 0, 0, 0))
    grad_rounded(layer, (8, 8, 270, 188), 44, (70, 148, 138), (42, 104, 97),
                 outline=(28, 72, 67), outline_w=3)
    d = ImageDraw.Draw(layer, "RGBA")
    d.rounded_rectangle(box((28, 28, 250, 168)), radius=sc(34),
                       outline=(112, 184, 170, 160), width=sc(4))
    d.ellipse(box((126, 84, 152, 110)), fill=(30, 78, 73, 255))  # button, now facing up
    claw_scratches(d, 196, 104, length=50, lean=14, count=3, gap=14)
    fur_strokes(d, (30, 30, 248, 166), 24,
                [(246, 178, 94), (253, 238, 218)], rng, length=(6, 11), alpha=170)
    layer = layer.rotate(-17, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(layer, (sc(272), sc(684)))


def draw_cat(img, rng):
    d = ImageDraw.Draw(img, "RGBA")
    soft_shadow(img, (862, 792, 1096, 856), alpha=115, blur=13)
    d = ImageDraw.Draw(img, "RGBA")
    orange, light, cream, stripe = (232, 145, 58), (246, 178, 94), (253, 238, 218), (196, 104, 34)

    # sitting body: haunches + torso + cream chest
    d.ellipse(box((866, 598, 1074, 840)), fill=orange + (255,))
    d.ellipse(box((892, 512, 1048, 806)), fill=orange + (255,))
    d.ellipse(box((924, 566, 1016, 792)), fill=cream + (255,))
    # side shading + haunch crease lines
    d.arc(box((866, 598, 1074, 840)), start=300, end=80, fill=stripe + (140,), width=sc(10))
    d.arc(box((876, 640, 968, 826)), start=100, end=250, fill=stripe + (170,), width=sc(5))
    d.arc(box((972, 640, 1064, 826)), start=290, end=80, fill=stripe + (170,), width=sc(5))
    # tabby stripes on the flanks
    for sx, sy, ln in ((884, 640, 34), (880, 692, 38), (1026, 640, 34), (1032, 692, 38)):
        d.line(pts(bezier((sx, sy), (sx + (ln if sx < 960 else -ln) * 0.5, sy + 12),
                          (sx + (ln if sx < 960 else -ln), sy + 4))),
               fill=stripe + (200,), width=sc(8))
    fur_strokes(d, (876, 540, 1064, 830), 90, [light, stripe], rng, length=(6, 11), alpha=65)
    fur_strokes(d, (930, 580, 1010, 786), 34, [(255, 250, 238), (240, 214, 178)], rng,
                length=(6, 10), alpha=90)

    # front legs pressed neatly together, paws side by side (very innocent)
    for lx in (932, 976):
        d.rounded_rectangle(box((lx, 676, lx + 34, 826)), radius=sc(16), fill=light + (255,))
        d.ellipse(box((lx - 4, 806, lx + 40, 842)), fill=cream + (255,))
        for tx in (lx + 8, lx + 20):
            d.line(pts([(tx, 820), (tx, 836)]), fill=(206, 160, 120, 255), width=sc(3))

    # tail wrapped neatly around the front paws, striped, cream tip
    tail = bezier((1058, 756), (1088, 848), (918, 850), n=50)
    d.line(pts(tail), fill=orange + (255,), width=sc(32))
    for i in range(5, len(tail) - 6, 8):
        x, y = tail[i]
        d.line(pts([(x - 3, y - 15), (x + 5, y + 15)]), fill=stripe + (255,), width=sc(8))
    d.ellipse(box((904, 836, 942, 864)), fill=cream + (255,))

    # head on its own layer so it can tilt, wide-eyed and blameless
    head = Image.new("RGBA", (sc(300), sc(310)), (0, 0, 0, 0))
    hd = ImageDraw.Draw(head, "RGBA")
    # ears
    hd.polygon(pts([(52, 108), (74, 18), (128, 76)]), fill=orange + (255,))
    hd.polygon(pts([(248, 108), (226, 18), (172, 76)]), fill=orange + (255,))
    hd.polygon(pts([(70, 94), (82, 44), (112, 78)]), fill=(244, 168, 168, 255))
    hd.polygon(pts([(230, 94), (218, 44), (188, 78)]), fill=(244, 168, 168, 255))
    # face
    hd.ellipse(box((34, 62, 266, 286)), fill=orange + (255,))
    hd.ellipse(box((34, 62, 266, 286)), outline=stripe + (90,), width=sc(3))
    # cheek fluff
    for sgn in (-1, 1):
        cx = 150 + sgn * 104
        hd.polygon(pts([(cx, 176), (cx + sgn * 30, 198), (cx, 204),
                        (cx + sgn * 26, 228), (cx - sgn * 6, 240)]), fill=light + (255,))
    # forehead stripes
    for sx in (118, 150, 182):
        hd.line(pts(bezier((sx, 78), (sx + (sx - 150) * 0.12, 104), (sx + (sx - 150) * 0.2, 128))),
                fill=stripe + (220,), width=sc(8))
    fur_strokes(hd, (44, 72, 256, 276), 64, [light, stripe], rng, length=(5, 9), alpha=55)
    # muzzle + blush
    hd.ellipse(box((96, 196, 204, 272)), fill=cream + (255,))
    for bx in (66, 206):
        hd.ellipse(box((bx, 196, bx + 34, 220)), fill=(246, 160, 150, 90))
    # huge innocent eyes with highlights
    for ex in (88, 172):
        hd.ellipse(box((ex, 138, ex + 42, 196)), fill=(255, 255, 255, 255))
        hd.ellipse(box((ex + 3, 141, ex + 39, 193)), fill=(86, 160, 92, 255))
        hd.ellipse(box((ex + 13, 148, ex + 29, 188)), fill=(24, 26, 24, 255))
        hd.ellipse(box((ex + 8, 146, ex + 22, 162)), fill=(255, 255, 255, 255))
        hd.ellipse(box((ex + 24, 172, ex + 33, 181)), fill=(255, 255, 255, 230))
        hd.arc(box((ex - 2, 132, ex + 44, 198)), start=180, end=360,
               fill=(120, 64, 26, 255), width=sc(5))
        # raised, worried-innocent brows
        hd.arc(box((ex - 4, 112, ex + 46, 146)), start=195, end=345,
               fill=stripe + (255,), width=sc(5))
    # nose + tiny mouth
    hd.polygon(pts([(138, 214), (162, 214), (150, 228)]), fill=(238, 122, 138, 255))
    hd.arc(box((128, 222, 150, 242)), start=15, end=150, fill=(150, 84, 60, 255), width=sc(4))
    hd.arc(box((150, 222, 172, 242)), start=30, end=165, fill=(150, 84, 60, 255), width=sc(4))
    # whiskers
    for sgn in (-1, 1):
        for i, dy in enumerate((-12, 0, 12)):
            x0 = 150 + sgn * 34
            hd.line(pts(bezier((x0, 222 + dy * 0.4),
                               (x0 + sgn * 58, 216 + dy),
                               (x0 + sgn * 112, 208 + dy * 1.9))),
                    fill=(255, 252, 244, 220), width=sc(3))
    head = head.rotate(6, resample=Image.BICUBIC, expand=True)  # the head tilt
    img.alpha_composite(head, (sc(800), sc(318)))

    # a few shed hairs at the cat's feet, for the prosecution
    d = ImageDraw.Draw(img, "RGBA")
    fur_tuft(d, 884, 842, 0.9, rng)
    fur_tuft(d, 1052, 850, 0.8, rng)


def render():
    rng = random.Random(7)
    img = Image.new("RGBA", (sc(W), sc(H)), (246, 228, 199, 255))
    d = draw_room(img, None, rng)
    draw_plant(img, ImageDraw.Draw(img, "RGBA"))
    draw_sofa(img, rng)
    draw_fallen_cushion(img, rng)
    draw_cat(img, rng)
    # gentle vignette
    vig = Image.new("RGBA", img.size, (0, 0, 0, 0))
    vd = ImageDraw.Draw(vig)
    vd.rectangle([0, 0, img.size[0], img.size[1]], outline=(60, 36, 16, 120), width=sc(46))
    img.alpha_composite(vig.filter(ImageFilter.GaussianBlur(sc(40))))
    return img.convert("RGB").resize((W, H), Image.LANCZOS)


def main():
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out.mkdir(parents=True, exist_ok=True)
    path = out / "entry.png"
    render().save(path, "PNG")
    print(f"entry.png ({W}x{H})")


if __name__ == "__main__":
    main()
