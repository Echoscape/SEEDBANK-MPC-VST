#!/usr/bin/env python3
"""make_skin.py - draws Seedbank's touch pages and writes them to ../skins/.

    python3 tools/make_skin.py <params.json from the SDK's build> <folder with PressStart2P.ttf and TitilliumWeb-Bold.ttf>

Every box and knob carries its name inside the picture itself, so a label can't go missing on the MPC. The five parts keep one
colour each on every page. Only screen parts that are known to work on the hardware are used (see skinkit.py).
"""
import json
import math
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFont

import skinkit as kit

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "skins")
FONTS = sys.argv[2]

INK, PANEL, LINE, DIM, WHITE = (6, 6, 8), (18, 18, 21), (74, 74, 80), (176, 176, 172), (245, 245, 242)
PARTS = ["Lead", "Chords", "Bass", "Texture", "Drums"]
COLS = [(255, 84, 172), (40, 220, 255), (255, 184, 40), (150, 255, 70), (245, 245, 242)]
PINK, CYAN, AMBER, LIME, _ = COLS
CELL, ROWS, TOP = 20, [3, 2, 2, 2, 3], [0, 3, 5, 7, 9]
DIAL, FRAMES = 104, 65          # an odd number of pictures, so the middle is exactly the middle
Z = 4

pics = {}


def css(c):
    return "#%02x%02x%02x" % c


def font(size, pixel=False):
    return ImageFont.truetype(os.path.join(FONTS, "PressStart2P.ttf" if pixel else "TitilliumWeb-Bold.ttf"), size)


def write(d, x, y, s, size, col, anchor="mm", room=None, pixel=False):
    f = font(size, pixel)
    if room and d.textlength(s, font=f) > room:
        raise SystemExit("too wide: %r %d > %d" % (s, d.textlength(s, font=f), room))
    d.text((x, y), s, font=f, fill=col, anchor=anchor)


def dark(c, k=.16):
    return tuple(int(v * k + 8) for v in c)


# ---------------------------------------------------------------- pictures

def button(name, w, h, title, sub, col, on, title_on=None, left=False, size=26, small=20):
    """A button says what it does; a switch that is on is filled with colour and has dark writing."""
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, w - 2, h - 2), 6, fill=col if on else dark(col), outline=col, width=2)
    ink, soft = (INK, (40, 40, 44)) if on else (WHITE, DIM)
    t = title_on if on and title_on else title
    x, a = (16, "lm") if left else (w / 2, "mm")
    if left and sub:
        write(d, x, h / 2 - 1, t, size, ink, a)
        write(d, w - 14, h / 2, sub, small, soft, "rm", w - 40 - d.textlength(t, font=font(size)))
    else:
        write(d, x, h / 2 - (small * .62 if sub else 1), t, size, ink, a, w - 10)
        if sub:
            write(d, x, h / 2 + size * .62, sub, small, soft, a, w - 10)
    pics[name] = im


def dial(col, two_sided, D=DIAL):
    """One strip of knob pictures. Two-sided knobs light up from the middle."""
    name = "dial%d_%02x%02x%02x%s" % (D, *col, "_mid" if two_sided else "")
    if name not in pics:
        S = D * Z
        strip = Image.new("RGBA", (D, D * FRAMES))
        for f in range(FRAMES):
            v = f / (FRAMES - 1)
            im = Image.new("RGBA", (S, S))
            d = ImageDraw.Draw(im)
            box, at = (5 * Z, 5 * Z, S - 5 * Z, S - 5 * Z), 135 + 270 * v
            d.arc(box, 135, 405, fill=(52, 52, 58), width=10 * Z)
            a, b = (min(270, at), max(270, at)) if two_sided else (135, at)
            d.arc(box, a - (2 if two_sided else 0), b + (2 if two_sided else 0), fill=col, width=10 * Z)
            c, r = S / 2, S * .33
            d.ellipse((c - r, c - r, c + r, c + r), fill=(38, 38, 43), outline=(104, 104, 112), width=2 * Z)
            t = math.radians(at)
            d.line((c + math.cos(t) * r * .35, c + math.sin(t) * r * .35, c + math.cos(t) * r * .88, c + math.sin(t) * r * .88), fill=WHITE, width=6 * Z)
            strip.paste(im.resize((D, D), Image.LANCZOS), (0, D * f))
        pics[name] = strip
    return name


def cells():
    strip = Image.new("RGBA", (CELL, CELL * 6))
    d = ImageDraw.Draw(strip)
    for k, c in enumerate([(26, 26, 30)] + COLS):
        d.rectangle((2, CELL * k + 2, CELL - 3, CELL * k + CELL - 3), fill=c)
    pics["cells"] = strip


def beat_bar(w, h):
    strip = Image.new("RGBA", (w, h * 9))
    d = ImageDraw.Draw(strip)
    for k in range(9):
        for b in range(8):
            x = b * w // 8
            d.rectangle((x + 2, h * k + 1, x + w // 8 - 3, h * k + h - 2), fill=WHITE if b == k - 1 else (40, 40, 46))
    pics["beats"] = strip


def roll(on, D=220):
    S = D * Z
    im = Image.new("RGBA", (S, S))
    d = ImageDraw.Draw(im)
    low = 6 * Z if on else 0
    d.ellipse((4 * Z, 14 * Z, S - 4 * Z, S - 2 * Z), fill=(150, 30, 92) if on else (140, 140, 136))
    d.ellipse((4 * Z, 2 * Z + low, S - 4 * Z, S - 14 * Z + low), fill=PINK if on else (240, 240, 236))
    im = im.resize((D, D), Image.LANCZOS)
    d = ImageDraw.Draw(im)
    low = 6 if on else 0
    write(d, D / 2 + 2, D / 2 - 16 + low, "ROLL", 38, INK, pixel=True)
    write(d, D / 2, D / 2 + 28 + low, "makes a new idea", 20, (60, 60, 64))
    pics["roll%d" % on] = im


# ---------------------------------------------------------------- a page: its background picture and what lies on it

class Page:
    def __init__(self, name, fn, title=None, hint=None):
        self.name, self.fn, self.sub, self.items, self.qlinks = name, fn, 0, [], []
        self.bg = Image.new("RGB", (1280, 628), INK)
        self.d = ImageDraw.Draw(self.bg)
        write(self.d, 20, 30, "SEEDBANK", 24, WHITE, "lm", pixel=True)
        if title:
            write(self.d, 240, 29, title, 30, WHITE, "lm")
        if hint:
            write(self.d, 1260, 30, hint, 22, DIM, "rm", 1000 - self.d.textlength(title or "", font=font(30)))

    def panel(self, x, y, w, h, title=None, col=WHITE):
        self.d.rounded_rectangle((x, y, x + w, y + h), 8, fill=PANEL, outline=LINE, width=1)
        if title:
            self.d.rectangle((x + 14, y + 13, x + 26, y + 25), fill=col)
            write(self.d, x + 36, y + 19, title, 24, col, "lm", w - 44)

    def words(self, x, y, s, size=22, col=DIM, anchor="lm", room=None):
        write(self.d, x, y, s, size, col, anchor, room)

    def add(self, **i):
        self.items.append(i)

    def value(self, param, x, y, w, h, size=24, col=WHITE, just="left"):
        self.add(t="value", param=param, x=x, y=y, w=w, h=h, z=size, col=css(col), just=just)

    def knob(self, param, cx, y, label, col, two_sided=False, room=124, size=24, D=DIAL):
        """name above, dial, value below"""
        self.words(cx, y + 14, label, size, WHITE, "mm", room)
        self.add(t="knob", param=param, img=dial(col, two_sided, D), frames=FRAMES, drag="Vertical", x=cx - D // 2, y=y + 30, w=D, h=D)
        self.value(param, cx - room // 2, y + D + 29, room, 34, size, col, "centre")

    def press(self, param, x, y, w, h, title, sub, col, title_on=None, step=1, count=1, **k):
        stem = "b_%s_%d_%d" % (param.lower().replace(" ", ""), step, w)
        sub_on = k.pop("sub_on", sub)
        button(stem + "_0", w, h, title, sub, col, False, None, **k)
        button(stem + "_1", w, h, title, sub_on, col, True, title_on, **k)
        self.add(t="button", param=param, img=stem + "_1", off=stem + "_0", step=step, count=count, x=x, y=y, w=w, h=h)

    def menu(self, param, x, y, w, h, col):
        self.d.rounded_rectangle((x, y, x + w, y + h), 6, fill=dark(col), outline=col, width=2)
        cx, cy = x + w - 24, y + h / 2
        self.d.polygon([(cx - 9, cy - 5), (cx + 9, cy - 5), (cx, cy + 7)], fill=col)
        self.add(t="menu", param=param, x=x, y=y, w=w - 36, h=h, z=26, col=css(WHITE), just="centre")


def page_idea():
    p = Page("IDEA", 0)
    p.value("Idea", 240, 10, 800, 40, 30)
    p.press("Play", 1056, 4, 208, 48, "SEEDBANK OFF", None, LIME, "SEEDBANK ON", size=24)
    p.words(20, 76, "KEY", 24); p.value("Key Info", 76, 58, 380, 36, 24)
    p.words(470, 76, "CHORDS", 24); p.value("Chord Info", 572, 58, 692, 36, 24)

    X, Y = 152, 104
    for k, n in enumerate(PARTS):
        y0, h = Y + TOP[k] * CELL, ROWS[k] * CELL
        p.d.rectangle((20, y0 + 2, 1264, y0 + h - 3), fill=dark(COLS[k], .09))
        p.d.rectangle((20, y0 + 2, 26, y0 + h - 3), fill=COLS[k])
        p.words(38, y0 + h / 2 - 1, n.upper(), 24, COLS[k])
        p.value(n + " Info", X + 32 * CELL + 20, y0 + h // 2 - 18, 444, 36, 24, COLS[k])
    for y in range(12):
        for x in range(32):
            p.add(t="strip", img="cells", frames=6, param="Px %d %d" % (x, y), x=X + x * CELL, y=Y + y * CELL, w=CELL, h=CELL)
    p.words(38, Y + 253, "BEAT", 24)
    p.add(t="strip", img="beats", frames=9, param="Beat", x=X, y=Y + 244, w=32 * CELL, h=18)
    p.value("Beat", X + 32 * CELL + 20, Y + 235, 444, 36, 24)

    p.add(t="button", param="Roll", img="roll1", off="roll0", step=1, count=1, x=12, y=390, w=220, h=220)
    for k, a in enumerate([("Prev", "PREVIOUS", "last idea", WHITE), ("Next", "NEXT", "idea after it", WHITE), ("Mutate", "NEW NOTES", "same sounds", PINK),
                           ("Lock Key", "KEEP KEY", "when you roll", AMBER)]):
        p.press(a[0], 244 + k % 2 * 162, 384 + k // 2 * 118, 154, 110, *a[1:], title_on="KEY KEPT" if k == 3 else None)
    p.panel(576, 384, 262, 228, "GENRE", CYAN)
    p.menu("Genre", 586, 414, 242, 48, CYAN)
    for cx, n, l in ((644, "Density", "HOW BUSY"), (770, "Volume", "VOLUME")):
        p.words(cx, 477, l, 22, WHITE, "mm", 126)
        p.add(t="knob", param=n, img=dial(CYAN, False), frames=FRAMES, drag="Vertical", x=cx - 52, y=488, w=DIAL, h=DIAL)
        p.value(n, cx - 60, 584, 120, 28, 22, CYAN, "centre")
    p.panel(850, 384, 414, 228, "WHEN DOES IT PLAY?", LIME)
    for k, (step, a, b) in enumerate([(1, "WITH THE MPC", "play and stop"), (2, "PAD HOLD", "while a pad is down"), (0, "ALL THE TIME", "never stops")]):
        p.press("Run", 860, 418 + k * 63, 394, 58, a, b, LIME, step=step, count=3, left=True, size=25)
    p.qlinks = ["Genre", "Density", "Volume", "Key Shift", "Prev", "Next", "Mutate", "Roll", "Run", "Lock Key", "Swing", "Play", "Delay Mix", "Reverb Mix", "Pump", "Drums Level"]
    return p


def page_parts():
    p = Page("PARTS", 1, "The five parts", "KEEP: stays when you roll      NEW: another sound and new notes for this part")
    for k, n in enumerate(PARTS):
        x, c = 14 + k * 252, COLS[k]
        p.panel(x, 58, 244, 558, n.upper(), c)
        p.value(n + " Info", x + 8, 92, 228, 34, 20, WHITE, "centre")
        p.knob(n + " Level", x + 63, 130, "LEVEL", c, room=116)
        p.knob(n + " Tone", x + 181, 130, "TONE", c, True, room=116)
        p.knob(n + " Length", x + 63, 306, "LENGTH", c, True, room=116)
        if k < 4:
            p.knob(n + " Octave", x + 181, 306, "OCTAVE", c, True, room=116)
        else:
            p.words(x + 181, 320, "DRUMS", 24, WHITE, "mm")
            p.press("Drums On", x + 129, 346, 104, 84, "OFF", None, c, "ON", size=32)
        p.press(n + " Mute", x + 8, 484, 228, 58, "MUTE", None, c, "MUTED")
        p.press(n + " Lock", x + 8, 550, 110, 58, "KEEP", None, c, "KEPT")
        p.press(n + " Dice", x + 126, 550, 110, 58, "NEW", None, c)
    p.qlinks = ["%s %s" % (n, w) for w in ("Level", "Tone", "Length", "Octave") for n in PARTS[:4]]
    return p


def page_sends():
    p = Page("SENDS", 2, "How much echo and reverb each part gets", "every roll sets these to suit the genre")
    for r, (w, title, a, b) in enumerate([("Echo", "ECHO", "repeats in time", "with the song"), ("Space", "REVERB", "puts the part", "in a room")]):
        y = 62 + r * 282
        p.panel(14, y, 1250, 270)
        p.words(36, y + 100, title, 36, WHITE)
        p.words(36, y + 138, a, 22); p.words(36, y + 166, b, 22)
        for k, n in enumerate(PARTS):
            cx = 330 + k * 204
            p.d.rounded_rectangle((cx - 94, y + 14, cx + 94, y + 256), 8, fill=dark(COLS[k], .1))
            p.knob("%s %s" % (n, w), cx, y + 24, n.upper(), COLS[k], room=170, size=28, D=146)
    p.qlinks = ["%s %s" % (n, w) for w in ("Echo", "Space") for n in PARTS[:4]] + ["Drums Echo", "Drums Space", "Delay Mix", "Reverb Mix", "Delay Time", "Delay Feedback", "Reverb Size", "Volume"]
    return p


def page_effects():
    p = Page("EFFECTS", 3, "Effects on everything", "every roll sets these to suit the genre")
    grid = [("Delay Mix", "ECHO", "how loud", CYAN), ("Delay Time", "ECHO TIME", "gap between", CYAN), ("Delay Feedback", "REPEATS", "how many", CYAN),
            ("Reverb Mix", "REVERB", "how loud", LIME), ("Reverb Size", "ROOM SIZE", "small to huge", LIME), ("Chorus", "CHORUS", "wide and lush", LIME),
            ("Drive", "DRIVE", "warm distortion", PINK), ("Crush", "CRUSH", "rough, digital", PINK), ("Lofi", "LOFI", "takes off highs", PINK),
            ("Wobble", "WOBBLE", "warped tape", AMBER), ("Pump", "PUMP", "ducks on beats", AMBER), ("Volume", "VOLUME", "everything", WHITE)]
    for k, (n, label, what, c) in enumerate(grid):
        x, y = 14 + k % 6 * 210, 62 + k // 6 * 282
        p.panel(x, y, 200, 270)
        p.knob(n, x + 100, y + 12, label, c, room=184, size=28, D=146)
        p.words(x + 100, y + 240, what, 22, DIM, "mm", 190)
    p.qlinks = ["Delay Mix", "Delay Time", "Delay Feedback", "Chorus", "Reverb Mix", "Reverb Size", "Drive", "Crush", "Lofi", "Wobble", "Pump", "Volume"]
    return p


def page_setup():
    p = Page("SETUP", 4, "Pads, key, feel and screen")
    p.panel(14, 62, 620, 270, "WHAT THE PADS DO", AMBER)
    p.press("Pads", 28, 106, 290, 96, "CHANGE THE KEY", "hit a pad to move the idea", AMBER, step=0, count=2)
    p.press("Pads", 330, 106, 290, 96, "KEY STAYS PUT", "pads don't move it", AMBER, step=1, count=2)
    p.press("Latch", 28, 222, 592, 96, "GO BACK WHEN YOU LET GO", "the pad's key lasts only while it is down", AMBER, "STAY IN THE PAD'S KEY", sub_on="the new key stays after you let go")
    p.panel(646, 62, 618, 270, "KEY", PINK)
    p.knob("Key Shift", 760, 112, "KEY SHIFT", PINK, True, room=180)
    p.words(760, 304, "in semitones", 22, DIM, "mm")
    p.press("Lock Key", 900, 106, 350, 96, "NEW KEY EACH ROLL", "ROLL picks another key", PINK, "KEEP THIS KEY", sub_on="ROLL keeps the key and chords")
    p.words(900, 246, "NOW IN", 22); p.value("Key Info", 900, 262, 350, 40, 24)
    p.panel(14, 344, 620, 270, "FEEL", CYAN)
    for cx, n, l, w in ((130, "Density", "HOW BUSY", "fewer or more notes"), (324, "Swing", "SWING", "straight to loose"), (518, "Volume", "VOLUME", "everything")):
        p.knob(n, cx, 394, l, CYAN, room=180); p.words(cx, 588, w, 20, DIM, "mm", 196)
    p.panel(646, 344, 618, 270, "PICTURE ON THE IDEA PAGE", LIME)
    p.menu("Visual", 660, 390, 590, 60, LIME)
    p.words(660, 478, "Parts Map shows the notes of each part. The others", 22)
    p.words(660, 506, "are pictures drawn from the music.", 22)
    p.value("Seed", 660, 540, 400, 40, 24, DIM)
    p.qlinks = ["Key Shift", "Density", "Swing", "Volume", "Pads", "Latch", "Lock Key", "Visual", "Genre", "Run", "Play", "Drums On"]
    return p


def main():
    params = json.load(open(sys.argv[1]))["params"]
    for p in params:
        p["choices"] = p.get("choices") or ["-"]
    cells(); beat_bar(32 * CELL, 18); roll(False); roll(True)
    pages = [page_idea(), page_parts(), page_sends(), page_effects(), page_setup()]
    skin = kit.Skin(params)
    for p in pages:
        pics["page_" + p.name.lower()] = p.bg
        p.items.insert(0, dict(t="pic", img="page_" + p.name.lower(), x=0, y=0, w=1280, h=628))
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    for n, im in pics.items():
        im.save(os.path.join(OUT, n + ".png"), optimize=True)
    tabs = [skin.tab(dict(name=p.name, fn=p.fn, sub=0, items=p.items)) for p in pages]
    skin.lists |= {"Genre", "Visual", "Run", "Pads"}
    switches = [p["name"] for p in params if p["kind"] == "bool"]
    O = kit.O
    info = lambda: O(("version", 1), ("type", "CompleteDescription"))
    strings = [O(("key", skin.p(n)), ("value", skin.choices[n])) for n in sorted(skin.lists, key=skin.index.get)] + [O(("key", skin.p(n)), ("value", ["Off", "On"])) for n in switches]
    tui = O(("pageData", O(("version", 1), ("componentDefinitions", O(("version", 2), ("importFiles", []),
            ("localComponentDefinitions", [O(("key", k), ("value", v)) for k, v in skin.defs.items()]))), ("replacementStrings", strings), ("info", info()), ("tabs", tabs))))
    program = ["Roll", "Genre", "Density", "Volume", "Lead Level", "Chords Level", "Bass Level", "Texture Level", "Drums Level", "Key Shift", "Delay Mix", "Reverb Mix", "Pump", "Wobble", "Crush", "Mutate"]
    q = O(("version", 4), ("info", info()), ("Screen Mode Q-Links", O(("version", 4), ("map", [
        O(("Tab", p.fn + 1), ("SubTab", 1), ("Bank Direction", "RowTopDown"), ("Q-Links", kit.knobs(skin.index, p.qlinks))) for p in pages]))),
        ("Program Mode Q-Links", kit.knobs(skin.index, program)))
    for name, data in (("TUI", tui), ("Q-Links", q)):
        open(os.path.join(OUT, name + ".json"), "w").write(kit.dump_pairs(data) + "\n")
    print("%d pages, %d pictures, %.0f MB once decoded" % (len(pages), len(pics), sum(math.prod(i.size) * 4 for i in pics.values()) / 1e6))


if __name__ == "__main__":
    main()
