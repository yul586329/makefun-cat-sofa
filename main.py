"""Cat-sofa illustration: an innocent cat beside a scratched sofa.
Pillow procedural drawing, 2x supersampled, output entry.png (1200x900).
"""
import math, os, random, struct, sys, zlib

def output_paths():
    paths = []
    if os.path.isdir("/output"):
        paths.append("/output/entry.png")
    paths.append(os.path.join(os.getcwd(), "entry.png"))
    paths.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png"))
    seen, out = set(), []
    for x in paths:
        if x not in seen:
            seen.add(x); out.append(x)
    return out

def save_bytes(data):
    errors = []
    for path in output_paths():
        try:
            with open(path, "wb") as f:
                f.write(data)
            print("wrote", path, len(data))
            return path
        except OSError as e:
            errors.append(f"{path}: {e}")
    raise SystemExit("could not write entry.png: " + "; ".join(errors))

def stdlib_png():
    """Fallback when Pillow is absent: pure-stdlib 1200x900 scene."""
    W, H = 1200, 900
    rows = []
    def inside_ellipse(x, y, cx, cy, rx, ry):
        return ((x-cx)/rx)**2 + ((y-cy)/ry)**2 <= 1
    for y in range(H):
        row = bytearray()
        for x in range(W):
            r, g, b = (247, 232, 205) if y < 610 else (196, 144, 98)
            if 150 <= x <= 1080 and 700 <= y <= 865: r, g, b = 214, 96, 84
            if 180 <= x <= 830 and 300 <= y <= 690: r, g, b = 38, 122, 124
            if 235 <= x <= 775 and 505 <= y <= 610: r, g, b = 72, 162, 160
            if 150 <= x <= 265 and 410 <= y <= 685: r, g, b = 27, 94, 97
            if 745 <= x <= 860 and 410 <= y <= 685: r, g, b = 27, 94, 97
            for i in range(4):
                if abs((x - 778 - i*15) + (y-452)*0.27) < 3 and 452 <= y <= 548:
                    r, g, b = 232, 222, 190
            if inside_ellipse(x, y, 985, 610, 105, 95): r, g, b = 240, 160, 76
            if inside_ellipse(x, y, 985, 390, 92, 85): r, g, b = 240, 160, 76
            if inside_ellipse(x, y, 945, 375, 24, 32) or inside_ellipse(x, y, 1025, 375, 24, 32):
                r, g, b = 255, 255, 255
            if inside_ellipse(x, y, 952, 368, 11, 20) or inside_ellipse(x, y, 1032, 368, 11, 20):
                r, g, b = 22, 28, 24
            row += bytes((r, g, b))
        rows.append(b"\x00" + bytes(row))
    raw = b"".join(rows)
    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 6)) + chunk(b"IEND", b""))

try:
    from PIL import Image, ImageDraw
except ImportError:
    save_bytes(stdlib_png())
    sys.exit(0)


S = 2  # supersample factor
W, H = 1200 * S, 900 * S
img = Image.new("RGB", (W, H), (247, 232, 205))
d = ImageDraw.Draw(img, "RGBA")
random.seed(7)

def rr(box, r, **kw):
    d.rounded_rectangle([c * S for c in box], radius=r * S, **kw)

def ell(box, **kw):
    d.ellipse([c * S for c in box], **kw)

def poly(pts, **kw):
    d.polygon([(x * S, y * S) for x, y in pts], **kw)

def line(pts, fill, w=3):
    d.line([(x * S, y * S) for x, y in pts], fill=fill, width=int(w * S), joint="curve")

# --- room: wall, wainscot line, floor, rug ---
d.rectangle([0, 0, W, 610 * S], fill=(247, 232, 205))
d.rectangle([0, 610 * S, W, H], fill=(196, 144, 98))
for i in range(9):  # floor planks
    y = 640 + i * 32
    line([(0, y), (1200, y)], (176, 124, 80, 160), 2)
rr((150, 700, 1080, 865), 80, fill=(214, 96, 84, 255))
rr((185, 722, 1045, 845), 65, outline=(240, 200, 160, 255), width=6 * S)

# window light patch + framed picture on wall
poly([(830, 60), (1120, 60), (1040, 430), (760, 430)], fill=(255, 248, 220, 90))
rr((90, 80, 330, 280), 10, fill=(255, 251, 240), outline=(140, 100, 66), width=10 * S)
ell((150, 120, 230, 200), fill=(246, 183, 90))          # sun in picture
poly([(100, 270), (210, 185), (290, 270)], fill=(120, 168, 130))
poly([(200, 270), (285, 205), (325, 270)], fill=(90, 140, 110))

# --- sofa (teal velvet) ---
ell((150, 682, 875, 730), fill=(90, 50, 40, 80))        # sofa floor shadow
ell((862, 676, 1135, 722), fill=(90, 50, 40, 80))       # cat floor shadow
SOFA = (38, 122, 124); SOFA_D = (27, 94, 97); SOFA_L = (62, 150, 150)
# legs
for x in (215, 760):
    rr((x, 665, x + 26, 715), 6, fill=(110, 72, 44))
# backrest
rr((180, 300, 830, 560), 55, fill=SOFA)
rr((205, 325, 805, 545), 45, fill=SOFA_L)
# back cushions seam
line([(505, 335), (505, 540)], SOFA_D, 5)
# seat base
rr((180, 520, 830, 690), 35, fill=SOFA)
# seat cushions
rr((235, 505, 500, 610), 30, fill=(72, 162, 160))
rr((510, 505, 775, 610), 30, fill=(72, 162, 160))
# arms
rr((150, 410, 265, 685), 45, fill=SOFA_D)
rr((745, 410, 860, 685), 45, fill=SOFA_D)
ell((150, 395, 265, 475), fill=SOFA)      # arm tops
ell((745, 395, 860, 475), fill=SOFA)

# cat-shaped dent: soft pressed hollow, not a silhouette. Layered
# translucent ellipses fake a gradient; a pale rim along the lower edge
# is the cushion fabric bulging back up around the hollow.
for i in range(5, 0, -1):
    ell((660 - 15 * i, 562 - 8 * i, 660 + 15 * i, 562 + 8 * i),
        fill=(40, 112, 112, 38))                        # curled-body hollow
    ell((592 - 7 * i, 548 - 6 * i, 592 + 7 * i, 548 + 6 * i),
        fill=(40, 112, 112, 38))                        # head tucked at left
poly([(566, 526), (570, 504), (586, 522)], fill=(40, 112, 112, 100))   # ear dents
poly([(596, 522), (608, 502), (612, 526)], fill=(40, 112, 112, 100))
# spine curve of the curled sleeper + tail wrapping round to the nose
spine = [(592 + 118 * (t / 20), 528 - 16 * math.sin(math.pi * t / 20)
          + 34 * (t / 20) ** 2) for t in range(21)]
line(spine, (34, 100, 102, 130), 10)
tail_pts = [(660 + 62 * math.cos(math.radians(a)),
             566 + 34 * math.sin(math.radians(a))) for a in range(-30, 215, 8)]
line(tail_pts, (34, 100, 102, 150), 11)
d.arc([582 * S, 518 * S, 742 * S, 614 * S], 30, 150,
      fill=(150, 215, 205, 170), width=5 * S)           # lower rim highlight
for px, py in ((628, 578), (652, 586)):                 # paw dents by the chin
    ell((px - 10, py - 6, px + 10, py + 6), fill=(34, 100, 102, 140))
for a in (200, 235, 270, 305, 340, 20, 55):  # a few fabric creases only
    x = 660 + 84 * math.cos(math.radians(a)); y = 562 + 48 * math.sin(math.radians(a))
    line([(x, y), (x + 12 * math.cos(math.radians(a)), y + 7 * math.sin(math.radians(a)))],
         (34, 100, 102, 130), 3)

# cat hair on cushions: fewer, longer, gently curved, orange and cream
for _ in range(46):
    x = random.uniform(250, 770); y = random.uniform(515, 600)
    a = random.uniform(-0.5, 0.5); ln = random.uniform(11, 17)
    col = random.choice([(245, 230, 200, 200), (240, 180, 110, 210)])
    pts = [(x + ln * t / 4 * math.cos(a), y + ln * t / 4 * math.sin(a)
            + 2.5 * math.sin(math.pi * t / 4)) for t in range(5)]
    line(pts, col, 2)

# scratch marks: two claw sets raked diagonally down the armrests.
# Each claw line is a slight curve, pale where fabric tore, with a dark
# groove beside it and frayed thread ticks at the ends.
def claw_set(x0, y0, n, length, lean):
    for i in range(n):
        x = x0 + i * 15
        pts = [(x + lean * (t / 10) ** 2 + 4 * math.sin(t / 3),
                y0 + length * t / 10) for t in range(11)]
        line([(px + 3, py) for px, py in pts], (20, 70, 72, 170), 3)   # groove shadow
        line(pts, (232, 222, 190), 4)                                   # torn pale fibre
        line([pts[-1], (pts[-1][0] + lean * 0.12, pts[-1][1] + 9)],
             (245, 238, 210, 220), 2)                                   # frayed thread
claw_set(778, 452, 4, 96, -26)     # main set, right arm (cat side)
claw_set(800, 560, 3, 62, -18)     # second, shorter rake below it
claw_set(178, 466, 3, 74, 20)      # older set, left arm

# fallen cushion on the floor (tilted square, drawn rotated via overlay)
cush = Image.new("RGBA", (260 * S, 260 * S), (0, 0, 0, 0))
cd = ImageDraw.Draw(cush)
cd.rounded_rectangle([20 * S, 60 * S, 240 * S, 220 * S], radius=38 * S, fill=(232, 164, 74, 255))
cd.rounded_rectangle([45 * S, 82 * S, 215 * S, 198 * S], radius=30 * S, outline=(196, 128, 50, 255), width=6 * S)
cd.ellipse([118 * S, 128 * S, 142 * S, 152 * S], fill=(196, 128, 50, 255))
cush = cush.rotate(24, resample=Image.BICUBIC, expand=True)
ell((120, 800, 400, 862), fill=(90, 50, 40, 70))        # cushion floor shadow
img.paste(cush, (int(105 * S), int(612 * S)), cush)
d = ImageDraw.Draw(img, "RGBA")

# --- the cat: sitting beside the sofa, looking innocent ---
CX, CY = 985, 690   # ground point
CAT = (240, 160, 76); CAT_D = (205, 118, 48); CREAM = (255, 240, 218)
# tail curled around side
for t in range(41):
    a = math.radians(200 - t * 4.2)
    x = CX + 95 + 55 * math.cos(a); y = CY - 25 + 42 * math.sin(a)
    ell((x - 17, y - 15, x + 17, y + 15), fill=CAT)
line([(CX + 112, CY - 6), (CX + 124, CY + 10)], CAT_D, 7)   # stripe on the tail itself
line([(CX + 82, CY + 2), (CX + 92, CY + 16)], CAT_D, 7)
# haunches + body
ell((CX - 105, CY - 150, CX + 105, CY + 8), fill=CAT)
ell((CX - 72, CY - 235, CX + 72, CY - 20), fill=CAT)
ell((CX - 42, CY - 165, CX + 42, CY - 25), fill=CREAM)   # chest bib
# front legs + paws
rr((CX - 52, CY - 120, CX - 12, CY + 2), 18, fill=CAT)
rr((CX + 12, CY - 120, CX + 52, CY + 2), 18, fill=CAT)
ell((CX - 58, CY - 22, CX - 6, CY + 8), fill=CREAM)
ell((CX + 6, CY - 22, CX + 58, CY + 8), fill=CREAM)
for dx in (-40, -26, 26, 40):  # toe lines
    line([(CX + dx, CY - 14), (CX + dx, CY + 2)], CAT_D, 3)
# body stripes
for i, y in enumerate((CY - 205, CY - 180, CY - 155)):
    line([(CX - 68, y), (CX - 44, y + 8)], CAT_D, 7)
    line([(CX + 68, y), (CX + 44, y + 8)], CAT_D, 7)

# head
HX, HY = CX, CY - 300
# ears
poly([(HX - 78, HY - 40), (HX - 88, HY - 125), (HX - 22, HY - 78)], fill=CAT)
poly([(HX + 78, HY - 40), (HX + 88, HY - 125), (HX + 22, HY - 78)], fill=CAT)
poly([(HX - 68, HY - 55), (HX - 74, HY - 105), (HX - 34, HY - 74)], fill=(248, 183, 178))
poly([(HX + 68, HY - 55), (HX + 74, HY - 105), (HX + 34, HY - 74)], fill=(248, 183, 178))
ell((HX - 92, HY - 88, HX + 92, HY + 82), fill=CAT)
ell((HX - 58, HY + 8, HX + 58, HY + 80), fill=CREAM)     # muzzle patch
# forehead stripes
for dx in (-34, 0, 34):
    line([(HX + dx, HY - 84), (HX + dx, HY - 58)], CAT_D, 7)
# cheek stripes
for sgn in (-1, 1):
    line([(HX + sgn * 88, HY - 5), (HX + sgn * 62, HY + 2)], CAT_D, 6)
    line([(HX + sgn * 84, HY + 22), (HX + sgn * 60, HY + 26)], CAT_D, 6)

# BIG innocent eyes, gazing up and away from the sofa (who, me?)
for sgn in (-1, 1):
    ex = HX + sgn * 40
    ell((ex - 28, HY - 50, ex + 28, HY + 20), fill=(255, 255, 255))
    gx, gy = ex + 7, HY - 22                     # gaze shifted up-right, away from sofa
    ell((gx - 21, gy - 27, gx + 21, gy + 27), fill=(58, 132, 80))     # iris
    ell((gx - 21, gy - 27, gx + 21, gy + 2), fill=(86, 168, 104))     # iris top light
    ell((gx - 12, gy - 24, gx + 12, gy + 24), fill=(22, 28, 24))      # big round pupil
    ell((gx - 13, gy - 25, gx + 3, gy - 9), fill=(255, 255, 255))     # main highlight
    ell((gx + 5, gy + 6, gx + 14, gy + 15), fill=(255, 255, 255, 230))  # second sparkle
    ell((gx - 4, gy + 14, gx + 2, gy + 20), fill=(255, 255, 255, 160))  # third glint
    # upper lash line, thicker at outer corner
    d.arc([(ex - 28) * S, (HY - 50) * S, (ex + 28) * S, (HY + 20) * S],
          185, 355, fill=(120, 66, 34), width=5 * S)
# raised innocent brows, high and arched
line([(HX - 70, HY - 66), (HX - 40, HY - 80), (HX - 12, HY - 70)], CAT_D, 6)
line([(HX + 70, HY - 66), (HX + 40, HY - 80), (HX + 12, HY - 70)], CAT_D, 6)
# nose + tiny "who, me?" mouth
poly([(HX - 11, HY + 30), (HX + 11, HY + 30), (HX, HY + 43)], fill=(238, 120, 130))
d.arc([(HX - 22) * S, (HY + 36) * S, (HX - 1) * S, (HY + 58) * S], 15, 150, fill=(150, 84, 60), width=4 * S)
d.arc([(HX + 1) * S, (HY + 36) * S, (HX + 22) * S, (HY + 58) * S], 30, 165, fill=(150, 84, 60), width=4 * S)
# blush
ell((HX - 82, HY + 22, HX - 48, HY + 44), fill=(248, 160, 150, 130))
ell((HX + 48, HY + 22, HX + 82, HY + 44), fill=(248, 160, 150, 130))
# whiskers
for sgn in (-1, 1):
    for dy, tilt in ((-2, -10), (10, 0), (22, 10)):
        line([(HX + sgn * 30, HY + 34 + dy), (HX + sgn * 118, HY + 30 + dy + tilt)], (255, 252, 245, 230), 3)

# a few stray hairs + one feather of cushion stuffing near the cat
for _ in range(26):
    x = random.uniform(820, 1140); y = random.uniform(700, 800)
    line([(x, y), (x + 10, y - 3)], (245, 230, 200, 200), 2)
ell((872, 742, 912, 766), fill=(255, 252, 246, 235))   # stuffing puff
ell((888, 730, 918, 754), fill=(255, 252, 246, 235))

out = img.resize((1200, 900), Image.LANCZOS)
import io
buf = io.BytesIO()
out.save(buf, format="PNG")
save_bytes(buf.getvalue())
print("entry.png", out.size)
