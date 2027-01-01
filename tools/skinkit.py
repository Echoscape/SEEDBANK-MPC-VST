"""skinkit.py - writes MPC touch pages from a simple list of items, using only screen parts known to work on the hardware."""
import json


# ---------------------------------------------------------------- order-preserving JSON
# The MPC reads a skin's keys in order and relies on repeated "version" keys, so objects are lists of (key, value) pairs.


class Obj(list):
    pass


def O(*pairs):
    return Obj(list(pairs))


def dump_pairs(value, indent=0):
    pad = "  " * indent
    if isinstance(value, Obj):
        if not value:
            return "{}"
        return "{\n" + ",\n".join("%s  %s: %s" % (pad, json.dumps(k), dump_pairs(v, indent + 1)) for k, v in value) + "\n" + pad + "}"
    if isinstance(value, list):
        if not value:
            return "[]"
        return "[\n" + ",\n".join("%s  %s" % (pad, dump_pairs(v, indent + 1)) for v in value) + "\n" + pad + "]"
    return json.dumps(value)


# ---------------------------------------------------------------- the MPC's building blocks

def bounds(x, y, w, h, when=(), focus="No", hide=False, visible="Always"):
    pairs = [("version", 2 if when else 1), ("acceptsHWFocus", focus), ("showWhenDataModelInvalid", "Hide" if hide else "Show"),
             ("whenVisible", visible), ("boundsType", "Absolute"), ("bounds", "%d %d %d %d" % (x, y, w, h))]
    if when:
        pairs.append(("additionalInvalidatingHandles", list(when)))
    return Obj(pairs)


def entry(name, kind, data, b, handle=None):
    remap = [O(("key", "Data"), ("value", handle))] if handle else []
    return O(("version", 2), ("componentData", O(("version", 1), ("name", name), ("type", kind), ("data", data))),
             ("handle remapping", O(("version", 1), ("map", remap))), ("bounds", b))


def colour(css):
    if css.startswith("rgba"):
        r, g, b, a = [float(v) for v in css[5:-1].split(",")]
        return "%02x%02x%02x%02x" % (round(a * 255), int(r), int(g), int(b))
    return "ff" + css[1:].lower()


def text_style(em, css, just):
    # The MPC's text heights span ascent and descent: 1.52 times the size a browser is given.
    just = {"left": "left", "centre": "horizontallyCentred", "right": "right"}[just] + " verticallyCentred"
    return O(("version", 1), ("font", O(("version", 1), ("name", "Titillium Web"), ("style", "Bold"), ("height", float(round(em * 1.52))))),
             ("colour", colour(css)), ("justification", just), ("case", "Original"))


def component(children, actions=(), back="0", ignore=False):
    side = lambda: O(("version", 1), ("colour", back), ("image", ""))
    return O(("version", 2), ("actions", list(actions)), ("backgroundData", O(("version", 1), ("focussed", side()), ("unfocussed", side()))),
             ("ignoreMousePresses", ignore), ("disableCoarseDataWheel", False), ("componentsData", children))


def action(on, handler, extra=""):
    return O(("version", 1), ("onAction", on), ("handler", handler), ("handleName", "Data"), ("additionalData", extra))


def overlay(kind, *extra):
    lost = O(("version", 1), ("onAction", "Focus Lost"), ("handler", "Focus Lost"), ("handleName", "Focus Lost"), ("additionalData", ""))
    data = O(("version", 2 if kind == "KnobOverlay" else 1), ("version", 1), ("actions", [lost]), *extra, ("handleName", "Data"))
    return component([entry("overlay", kind, data, bounds(0, 0, 1280, 800))], back="ff060608", ignore=True)


# Touching a control brings its Q-Links up. Lists open on the first tap, knobs open the big editor on a double tap.
TAP_LIST = [action("Mouse Down", "Q-Link"), action("Mouse Down", "Show Overlay", "menu overlay"), action("Enter Pressed", "Show Overlay", "menu overlay")]
TAP_KNOB = [action("Mouse Down", "Q-Link"), action("Double Click", "Show Overlay", "knob overlay"), action("Enter Pressed", "Show Overlay", "knob overlay")]


def focus_ring(w, h):
    return entry("focus", "Focus", O(("version", 1), ("backgroundColour", "14ffffff"), ("outlineColour", "fff0f0ec"), ("backgroundInset", 4.0),
                                     ("outlineThickness", 2.0)), bounds(0, 0, w, h, visible="WhenFocussed"))


class Skin:
    def __init__(self, params):
        self.index = {p["name"]: p["index"] for p in params}
        self.choices = {p["name"]: p["choices"] or [str(n) for n in range(p["min"], p["max"] + 1)] for p in params}
        self.defs = {"knob overlay": overlay("KnobOverlay", ("overlayType", "Knob With Header"), ("scaleType", "Linear"), ("polarityType", "Unipolar"),
                                             ("showMinusSign", True)),
                     "menu overlay": overlay("MenuOverlay", ("withNumbers", False))}
        self.lists = set()

    def p(self, name):
        return "Parameter %d" % self.index[name]

    def when(self, tests):
        # (parameter, step, number of steps) or (parameter, first step, last step, number of steps)
        return [("IndexedEnabling" if len(t) == 3 else "RangedEnabling") + "/%s/%s" % ("/".join(map(str, t[1:])), self.p(t[0])) for t in tests]

    def shared(self, name, make):
        if name not in self.defs:
            self.defs[name] = make()
        return name

    def item(self, i):
        t, box = i["t"], [i[k] for k in "xywh"]
        w, h, param = i["w"], i["h"], i.get("param")
        tests = i.get("when") or []
        if tests and not isinstance(tests[0], list):
            tests = [tests]
        when = self.when(tests)

        def put(name, kind, data, handle=None, focus="No", hide=False):
            return entry(name, kind, data, bounds(*box, when=when, focus=focus, hide=hide or bool(when)), handle)

        if t == "pic":
            return [put(i["img"], "Image", O(("version", 2), ("imageType", "Regular"), ("colour", "0"), ("image", i["img"] + ".png")))]
        if t == "strip":
            return [put(i["img"], "Image", O(("version", 2), ("imageType", "FilmStrip"), ("colour", "0"), ("image", i["img"] + ".png"),
                                             ("numFrames", i["frames"]), ("handleName", self.p(param))))]
        if t == "button":
            return [put(param, "Button", O(("version", 2), ("onImage", i["img"] + ".png"), ("offImage", i["off"] + ".png"), ("buttonId", i["step"]),
                                           ("numButtonsInGroup", i["count"]), ("handleName", self.p(param)), ("gestureBehaviour", "Instant")))]
        if t == "value":
            return [put(param, "Label", O(("version", 1), ("textStyle", text_style(i["z"], i["col"], i["just"])), ("type", "Value"),
                                          ("handleName", self.p(param))), hide=True)]
        if t == "text":         # the MPC only draws a fixed text while its handle is valid, so it hangs on a parameter that always is
            return [put(i["str"], "Label", O(("version", 1), ("textStyle", text_style(i["z"], i["col"], i["just"])), ("type", "Text"),
                                             ("handleName", "Data"), ("text", i["str"])), handle="Parameter 0")]
        if t == "menu":
            self.lists.add(param)
            low = i["just"] == "low"
            top = round(h * .36) if low else 0
            style = text_style(i["z"], i["col"], "centre" if low else i["just"])
            shown = [] if not i["z"] else [entry("value", "Label", O(("version", 1), ("textStyle", style), ("type", "Value"), ("handleName", "Data")),
                                                 bounds(6, top, w - 12, h - top))]
            name = self.shared("list %dx%d %s %s %d" % (w, h, i["col"], i["just"], i["z"]), lambda: component([focus_ring(w, h)] + shown, TAP_LIST))
            return [put(name, name, O(("version", 1), ("handleName", "Data")), focus="Yes", handle=self.p(param))]
        if t == "drag":
            knob = O(("version", 4), ("knobType", "ValueSlider"), ("textStyle", text_style(i["z"], i["col"], "centre")), ("dragOrientation", "Vertical"),
                     ("handleName", "Data"))
            name = self.shared("drag %dx%d %s" % (w, h, i["col"]), lambda: component([focus_ring(w, h), entry("value", "Knob", knob, bounds(0, 0, w, h))], TAP_KNOB))
            return [put(name, name, O(("version", 1), ("handleName", "Data")), focus="Yes", handle=self.p(param))]
        if t == "knob":
            knob = O(("version", 3), ("knobType", "FilmStrip"), ("filmStrip", i["img"] + ".png"), ("numFrames", i["frames"]), ("invert", False),
                     ("dragOrientation", i["drag"]), ("handleName", "Data"))
            name = self.shared(i["img"], lambda: component([focus_ring(w, h), entry("knob", "Knob", knob, bounds(0, 0, w, h))], TAP_KNOB))
            return [put(name, name, O(("version", 1), ("handleName", "Data")), focus="Yes", handle=self.p(param))]
        if t == "xy":
            pad = put(i["px"], "XYPad", O(("version", 1), ("xPositionHandle", self.p(i["px"])), ("yPositionHandle", self.p(i["py"])), ("image", i["img"] + ".png")))
            if not i.get("shield"):
                return [pad]
            # this pad only shows where the finger is: an empty text on top takes the taps
            return [pad, put("shield", "Label", O(("version", 1), ("textStyle", text_style(22, "#ffffff", "centre")), ("type", "Text"), ("handleName", "Data"),
                                                  ("text", " ")), handle="Parameter 0")]
        raise ValueError(t)

    def tab(self, page):
        items = [e for i in page["items"] for e in self.item(i)]
        return O(("version", 1), ("tabName", page["name"]), ("fnKeyIndex", page["fn"]), ("fnKeySubIndex", page["sub"]),
                 ("componentDefinition", component(items, back="ff060608")), ("qlinkBoundsData", []))


KNOB_ORDER = [13, 14, 15, 16, 9, 10, 11, 12, 5, 6, 7, 8, 1, 2, 3, 4]       # top row of knobs first


def knobs(index, names):
    at = dict(zip(KNOB_ORDER, names))
    return O(*[("Q-Link %d" % n, index[at[n]] if at.get(n) else -1) for n in range(1, 17)])
