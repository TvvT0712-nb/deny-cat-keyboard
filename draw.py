#!/usr/bin/env python3
"""Parametric cartoon renderer for candidate exploration (build-time only).

Draws the one-frame gag at 2x and downscales to 1024x1024.
Variants vary palette / bubble / screen twist / pose so candidates can be
pairwise-compared against the judge criteria in RESEARCH.md.
"""
import math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2  # supersample
W = 1024
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
INK = (43, 30, 26)


def sc(v):
    return v * S


def box(x0, y0, x1, y1):
    return [sc(x0), sc(y0), sc(x1), sc(y1)]


def font(path, size):
    return ImageFont.truetype(path, int(size * S))


def rr(d, xy, r, **kw):
    d.rounded_rectangle(box(*xy), radius=sc(r), **kw)


def ell(d, xy, **kw):
    d.ellipse(box(*xy), **kw)


def line(d, pts, fill, w):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=int(sc(w)), joint="curve")


def poly(d, pts, **kw):
    d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)


def text(d, xy, s, fnt, fill, anchor="mm", stroke=0, stroke_fill=None):
    d.text((sc(xy[0]), sc(xy[1])), s, font=fnt, fill=fill, anchor=anchor,
           stroke_width=int(sc(stroke)), stroke_fill=stroke_fill)


PALETTES = {
    "orange": dict(fur=(245, 145, 55), fur_dark=(214, 105, 32), cream=(255, 238, 205),
                   stripe=(190, 85, 25), ear=(255, 170, 165)),
    "grey": dict(fur=(150, 158, 172), fur_dark=(112, 120, 138), cream=(238, 240, 245),
                  stripe=(88, 96, 112), ear=(255, 170, 180)),
    "cream": dict(fur=(250, 214, 150), fur_dark=(226, 178, 105), cream=(255, 248, 232),
                  stripe=(205, 150, 80), ear=(255, 175, 170)),
    "black": dict(fur=(70, 66, 84), fur_dark=(48, 45, 60), cream=(240, 235, 225),
                  stripe=(35, 33, 45), ear=(255, 160, 175)),
}


_BG = None


def _background():
    global _BG
    if _BG is None:
        small = Image.new("RGB", (1, W))
        for y in range(W):
            t = y / W
            small.putpixel((0, y), tuple(int(a + (b - a) * t)
                                          for a, b in zip((20, 66, 78), (10, 34, 46))))
        img = small.resize((W * S, W * S)).convert("RGBA")
        glow = Image.new("RGBA", (W // 4, W // 4), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([15, 8, 245, 225], fill=(255, 205, 120, 70))
        glow = glow.filter(ImageFilter.GaussianBlur(18)).resize(img.size)
        _BG = Image.alpha_composite(img, glow)
    return _BG


def draw(variant):
    p = PALETTES[variant.get("palette", "orange")]
    img = _background().copy()
    d = ImageDraw.Draw(img, "RGBA")

    # ---- laptop screen (behind cat) ----
    rr(d, (78, 44, 966, 540), 34, fill=(28, 34, 48), outline=INK, width=int(sc(9)))
    rr(d, (104, 70, 940, 514), 22, fill=(196, 240, 238))
    # screen top bar
    rr(d, (104, 70, 940, 126), 22, fill=(150, 215, 220))
    d.rectangle(box(104, 104, 940, 126), fill=(150, 215, 220))
    for i, c in enumerate([(240, 90, 80), (250, 190, 70), (90, 200, 120)]):
        ell(d, (128 + i * 42, 84, 156 + i * 42, 112), fill=c, outline=INK, width=int(sc(3)))
    text(d, (700, 99), variant.get("to", "to: EVERYONE (47)"), font(BOLD, 34), (30, 70, 84))
    # gibberish, big
    text(d, (728, 182), variant.get("gib1", "asdfghjkl;"), font(MONO, 58), (24, 60, 78))
    text(d, (728, 254), variant.get("gib2", "qwertyuiop"), font(MONO, 54), (24, 60, 78, 170))
    # SENT stamp, rotated
    if variant.get("stamp", True):
        stamp = Image.new("RGBA", (sc(340), sc(130)), (0, 0, 0, 0))
        sd = ImageDraw.Draw(stamp)
        sd.rounded_rectangle([sc(8), sc(8), sc(332), sc(122)], radius=sc(18),
                             outline=(215, 40, 45), width=int(sc(10)))
        sd.text((sc(170), sc(66)), variant.get("stamp_text", "SENT!"),
                font=font(BOLD, 72), fill=(215, 40, 45), anchor="mm")
        stamp = stamp.rotate(12, expand=True, resample=Image.BICUBIC)
        img.alpha_composite(stamp, (int(sc(628)), int(sc(318))))
        d = ImageDraw.Draw(img, "RGBA")

    # shadow under cat (under keyboard deck edge, never over ENTER label)
    ell(d, (110, 790, 760, 940), fill=(0, 0, 0, 80))
    # ---- keyboard deck (perspective trapezoid) ----
    poly(d, [(30, 1024), (118, 706), (906, 706), (994, 1024)], fill=(44, 52, 70), outline=INK)
    line(d, [(118, 706), (906, 706)], INK, 9)
    # key rows in perspective
    rows = [(720, 766, 14), (772, 822, 13), (828, 884, 12), (890, 952, 11), (958, 1020, 10)]
    for ri, (y0, y1, n) in enumerate(rows):
        t0, t1 = (y0 - 706) / 318, (y1 - 706) / 318
        lx0, rx0 = 118 - 88 * t0, 906 + 88 * t0
        lx1, rx1 = 118 - 88 * t1, 906 + 88 * t1
        for i in range(n):
            fx0, fx1 = i / n, (i + 1) / n
            pad = 7
            pts = [(lx0 + (rx0 - lx0) * fx0 + pad, y0 + 4), (lx0 + (rx0 - lx0) * fx1 - pad, y0 + 4),
                   (lx1 + (rx1 - lx1) * fx1 - pad, y1 - 4), (lx1 + (rx1 - lx1) * fx0 + pad, y1 - 4)]
            pressed = (ri == 1 and i in (8, 9)) or (ri == 2 and i == 8)
            poly(d, pts, fill=(255, 196, 110) if pressed else (198, 210, 228), outline=(70, 80, 100))
    for i, ch in enumerate("QWERTYUIOP"):
        text(d, (150 + i * 74, 744), ch, font(BOLD, 27), (70, 84, 110))
    for i, ch in enumerate("ASDF"):
        text(d, (132 + i * 80, 856), ch, font(BOLD, 30), (70, 84, 110))
    for i, ch in enumerate("ZXCV"):
        text(d, (118 + i * 86, 922), ch, font(BOLD, 32), (70, 84, 110))
    # red ENTER key under planted paw
    rr(d, (586, 884, 952, 992), 20, fill=(225, 52, 58), outline=INK, width=int(sc(8)))
    text(d, (596, 938), "ENTER", font(BOLD, 29), (255, 240, 235), anchor="lm")


    # ---- tail curling right ----
    line(d, [(760, 800), (900, 760), (940, 640), (880, 560)], p["fur"], 74)
    line(d, [(760, 800), (900, 760), (940, 640), (880, 560)], p["fur_dark"], 74)
    line(d, [(760, 800), (900, 760), (940, 640), (880, 560)], p["fur"], 58)
    for (x, y) in [(905, 712), (928, 630), (898, 572)]:
        line(d, [(x - 26, y - 18), (x + 26, y + 18)], p["stripe"], 15)

    # ---- body sprawled on keyboard ----
    ell(d, (170, 600, 770, 912), fill=p["fur"], outline=INK, width=int(sc(10)))
    ell(d, (322, 700, 632, 900), fill=p["cream"])
    for x in (250, 330, 620, 690):
        line(d, [(x, 640), (x - 14, 716)], p["stripe"], 17)

    # ---- raised paw (denial / stop gesture), left ----
    if variant.get("raised", True):
        line(d, [(260, 716), (142, 592)], p["fur"], 104)
        line(d, [(260, 716), (142, 592)], INK, 104)
        line(d, [(260, 716), (142, 592)], p["fur"], 86)
        ell(d, (52, 428, 218, 628), fill=p["fur"], outline=INK, width=int(sc(10)))
        # toe beans
        ell(d, (104, 524, 170, 590), fill=(255, 150, 160), outline=INK, width=int(sc(5)))
        for (x, y) in [(88, 478), (132, 456), (176, 478)]:
            ell(d, (x - 21, y - 27, x + 21, y + 27), fill=(255, 150, 160), outline=INK, width=int(sc(5)))

    # ---- head ----
    hx, hy = 408, 472
    # ears
    for sgn in (-1, 1):
        ex = hx + sgn * 172
        poly(d, [(ex - sgn * 92, hy - 132), (ex + sgn * 24, hy - 292), (ex + sgn * 112, hy - 104)],
             fill=p["fur"], outline=INK)
        line(d, [(ex - sgn * 92, hy - 132), (ex + sgn * 24, hy - 292), (ex + sgn * 112, hy - 104)], INK, 10)
        poly(d, [(ex - sgn * 44, hy - 148), (ex + sgn * 22, hy - 240), (ex + sgn * 70, hy - 124)],
             fill=p["ear"])
    ell(d, (hx - 258, hy - 232, hx + 258, hy + 242), fill=p["fur"], outline=INK, width=int(sc(11)))
    # forehead stripes
    for dx, ln in [(-118, 74), (-42, 96), (42, 96), (118, 74)]:
        line(d, [(hx + dx, hy - 222), (hx + dx * 0.82, hy - 222 + ln)], p["stripe"], 19)
    # cheek stripes
    for sgn in (-1, 1):
        for dy in (-30, 34):
            line(d, [(hx + sgn * 250, hy + dy), (hx + sgn * 186, hy + dy + 16)], p["stripe"], 16)
    # muzzle
    ell(d, (hx - 152, hy + 54, hx + 152, hy + 236), fill=p["cream"])
    # eyes: huge, side-glance
    gaze = variant.get("gaze", (-26, -20))
    for sgn in (-1, 1):
        ex, ey = hx + sgn * 112, hy - 24
        ell(d, (ex - 76, ey - 94, ex + 76, ey + 94), fill=(255, 255, 255), outline=INK, width=int(sc(9)))
        ell(d, (ex + gaze[0] - 42, ey + gaze[1] - 56, ex + gaze[0] + 42, ey + gaze[1] + 56),
            fill=(64, 168, 92), outline=INK, width=int(sc(5)))
        ell(d, (ex + gaze[0] - 21, ey + gaze[1] - 40, ex + gaze[0] + 21, ey + gaze[1] + 40),
            fill=(20, 18, 22))
        ell(d, (ex + gaze[0] - 30, ey + gaze[1] - 52, ex + gaze[0] - 2, ey + gaze[1] - 24),
            fill=(255, 255, 255))
        # raised innocent brows
        line(d, [(ex - 64, ey - 118), (ex - 34, ey - 140), (ex, ey - 148), (ex + 34, ey - 140), (ex + 64, ey - 118)], INK, 13)
    # nose + tiny o mouth
    poly(d, [(hx - 34, hy + 118), (hx + 34, hy + 118), (hx, hy + 156)], fill=(238, 110, 130), outline=INK)
    line(d, [(hx - 34, hy + 118), (hx + 34, hy + 118), (hx, hy + 156), (hx - 34, hy + 118)], INK, 6)
    if variant.get("mouth", "o") == "o":
        ell(d, (hx - 27, hy + 176, hx + 27, hy + 232), fill=(120, 52, 58), outline=INK, width=int(sc(7)))
        ell(d, (hx - 15, hy + 204, hx + 15, hy + 228), fill=(245, 140, 150))
    else:  # flat denial line
        line(d, [(hx - 52, hy + 202), (hx + 52, hy + 202)], INK, 13)
    # whiskers
    for sgn in (-1, 1):
        for dy, tilt in [(-6, -26), (34, 2), (72, 30)]:
            line(d, [(hx + sgn * 120, hy + 130 + dy), (hx + sgn * 292, hy + 130 + dy + tilt)],
                 (255, 252, 245), 8)
    # blush
    for sgn in (-1, 1):
        ell(d, (hx + sgn * 202 - 40, hy + 88, hx + sgn * 202 + 40, hy + 136), fill=(255, 130, 130, 110))

    # ---- planted paw on ENTER ----
    line(d, [(640, 780), (796, 912)], INK, 118)
    line(d, [(640, 780), (796, 912)], p["fur"], 100)
    ell(d, (706, 862, 902, 994), fill=p["fur"], outline=INK, width=int(sc(10)))
    for i, dx in enumerate((-58, -20, 20, 58)):
        line(d, [(804 + dx, 886), (804 + dx * 1.18, 942)], INK, 9)
        ell(d, (804 + dx * 1.18 - 17, 930, 804 + dx * 1.18 + 17, 964),
            fill=p["cream"], outline=INK, width=int(sc(5)))
    # impact rings around key
    for r in (118, 152):
        d.arc(box(804 - r, 934 - r * 0.62, 804 + r, 934 + r * 0.62),
              start=300, end=120, fill=(255, 90, 80), width=int(sc(9)))

    # ---- speech bubble ----
    bubble = variant.get("bubble", "WHO, ME?")
    if bubble:
        rr(d, (28, 66, 364, 192), 52, fill=(255, 252, 244), outline=INK, width=int(sc(9)))
        poly(d, [(232, 182), (306, 272), (156, 190)], fill=(255, 252, 244))
        line(d, [(232, 182), (306, 272)], INK, 9)
        line(d, [(306, 272), (156, 190)], INK, 9)
        text(d, (196, 130), bubble, font(BOLD, 56 if len(bubble) <= 9 else 44), INK)

    img = img.convert("RGB").resize((W, W), Image.LANCZOS)
    return img


VARIANTS = []
for i, pal in enumerate(["orange", "grey", "cream", "black"]):
    VARIANTS.append((f"pal-{pal}", dict(palette=pal)))
for i, b in enumerate(["WHO, ME?", "NOT ME!", "I DIDN'T!", "IT WASN'T ME", None, "ME? NEVER."]):
    VARIANTS.append((f"bubble-{i}", dict(bubble=b)))
for i, st in enumerate(["SENT!", "SENT ✓", "DELIVERED", None]):
    VARIANTS.append((f"stamp-{i}", dict(stamp=st is not None, stamp_text=st or "SENT!")))
for i, to in enumerate(["to: EVERYONE (47)", "to: THE BOSS", "to: ALL STAFF", "to: MOM"]):
    VARIANTS.append((f"to-{i}", dict(to=to)))
for i, g in enumerate([(-26, -20), (26, -20), (0, -34), (-30, 6)]):
    VARIANTS.append((f"gaze-{i}", dict(gaze=g)))
VARIANTS.append(("mouth-flat", dict(mouth="flat")))
VARIANTS.append(("no-raised", dict(raised=False)))
VARIANTS.append(("combo-grey-boss", dict(palette="grey", to="to: THE BOSS", bubble="NOT ME!")))
VARIANTS.append(("combo-cream-never", dict(palette="cream", bubble="ME? NEVER.", gaze=(26, -20))))


if __name__ == "__main__":
    import os
    os.makedirs("candidates", exist_ok=True)
    for name, v in VARIANTS:
        draw(v).save(f"candidates/{name}.png", optimize=True)
        print(name)
    # contact sheet at thumbnail size
    cols, thumb = 6, 220
    rows = math.ceil(len(VARIANTS) / cols)
    sheet = Image.new("RGB", (cols * thumb, rows * (thumb + 26)), (240, 240, 240))
    sd = ImageDraw.Draw(sheet)
    for i, (name, _) in enumerate(VARIANTS):
        im = Image.open(f"candidates/{name}.png").resize((thumb, thumb), Image.LANCZOS)
        x, y = (i % cols) * thumb, (i // cols) * (thumb + 26)
        sheet.paste(im, (x, y))
        sd.text((x + 6, y + thumb + 5), name, font=ImageFont.truetype(BOLD, 17), fill=(20, 20, 20))
    sheet.save("candidates/contact-sheet.png")
    print("contact sheet", sheet.size, len(VARIANTS), "candidates")
