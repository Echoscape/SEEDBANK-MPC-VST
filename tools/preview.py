#!/usr/bin/env python3
"""Draws the touch pages from skins/ the way the MPC lays them out, with every value filled in by the plugin itself.

    dump_state > dump.txt            (tests/dump_state.cpp)
    python3 tools/preview.py dump.txt out/ [--fonts folder with TitilliumWeb-Bold.ttf] [--only NEO,BOOST] [--areas]

It also reports texts that don't fit their place. --areas outlines everything that takes a tap.
"""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN = os.path.join(ROOT, "skins")


class Preview:
    def __init__(self, dump, fonts, areas=False):
        page = json.load(open(os.path.join(SKIN, "TUI.json")))["pageData"]
        self.tabs = page["tabs"]
        self.defs = {d["key"]: d["value"] for d in page["componentDefinitions"]["localComponentDefinitions"]}
        self.strings = {r["key"]: r["value"] for r in page["replacementStrings"]}
        self.fonts, self.areas, self.pics, self.params = fonts, areas, {}, {}
        for line in open(dump, encoding="utf-8"):
            p = line.rstrip("\n").split("\t")
            if p[0] == "P":
                v, lo, hi = float(p[2]), float(p[5]), float(p[6])
                self.params["Parameter " + p[1]] = {"text": p[3], "name": p[4], "pos": (v - lo) / (hi - lo) if hi > lo else 0.0}

    def pic(self, name):
        if name not in self.pics:
            self.pics[name] = Image.open(os.path.join(SKIN, name)).convert("RGBA")
        return self.pics[name]

    def step(self, handle, count):
        return round(self.params[handle]["pos"] * (max(2, count) - 1))

    def shown(self, b):
        for h in b.get("additionalInvalidatingHandles", []):
            *steps, count, handle = h.split("/")[1:]
            if not int(steps[0]) <= self.step(handle, int(count)) <= int(steps[-1]):
                return False
        return b["whenVisible"] == "Always"

    def text(self, im, style, s, x, y, w, h):
        f = ImageFont.truetype(os.path.join(self.fonts, "TitilliumWeb-Bold.ttf"), round(style["font"]["height"] / 1.52))
        d = ImageDraw.Draw(im)
        tw = d.textlength(s, font=f)
        if tw > w:
            print("  too wide: %r %d > %d" % (s, tw, w))
        just, c = style["justification"], style["colour"]
        layer = Image.new("RGBA", im.size)
        ImageDraw.Draw(layer).text((x if just.startswith("left") else x + w - tw if just.startswith("right") else x + (w - tw) / 2, y + h / 2), s, font=f,
                                   anchor="lm", fill="#" + c[2:] + c[:2])
        im.alpha_composite(layer)

    def draw(self, im, e, ox=0, oy=0, remap=None):
        b, remap = e["bounds"], remap or {}
        if not self.shown(b):
            return
        x, y, w, h = map(int, b["bounds"].split())
        x, y = x + ox, y + oy
        kind, d = e["componentData"]["type"], e["componentData"]["data"]
        own = {r["key"]: remap.get(r["value"], r["value"]) for r in e["handle remapping"]["map"]}
        handle = lambda k="handleName": (own or remap).get(d[k], d[k])
        if kind in self.defs:
            for c in self.defs[kind]["componentsData"]:
                self.draw(im, c, x, y, own)
            self.outline(im, x, y, w, h)
        elif kind == "Label" and d["type"] == "Text":
            self.text(im, d["textStyle"], d["text"], x, y, w, h)
        elif kind == "Label" or d.get("knobType") == "ValueSlider":
            names, p = self.strings.get(handle()), self.params[handle()]
            self.text(im, d["textStyle"], names[self.step(handle(), len(names))] if names else p["text"], x, y, w, h)
        elif kind == "XYPad":
            s = self.pic(d["image"])
            px, py = self.params[d["xPositionHandle"]]["pos"], self.params[d["yPositionHandle"]]["pos"]
            im.alpha_composite(s, (max(0, round(x + px * w - s.width / 2)), max(0, round(y + (1 - py) * h - s.height / 2))))
            self.outline(im, x, y, w, h)
        elif d.get("numFrames"):
            s = self.pic(d.get("image") or d["filmStrip"])
            fh, k = s.height // d["numFrames"], self.step(handle(), d["numFrames"])
            f = s.crop((0, k * fh, s.width, (k + 1) * fh))
            im.alpha_composite(f if f.size == (w, h) else f.resize((w, h)), (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
        elif kind in ("Image", "Button"):
            name = d["image"] if kind == "Image" else d["onImage" if self.step(handle(), d["numButtonsInGroup"]) == d["buttonId"] else "offImage"]
            s = self.pic(name)
            if name != "clear.png":
                im.alpha_composite(s, (max(0, x), max(0, y)), (max(0, -x), max(0, -y)))
            if kind == "Button":
                self.outline(im, x, y, w, h)

    def outline(self, im, x, y, w, h):
        if self.areas:
            ImageDraw.Draw(im).rectangle((x, y, x + w, y + h), outline="#ff40ff")

    def page(self, tab):
        im = Image.new("RGBA", (1280, 628))
        for e in tab["componentDefinition"]["componentsData"]:
            self.draw(im, e)
        return im.convert("RGB")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dump")
    ap.add_argument("out")
    ap.add_argument("--fonts", default="")
    ap.add_argument("--only", default="")
    ap.add_argument("--areas", action="store_true")
    a = ap.parse_args()
    p = Preview(a.dump, a.fonts, a.areas)
    os.makedirs(a.out, exist_ok=True)
    for tab in p.tabs:
        if not a.only or tab["tabName"] in a.only.split(","):
            print(tab["tabName"])
            p.page(tab).save(os.path.join(a.out, "%d%d-%s.png" % (tab["fnKeyIndex"] + 1, tab["fnKeySubIndex"] + 1, tab["tabName"].lower())))


if __name__ == "__main__":
    main()
