#!/usr/bin/env python3
"""One-frame picture: the cat denies everything, paw still on ENTER.

Staging (v3): the tabby sprawls horizontally across the keyboard with
airplane ears, huge dilated pupils, worried brows and guilty sweat;
one paw raised in a stop gesture, the other stretched onto a huge
ENTER key whose label stays readable; behind, the monitor shows
gibberish addressed TO: BOSS under a red SENT! stamp, and the speech
bubble says "Wasn't me." Pillow only, deterministic, 1024x1024.
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SCALE = 2
W = H = 1024
INK = (43, 26, 18)
WALL_TOP = (18, 54, 60)
WALL_BOT = (8, 30, 36)
DESK = (94, 58, 38)
FUR = (244, 141, 52)
FUR_L = (255, 190, 110)
FUR_D = (205, 102, 30)
CREAM = (255, 236, 205)
PINK = (244, 130, 140)
SCREEN = (16, 44, 50)
GLOW = (140, 255, 190)
RED = (214, 40, 40)
KEY = (238, 232, 218)
KEY_D = (196, 186, 166)
KBODY = (52, 56, 66)


def font(size, mono=False):
    name = "DejaVuSansMono-Bold.ttf" if mono else "DejaVuSans-Bold.ttf"
    for base in ("/usr/share/fonts/truetype/dejavu/", ""):
        try:
            return ImageFont.truetype(base + name, size * SCALE)
        except Exception:
            pass
    return ImageFont.load_default()


def sc(box):
    return [v * SCALE for v in box]


def pts(seq):
    return [(x * SCALE, y * SCALE) for x, y in seq]


class Canvas:
    def __init__(self):
        self.img = Image.new("RGB", (W * SCALE, H * SCALE), WALL_BOT)
        self.d = ImageDraw.Draw(self.img, "RGBA")

    def ellipse(self, box, fill, outline=None, width=0):
        self.d.ellipse(sc(box), fill=fill, outline=outline,
                       width=int(width * SCALE) if width else 1)

    def rrect(self, box, rad, fill, outline=None, width=0):
        self.d.rounded_rectangle(sc(box), radius=rad * SCALE, fill=fill,
                                 outline=outline,
                                 width=int(width * SCALE) if width else 1)

    def poly(self, seq, fill, outline=None, width=0):
        self.d.polygon(pts(seq), fill=fill)
        if outline and width:
            self.d.line(pts(seq + [seq[0]]), fill=outline,
                        width=int(width * SCALE), joint="curve")

    def line(self, seq, fill, width=4):
        self.d.line(pts(seq), fill=fill, width=int(width * SCALE),
                    joint="curve")

    def arc(self, box, a0, a1, fill, width=4):
        self.d.arc(sc(box), a0, a1, fill=fill, width=int(width * SCALE))

    def text(self, xy, s, fnt, fill, anchor="la"):
        self.d.text((xy[0] * SCALE, xy[1] * SCALE), s, font=fnt,
                    fill=fill, anchor=anchor)


def gradient(canvas):
    strip = Image.new("RGB", (1, H))
    for y in range(H):
        t = y / H
        strip.putpixel((0, y), tuple(
            int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
            for i in range(3)))
    canvas.img.paste(strip.resize((W * SCALE, H * SCALE)), (0, 0))
    canvas.d = ImageDraw.Draw(canvas.img, "RGBA")


def draw_monitor(canvas):
    # Monitor fully visible top-right; cat never covers its text.
    canvas.rrect((452, 34, 994, 352), 24, (24, 28, 36), outline=INK,
                 width=6)
    canvas.rrect((474, 56, 972, 330), 14, SCREEN)
    canvas.text((500, 76), "TO: BOSS", font(34, mono=True),
                (210, 255, 225))
    canvas.line([(500, 128), (946, 128)], (90, 180, 140), 4)
    canvas.text((500, 146), "asdfghjkl;", font(40, mono=True), GLOW)
    canvas.text((500, 202), "qwertyuiop", font(40, mono=True), GLOW)
    stamp = Image.new("RGBA", (240 * SCALE, 96 * SCALE), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp)
    sd.rounded_rectangle([6 * SCALE, 6 * SCALE, 234 * SCALE, 90 * SCALE],
                         radius=16 * SCALE, outline=RED + (255,),
                         width=9 * SCALE)
    sd.text((120 * SCALE, 48 * SCALE), "SENT!", font=font(52),
            fill=RED + (255,), anchor="mm")
    stamp = stamp.rotate(9, expand=True, resample=Image.BICUBIC)
    canvas.img.paste(stamp, (int(716 * SCALE), int(238 * SCALE)), stamp)
    canvas.d = ImageDraw.Draw(canvas.img, "RGBA")


def draw_keyboard(canvas):
    canvas.poly([(0, 690), (1024, 690), (1024, 1024), (0, 1024)], DESK)
    canvas.line([(0, 690), (1024, 690)], (66, 38, 24), 6)
    canvas.poly([(30, 724), (994, 724), (1024, 1008), (0, 1008)],
                KBODY, INK, 6)
    rows = [(742, 792, "QWERTYUIOP[]"), (802, 856, "ASDFGHJKL;'"),
            (866, 924, "ZXCVBNM,./")]
    for (y0, y1, letters) in rows:
        n = len(letters)
        for i, ch in enumerate(letters):
            x0 = 52 + i * (920 / n)
            x1 = 52 + (i + 1) * (920 / n)
            canvas.poly([(x0 + 4, y0), (x1 - 4, y0), (x1, y1), (x0, y1)],
                        KEY, KEY_D, 3)
            canvas.text(((x0 + x1) / 2, (y0 + y1) / 2), ch, font(26),
                        (90, 84, 70), anchor="mm")
    for i, lab in enumerate(["CTRL", "ALT"]):
        x = 56 + i * 118
        canvas.rrect((x, 936, x + 106, 994), 8, KEY, KEY_D, 3)
        canvas.text((x + 53, 965), lab, font(24), (90, 84, 70),
                    anchor="mm")
    canvas.rrect((306, 936, 640, 994), 8, KEY, KEY_D, 3)  # spacebar
    # Oversized ENTER bottom-right; the paw lands on its right half.
    canvas.rrect((636, 862, 984, 994), 12, (255, 196, 64), INK, 6)
    canvas.text((650, 928), "ENTER", font(30), INK, anchor="lm")


def draw_cat(canvas):
    # Striped tail draped over the right keys, tip flicking up.
    tail = [(830, 700), (910, 680), (955, 610), (962, 520), (938, 448)]
    canvas.line(tail, INK, 62)
    canvas.line(tail, FUR, 48)
    for (x, y) in [(952, 600), (962, 516)]:
        canvas.line([(x - 24, y + 10), (x + 24, y - 10)], FUR_D, 15)
    # Horizontal loaf sprawled ON the keyboard, belly covering keys.
    canvas.ellipse((86, 566, 918, 862), FUR, INK, 8)
    canvas.ellipse((250, 656, 760, 854), FUR_L)
    for i in range(5):  # stripes along the back
        x = 560 + i * 66
        canvas.line([(x, 566), (x + 16, 648)], FUR_D, 16)
    # Hind foot stretched left over the keys, toe beans showing.
    canvas.ellipse((52, 820, 252, 940), FUR, INK, 7)
    for (x, y) in [(104, 866), (150, 852), (196, 866)]:
        canvas.ellipse((x - 15, y - 19, x + 15, y + 19), PINK, INK, 3)
    canvas.ellipse((118, 884, 190, 928), PINK, INK, 3)
    # Front leg stretched to ENTER, drawn before the head tucks in.
    canvas.line([(648, 748), (862, 902)], INK, 112)
    canvas.line([(648, 748), (862, 902)], FUR, 96)
    canvas.ellipse((566, 706, 674, 814), FUR)
    canvas.ellipse((806, 862, 978, 978), FUR, INK, 7)  # paw ON ENTER
    for x in (856, 894, 932):
        canvas.line([(x, 876), (x, 916)], FUR_D, 9)
    for ang in (205, 250, 295, 340):  # impact bursts around the press
        x0 = 875 + 118 * math.cos(math.radians(ang))
        y0 = 920 + 62 * math.sin(math.radians(ang))
        x1 = 875 + 152 * math.cos(math.radians(ang))
        y1 = 920 + 84 * math.sin(math.radians(ang))
        canvas.line([(x0, y0), (x1, y1)], (255, 220, 90), 9)
    # Airplane ears, flat and sideways: the caught-cat tell.
    canvas.poly([(214, 318), (36, 392), (154, 502)], FUR, INK, 7)
    canvas.poly([(192, 356), (96, 398), (158, 462)], PINK)
    canvas.poly([(498, 300), (668, 372), (562, 478)], FUR, INK, 7)
    canvas.poly([(512, 338), (608, 382), (550, 442)], PINK)
    # Head turned to camera, left of the monitor, text unobstructed.
    canvas.ellipse((128, 238, 612, 712), FUR, INK, 8)
    canvas.ellipse((232, 492, 516, 686), CREAM)
    for i, x in enumerate([300, 370, 440]):
        canvas.line([(x, 262), (x + (i - 1) * 8, 340)], FUR_D, 19)
    # Worried brows, inner ends raised.
    canvas.line([(208, 372), (326, 338)], INK, 13)
    canvas.line([(532, 372), (414, 338)], INK, 13)
    # Huge dilated pupils staring straight at the viewer: innocence.
    for cx in (272, 468):
        canvas.ellipse((cx - 76, 386, cx + 76, 548), (255, 255, 255),
                       INK, 7)
        canvas.ellipse((cx - 44, 402, cx + 44, 532), (38, 120, 74),
                       INK, 5)
        canvas.ellipse((cx - 30, 414, cx + 30, 520), (16, 20, 18))
        canvas.ellipse((cx - 20, 424, cx + 6, 458), (255, 255, 255))
        canvas.ellipse((cx + 12, 486, cx + 28, 506), (255, 255, 255))
    # Nose and a flat wavy denial mouth.
    canvas.poly([(344, 548), (404, 548), (374, 580)], (232, 92, 104),
                INK, 5)
    wave = [(330 + i * 12, 622 + (5 if i % 2 else -5)) for i in range(8)]
    canvas.line(wave, INK, 8)
    for (x0, y0, x1, y1) in [(238, 556, 104, 530), (238, 590, 112, 596),
                              (510, 556, 628, 530), (510, 590, 620, 596)]:
        canvas.line([(x0, y0), (x1, y1)], (255, 248, 232), 6)
    for cx in (206, 542):
        canvas.ellipse((cx - 42, 540, cx + 42, 586),
                       (244, 130, 110, 110))
    # Raised stop-paw, beans to camera: the denial gesture itself.
    canvas.line([(560, 660), (664, 540)], INK, 104)
    canvas.line([(560, 660), (664, 540)], FUR, 88)
    canvas.ellipse((586, 404, 756, 576), FUR, INK, 7)
    for (x, y) in [(632, 462), (676, 442), (718, 464)]:
        canvas.ellipse((x - 19, y - 25, x + 19, y + 25), PINK, INK, 4)
    canvas.ellipse((640, 492, 712, 552), PINK, INK, 4)
    # Collar and bell at the neck.
    canvas.arc((250, 600, 520, 760), 24, 156, RED, 24)
    canvas.ellipse((362, 694, 408, 740), (255, 205, 60), INK, 5)
    canvas.line([(372, 722), (398, 722)], INK, 5)
    # Guilty sweat drops flying off the head.
    for (x, y, r) in [(96, 300, 20), (140, 238, 15)]:
        canvas.poly([(x, y - r * 2), (x - r, y + r), (x + r, y + r)],
                    (120, 205, 255), INK, 4)
        canvas.ellipse((x - r, y - r // 2, x + r, y + r + 8),
                       (120, 205, 255), INK, 4)
    # Keycaps popped clean off by the sprawl.
    for (x, y, ch) in [(70, 700, "!"), (946, 742, "?")]:
        canvas.rrect((x - 34, y - 34, x + 34, y + 34), 10, KEY, INK, 5)
        canvas.text((x, y), ch, font(40), RED, anchor="mm")


def draw_bubble(canvas):
    canvas.rrect((36, 36, 404, 158), 42, (255, 252, 244), INK, 6)
    canvas.poly([(300, 150), (356, 150), (318, 206)], (255, 252, 244))
    canvas.text((220, 97), "Wasn't me.", font(54), INK, anchor="mm")


def render():
    canvas = Canvas()
    gradient(canvas)
    spot = Image.new("RGBA", canvas.img.size, (0, 0, 0, 0))
    ImageDraw.Draw(spot).ellipse(sc((40, 180, 940, 920)),
                                 fill=(255, 214, 140, 46))
    spot = spot.filter(ImageFilter.GaussianBlur(60))
    canvas.img.paste(Image.alpha_composite(
        canvas.img.convert("RGBA"), spot).convert("RGB"), (0, 0))
    canvas.d = ImageDraw.Draw(canvas.img, "RGBA")
    draw_monitor(canvas)
    draw_keyboard(canvas)
    draw_cat(canvas)
    draw_bubble(canvas)
    return canvas.img.resize((W, H), Image.LANCZOS)


def main():
    img = render()
    out = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        img.save(out, optimize=True)
    except OSError:
        out = os.path.join(os.getcwd(), "entry.png")
        img.save(out, optimize=True)
    print(out, os.path.getsize(out))


if __name__ == "__main__":
    main()
