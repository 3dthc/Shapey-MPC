#!/usr/bin/env python3
"""Draws Shapey EQ's skin in its four themes and writes the layout that places the live controls on top.

    python3 tools/make_skin_art.py          # needs: pip install playwright && playwright install chromium

Writes vst/artwork/bg_<theme>.svg, vst/images/*.png (knob filmstrips, band switches, the curve column filmstrip,
arrows, bypass) and vst/layout.conf. All of it is committed, so a normal build does not run this.
Coordinates are the skin's (1280 x 628); layout.conf's are the same plus 86 on y.
"""
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
VST = os.path.join(HERE, "..", "vst")
# Titillium Web from the toolchain checkout next to this repo (as in ~/mpc-vst-plugins)
FONT = os.environ.get("SHAPEY_FONTS") or os.path.join(HERE, "..", "..", "mpc-vst-plugins", "tools", "html_art", "fonts")
Y = 86   # layout y = skin y + 86
# ---------------------------------------------------------------- themes
# f0/f1: gradient stops. nat/sharp: (face0, face1, stroke, ink) for a lit and an unlit key. led_*: the lit key's bar.
BASE = dict(amber=("#f2a33a", "#ffc76e", "#1d1407"))
THEMES = [
    ("grey", "Grey", dict(
        bg=("#2c2f34", "#1b1d21"), hdr=("#383c42", "#272a2f"), panel=("#373b41", "#25282c"), line="#4b5159",
        ink="#eef1f4", dim="#9aa3ad", sub="#9d5cff", hint="#7a838d", accent="#9d5cff", accent_hi="#c9a3ff",
        field="#191b1f", field_line="#4b5159", arrow="#9d5cff",
        bezel=("#3a3e44", "#1c1e22"), disc=("#55309a", "#2d1a57", "#150c2b"), ring="#9d5cff", glow=.55,
        tick="#4b5159", tick_major="#727b85", tick_zero="#c9a3ff", tick_label="#9aa3ad",
        note="f7f2ff", cents="c9a3ff", knob_name="eef1f4", knob_value="c9a3ff",
        kface=("#40454c", "#1d2024"), ktrack="#4b5159", karc="#9d5cff", kpointer="#c9a3ff",
        nat_on=("#f6f8fa", "#c8ced5", "#8d959e", "#1b1e22"), nat_off=("#4a4f57", "#3b3f46", "#41464d", "#7f8791"),
        sharp_on=("#2d3137", "#16181b", "#565c64", "#eef1f4"), sharp_off=("#202327", "#17191c", "#2f3338", "#5b626a"),
        led_nat="#9d5cff", led_sharp="#9d5cff", byp_off=("#191b1f", "#4b5159", "#aab3bd"), byp_on=BASE["amber"])),
    ("classic", "Classic", dict(                                                   # MPC-style: grey, black, white and red
        bg=("#4a4d52", "#33363a"), hdr=("#55595e", "#3e4146"), panel=("#1c1d1f", "#101113"), line="#5c6066",
        ink="#ffffff", dim="#b4b8bd", sub="#e3242b", hint="#8e9399", accent="#e3242b", accent_hi="#ff4d52",
        field="#0e0f10", field_line="#26282b", arrow="#e3242b",
        bezel=("#5a5e63", "#2a2c2f"), disc=("#26282b", "#141516", "#09090a"), ring="#e3242b", glow=.45,
        tick="#55595e", tick_major="#c9cdd2", tick_zero="#ff4d52", tick_label="#c9cdd2",
        note="ffffff", cents="ff6a6e", knob_name="ffffff", knob_value="ff6a6e",
        kface=("#2c2e31", "#0b0c0d"), ktrack="#3a3d41", karc="#e3242b", kpointer="#ffffff",
        nat_on=("#ffffff", "#dfe2e5", "#9ba0a6", "#111214"), nat_off=("#55595e", "#45484d", "#4c5055", "#8e9399"),
        sharp_on=("#2a2c2f", "#0b0c0d", "#4a4d52", "#ffffff"), sharp_off=("#1a1b1d", "#111213", "#2a2c2f", "#5f6368"),
        led_nat="#e3242b", led_sharp="#ff4d52", byp_off=("#0e0f10", "#26282b", "#c9cdd2"), byp_on=("#e3242b", "#ff6a6e", "#ffffff"))),
    ("white", "White", dict(                                                       # white, grey and black with orange
        bg=("#eef0f3", "#dde1e5"), hdr=("#fbfcfd", "#e7eaee"), panel=("#f8f9fb", "#e2e6ea"), line="#b9c0c8",
        ink="#121417", dim="#5f6873", sub="#f26b1d", hint="#7f8893", accent="#f26b1d", accent_hi="#ff8a3d",
        field="#15171a", field_line="#15171a", arrow="#ff8a3d",
        bezel=("#d5dae0", "#aab2bb"), disc=("#2b2f34", "#17191c", "#0b0c0e"), ring="#f26b1d", glow=.35,
        tick="#a1a9b2", tick_major="#4a525b", tick_zero="#f26b1d", tick_label="#4a525b",
        note="ffffff", cents="ff8a3d", knob_name="121417", knob_value="d9560f",
        kface=("#2e3237", "#0f1113"), ktrack="#c3c9d0", karc="#f26b1d", kpointer="#ffffff",
        nat_on=("#ffffff", "#e9ecef", "#9aa2ab", "#121417"), nat_off=("#cdd2d8", "#b9bfc6", "#a8afb7", "#7d858f"),
        sharp_on=("#2e3237", "#0f1113", "#0f1113", "#ffffff"), sharp_off=("#90979f", "#7d848c", "#757c84", "#50575f"),
        led_nat="#f26b1d", led_sharp="#ff8a3d", byp_off=("#ffffff", "#b9c0c8", "#121417"), byp_on=("#f26b1d", "#ff8a3d", "#ffffff"))),
    ("silver", "Silver", dict(
        bg=("#cdd2d8", "#9ea6ae"), hdr=("#e3e7eb", "#bcc2c9"), panel=("#dde1e6", "#b5bcc4"), line="#8b939c",
        ink="#14181d", dim="#48505a", sub="#0a6fb0", hint="#5c646e", accent="#0a6fb0", accent_hi="#0a6fb0",
        field="#1b1f24", field_line="#5f6770", arrow="#6fd8ff",
        bezel=("#e4e8ec", "#8e969f"), disc=("#2b5d85", "#173650", "#0c1b29"), ring="#0a6fb0", glow=.35,
        tick="#7a828b", tick_major="#2f363e", tick_zero="#0a6fb0", tick_label="#3a424b",
        note="f2f8ff", cents="9fdcff", knob_name="14181d", knob_value="0a4f80",
        kface=("#3a3e44", "#14171a"), ktrack="#9aa2ab", karc="#0a6fb0", kpointer="#ffffff",
        nat_on=("#ffffff", "#e3e7eb", "#8b939c", "#14181d"), nat_off=("#aeb5bd", "#99a0a8", "#8b939c", "#5f6873"),
        sharp_on=("#2e3237", "#101215", "#101215", "#e9ecef"), sharp_off=("#6f767e", "#5e646b", "#565c63", "#3c4249"),
        led_nat="#0a6fb0", led_sharp="#3fb0ff", byp_off=("#1b1f24", "#5f6770", "#cfd6dd"), byp_on=BASE["amber"])),
]


def _font_css():
    """Titillium Web as embedded @font-face rules: the SVG is drawn as a separate image, which can't load fonts from
    files, so the background and the pictures carry the font themselves."""
    import base64
    rules = []
    for w, f in ((400, "TitilliumWeb-Regular.ttf"), (600, "TitilliumWeb-SemiBold.ttf"), (700, "TitilliumWeb-Bold.ttf")):
        p = os.path.join(FONT, f)
        if not os.path.exists(p):
            raise SystemExit("make_skin_art: %s not found (set TUNEY_FONTS to the Titillium Web folder)" % p)
        rules.append('@font-face{font-family:"Titillium Web";font-weight:%d;src:url(data:font/ttf;base64,%s)}'
                     % (w, base64.b64encode(open(p, "rb").read()).decode()))
    return "".join(rules)


FONT_CSS = _font_css()
TF = "font-family:'Titillium Web',sans-serif"


def grad(id_, stops, vertical=True):
    return '<linearGradient id="%s" x2="%d" y2="%d">%s</linearGradient>' % (
        id_, 0 if vertical else 1, 1 if vertical else 0,
        "".join('<stop offset="%g" stop-color="%s"/>' % (i / max(1, len(stops) - 1), c) for i, c in enumerate(stops)))


# ---------------------------------------------------------------- finish (shared by every theme)
# grain: fine noise over the plate; brushed: horizontal brushed-metal streaks; gloss: strength of the top sheen
FINISH = {"grey": dict(grain=.07, brushed=0, gloss=.09), "classic": dict(grain=.08, brushed=0, gloss=.09),
          "white": dict(grain=.035, brushed=0, gloss=.45), "silver": dict(grain=.02, brushed=.20, gloss=.35)}
def common_defs():
    return ('<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".85" '
            'numOctaves="2" seed="7"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 .9 -.35"/></filter>'
            '<filter id="brushed" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency=".004 .9" '
            'numOctaves="3" seed="3"/><feColorMatrix values="0 0 0 0 1  0 0 0 0 1  0 0 0 0 1  0 0 0 1.4 -.55"/></filter>'
            '<filter id="drop" x="-10%" y="-10%" width="120%" height="130%"><feDropShadow dx="0" dy="4" stdDeviation="6" flood-opacity=".45"/></filter>'
            '<filter id="soft" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3.5"/></filter>'
            '<filter id="blur8" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8"/></filter>'
            '<linearGradient id="bevel" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".22"/><stop offset=".12" stop-color="#fff" stop-opacity="0"/>'
            '<stop offset=".88" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".35"/></linearGradient>'
            '<linearGradient id="chrome" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff" stop-opacity=".55"/>'
            '<stop offset=".45" stop-color="#fff" stop-opacity=".05"/><stop offset=".55" stop-color="#000" stop-opacity=".1"/>'
            '<stop offset="1" stop-color="#000" stop-opacity=".5"/></linearGradient>'
            '<linearGradient id="inset" x2="0" y2="1"><stop stop-color="#000" stop-opacity=".55"/><stop offset=".35" stop-color="#000" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#fff" stop-opacity=".06"/></linearGradient>'
            '<radialGradient id="vignette" cx=".5" cy=".45" r=".75"><stop offset=".55" stop-color="#000" stop-opacity="0"/>'
            '<stop offset="1" stop-color="#000" stop-opacity=".35"/></radialGradient>'
            '<linearGradient id="glass" x2="0" y2="1"><stop stop-color="#fff" stop-opacity=".22"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>')


def gloss_grad(g):
    return ('<linearGradient id="gloss" x2="0" y2="1"><stop stop-color="#fff" stop-opacity="%g"/>'
            '<stop offset=".45" stop-color="#fff" stop-opacity="%g"/><stop offset=".46" stop-color="#fff" stop-opacity="0"/></linearGradient>' % (g, g * .35))


def panel(path, t, fin):
    """A raised panel: soft shadow, fill, top sheen, bevelled edge."""
    return ('<path d="%s" fill="url(#pnl)" filter="url(#drop)"/>'
            '<path d="%s" fill="url(#gloss)" opacity=".6"/>'
            '<path d="%s" fill="none" stroke="url(#bevel)" stroke-width="2"/>'
            '<path d="%s" fill="none" stroke="%s"/>' % (path, path, path, path, t["line"]))


def bypass_svg(slug, t, on):
    _, _, w, h = BYPASS
    fill, stroke, ink = t["byp_on" if on else "byp_off"]
    rr = (h - 4) // 2
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><defs>%s<filter id="gl" x="-20%%" y="-50%%" width="140%%" height="200%%">'
            '<feGaussianBlur stdDeviation="3"/></filter></defs>'
            '%s<rect x="2" y="2" width="%d" height="%d" rx="%d" fill="%s"/><rect x="2" y="2" width="%d" height="%d" rx="%d" fill="url(#gloss)"/>'
            '<rect x="2.5" y="2.5" width="%d" height="%d" rx="%d" fill="none" stroke="%s" stroke-width="1.5"/>'
            '<text x="%g" y="%g" text-anchor="middle" dominant-baseline="central" style="%s;font-weight:700;font-size:18px;letter-spacing:3px" fill="%s">BYPASS</text></svg>') % (
        w, h, gloss_grad(.35 if on else .12),
        ('<rect x="4" y="4" width="%d" height="%d" rx="%d" fill="%s" filter="url(#gl)" opacity=".8"/>' % (w - 8, h - 8, rr, fill)) if on else "",
        w - 4, h - 4, rr, fill, w - 4, h - 4, rr, w - 5, h - 5, rr, stroke, w / 2, h / 2 + 1, TF, ink)


def arrow_svg(t, side, pressed):
    """A ◀ or ▶ for an arrows selector, on a transparent square (the field is in the background)."""
    w, h = ARROW_W, SEL_H
    cx, cy = w / 2, h / 2
    d = -1 if side == "prev" else 1
    col = t["arrow"]
    back = ('<rect x="3" y="3" width="%d" height="%d" rx="7" fill="#fff" opacity=".10"/>' % (w - 6, h - 6)) if pressed else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d">%s<path d="M%g %gL%g %gL%g %gZ" fill="%s"/></svg>' % (
        w, h, back, cx + 8 * d, cy, cx - 7 * d, cy - 11, cx - 7 * d, cy + 11, col))


FRAMES = 128


def render_pngs(items):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page()
        for path, svg, w, h in items:
            pg.set_viewport_size({"width": w, "height": min(h, 16384)})
            pg.set_content("<html><head><style>%s html,body{margin:0;background:transparent}</style></head><body>%s</body></html>" % (FONT_CSS, svg))
            pg.wait_for_timeout(50)
            pg.screenshot(path=path, omit_background=True, full_page=True)
        b.close()


# ---------------------------------------------------------------- geometry (skin coordinates)
HDR_H = 80
TITLE_W = 152
SEL_Y, SEL_H = 24, 50
ARROW_W = 64
THEME_SEL = (884, 228)                                   # x, w of the THEME selector
BYPASS = (1196, 49, 136, 50)                             # cx, cy, w, h
MASTER = (640, 49)                                       # the master knob (knob at the left, value at its right)
ANALYZER = (362, 49, 170, 50)                            # the analyzer switch: cx, cy, w, h
NBAR, BAR_STEPS = 72, 24                                 # analyzer: a soft haze behind the curve, 72 columns, 0..24 (-60..0 dBFS)
FIELD_TEXT = 34

GRAPH = (16, 88, 1248, 198)                              # the display panel: x, y, w, h
NCOL, COL_W = 72, 16
PLOT_X, PLOT_Y, PLOT_H = 72, 97, 130                     # the curve area: 72 columns of 16 px from x 72, 130 px tall
LANE_Y, LANE_H = 229, 36                                 # under it, the lane with each band's numbered dot (top, height)
NDOT = 48                                                # places a dot can sit (24 px apart)
DOT = 34                                                 # a dot's size
CURVE_DB, CURVE_STEPS = 18, 60                           # -18 .. +18 dB in 60 steps (frame 30 = 0 dB)
F_LO, F_HI = 20.0, 20000.0

BANDS = [("LOW CUT", "cut", "#ff5a5f"), ("LOW SHELF", "shelf", "#ff9f40"), ("BELL 1", "bell", "#ffd84a"),
         ("BELL 2", "bell", "#5ee08a"), ("BELL 3", "bell", "#4ad6e8"), ("BELL 4", "bell", "#5b8cff"),
         ("HIGH SHELF", "shelf", "#b47cff"), ("HIGH CUT", "cut", "#ff6fc6")]
COLS_X0, COLS_Y, COL_PITCH, COLS_H = 16, 294, 156, 323   # the band columns under the graph
COL_PAD = 6                                              # space above a column's header row
BAND_BTN = (140, 38)                                     # a band's header row: w, h
POWER_W, PILL_W = 38, 100                                # in it: the on/off switch, then the TYPE field (tap: pick the type)
PICK_BOX = (COL_PITCH - 8, COLS_H - COL_PAD - BAND_BTN[1])   # a column's tap-to-select area, under its header
TYPE_TEXT = 22                                           # the TYPE field's text (MPC font height; vst/skin_post.py sets it)
TYPE_CELL = 118                                          # an option's width in the TYPE list (two columns)
TYPES = ["Bell", "Low Shelf", "High Shelf", "Low Cut", "High Cut", "Notch", "Band Pass"]
FREQ_R, SMALL_R = 28, 22
FREQ_NS, FREQ_VS, SMALL_NS, SMALL_VS = 28, 32, 28, 28   # knob name / value text heights (MPC font heights)


def knob_box(r, ns, vs):
    """height of a knob's touch box (picture, name, value) as the skin builder lays it out"""
    return 2 * r + 15 + round(1.2 * (ns + vs))
SCREEN = ("#111722", "#1a2331")                          # the graph is a dark display in every theme
CURVE = "#eaf4ff"


def plot_x(hz):
    return PLOT_X + NCOL * COL_W * math.log(hz / F_LO) / math.log(F_HI / F_LO)


def plot_y(db):
    return PLOT_Y + PLOT_H * (CURVE_DB - db) / (2 * CURVE_DB)


def band_x(i):
    return COLS_X0 + i * COL_PITCH


# ---------------------------------------------------------------- background
def background(slug, t):
    fin = FINISH[slug]
    gx, gy, gw, gh = GRAPH
    o = ['<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="628" viewBox="0 0 1280 628">', "<defs>",
         grad("bg", t["bg"]), grad("hdr", t["hdr"]), grad("pnl", t["panel"]), grad("scr", SCREEN), gloss_grad(fin["gloss"]),
         common_defs(), "<style>%s</style>" % FONT_CSS, "</defs>",
         '<rect width="1280" height="628" fill="url(#bg)"/>']
    if fin["brushed"]:
        o.append('<rect width="1280" height="628" filter="url(#brushed)" opacity="%g"/>' % fin["brushed"])
    if fin["grain"]:
        o.append('<rect width="1280" height="628" filter="url(#grain)" opacity="%g"/>' % fin["grain"])
    o.append('<rect width="1280" height="628" fill="url(#vignette)"/>')

    # header
    o.append('<rect width="1280" height="%d" fill="url(#hdr)" filter="url(#drop)"/>' % HDR_H)
    o.append('<rect width="1280" height="%d" fill="url(#gloss)" opacity=".7"/>' % (HDR_H * 34 // 80))
    o.append('<path d="M0 .5H1280" stroke="#fff" stroke-opacity=".18"/><path d="M0 %gH1280" stroke="#000" stroke-opacity=".45"/>' % (HDR_H - .5))
    mx, my = MASTER
    if True:      # one row: title, then the labels beside their controls
        o.append('<text x="24" y="%d" dominant-baseline="central" style="%s;font-weight:700;font-size:30px" fill="%s">SHAPEY</text>' % (HDR_H // 2, TF, t["ink"]))
        o.append('<text x="150" y="%d" dominant-baseline="central" style="%s;font-weight:600;font-size:15px;letter-spacing:2px" fill="%s">%s</text>' % (HDR_H // 2 + 1, TF, t["sub"], TITLE_SUB))
        for label, x in (("MASTER", mx - 96 - 82), ("THEME", THEME_SEL[0] - 62)):
            o.append('<text x="%d" y="%d" dominant-baseline="central" style="%s;font-weight:600;font-size:15px;letter-spacing:2px" fill="%s">%s</text>' % (x, HDR_H // 2 + 1, TF, t["dim"], label))
    for x, w in (THEME_SEL,):                           # (the master knob and its value sit on the header itself)
        o.append('<rect x="%g" y="%g" width="%d" height="%d" rx="8" fill="%s"/>' % (x, SEL_Y, w, SEL_H, t["field"]))
        o.append('<rect x="%g" y="%g" width="%d" height="%d" rx="8" fill="url(#inset)"/>' % (x, SEL_Y, w, SEL_H))
        o.append('<rect x="%g" y="%g" width="%d" height="%d" rx="8" fill="none" stroke="%s"/>' % (x + .5, SEL_Y + .5, w - 1, SEL_H - 1, t["field_line"]))
    x, w = THEME_SEL
    for dx in (x + ARROW_W, x + w - ARROW_W):
        o.append('<path d="M%g %gV%g" stroke="#fff" stroke-opacity=".08"/>' % (dx, SEL_Y + 7, SEL_Y + SEL_H - 7))

    # the display: a dark screen in every theme, with a frame from the theme
    o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="12" fill="url(#pnl)" filter="url(#drop)"/>' % (gx, gy, gw, gh))
    o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="12" fill="none" stroke="url(#bevel)" stroke-width="2"/>' % (gx, gy, gw, gh))
    o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="8" fill="url(#scr)"/>' % (gx + 6, gy + 6, gw - 12, gh - 12))
    o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="8" fill="url(#inset)"/>' % (gx + 6, gy + 6, gw - 12, gh - 12))
    x0, x1 = PLOT_X, PLOT_X + NCOL * COL_W
    for db in range(-18, 19, 6):
        y = plot_y(db)
        o.append('<path d="M%d %.1fH%d" stroke="#fff" stroke-opacity="%g"/>' % (x0, y, x1, .28 if db == 0 else .08))
        if db > -CURVE_DB:   # (no -18: it would sit on the 20 Hz label in the corner)
            o.append('<text x="%d" y="%.1f" text-anchor="end" dominant-baseline="central" style="%s;font-weight:600;font-size:20px" fill="#b3bdca">%s</text>' % (
            x0 - 8, y, TF, ("%+d" % db) if db else "0"))
    for hz, lab in ((20, "20"), (50, "50"), (100, "100"), (200, "200"), (500, "500"), (1000, "1k"), (2000, "2k"),
                    (5000, "5k"), (10000, "10k"), (20000, "20k")):
        x = plot_x(hz)
        o.append('<path d="M%.1f %dV%d" stroke="#fff" stroke-opacity="%g"/>' % (x, PLOT_Y, PLOT_Y + PLOT_H, .12 if lab in ("100", "1k", "10k") else .06))
        o.append('<text x="%.1f" y="%d" text-anchor="middle" style="%s;font-weight:600;font-size:20px" fill="#b3bdca">%s</text>' % (
            x, PLOT_Y + PLOT_H + 20, TF, lab))
    for hz in (30, 40, 60, 70, 80, 90, 300, 400, 600, 700, 800, 900, 3000, 4000, 6000, 7000, 8000, 9000):
        x = plot_x(hz)
        o.append('<path d="M%.1f %dV%d" stroke="#fff" stroke-opacity=".03"/>' % (x, PLOT_Y, PLOT_Y + PLOT_H))
    # glass sheen over the screen
    o.append('<rect x="%d" y="%d" width="%d" height="%d" rx="8" fill="url(#glass)" opacity=".35"/>' % (gx + 6, gy + 6, gw - 12, (gh - 12) // 2))

    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------- pictures
def analyzer_svg(on):
    """the analyzer switch: a dark pill with a little spectrum, lit when on"""
    _, _, w, h = ANALYZER
    ink = "#bcd6ff" if on else "#6d7682"
    bars = "".join('<rect x="%g" y="%g" width="4" height="%g" rx="1" fill="%s"/>' % (16 + 6 * i, h / 2 + 9 - v, v, ink)
                   for i, v in enumerate((6, 12, 17, 10, 14, 7)))
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><defs>'
            '<filter id="g" x="-20%%" y="-50%%" width="140%%" height="200%%"><feGaussianBlur stdDeviation="2.5"/></filter>'
            '<linearGradient id="f" x2="0" y2="1"><stop stop-color="%s"/><stop offset="1" stop-color="#0f1217"/></linearGradient></defs>'
            '%s<rect x="1.5" y="1.5" width="%d" height="%d" rx="9" fill="url(#f)" stroke="%s" stroke-opacity="%g" stroke-width="1.5"/>%s'
            '<text x="%g" y="%g" text-anchor="middle" dominant-baseline="central" style="%s;font-weight:700;font-size:16px;letter-spacing:2px" fill="%s">ANALYZER</text></svg>') % (
        w, h, "#262c35" if on else "#1b1f26",
        ('<rect x="3" y="3" width="%d" height="%d" rx="9" fill="none" stroke="#9fc4ff" stroke-width="3" filter="url(#g)" opacity=".7"/>' % (w - 6, h - 6)) if on else "",
        w - 3, h - 3, "#9fc4ff" if on else "#ffffff", .8 if on else .14, bars, w / 2 + 22, h / 2 + 1, TF, "#eef4ff" if on else "#8b949e")


def dot_svg(n, colour):
    """a band's numbered dot: a filled circle in the band's colour with its number"""
    c = DOT / 2
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><defs><filter id="g" x="-50%%" y="-50%%" width="200%%" height="200%%">'
            '<feGaussianBlur stdDeviation="1.8"/></filter></defs>'
            '<circle cx="%g" cy="%g" r="%g" fill="%s" opacity=".55" filter="url(#g)"/>'
            '<circle cx="%g" cy="%g" r="%g" fill="%s" stroke="#0b0e13" stroke-width="2"/>'
            '<text x="%g" y="%g" text-anchor="middle" dominant-baseline="central" style="%s;font-weight:700;font-size:19px" fill="#0b0e13">%d</text></svg>') % (
        DOT, DOT, c, c, c - 1, colour, c, c, c - 2.5, colour, c, c + .5, TF, n)


LANE_FRAMES = 128


TOUCH_W = 64                                             # the touch glow's width (wider than a column, centred on it)


HALO = (76, 36)


ICONS = [  # a band's shape by type, in the TYPE list's order: Bell, Low Shelf, High Shelf, Low Cut, High Cut, Notch, Band Pass
    "M-18 0H-9Q-4 -10 0 -10T9 0H18M-9 0Q-4 10 0 10T9 0", "M-18 -8H-7Q0 -8 4 0H18M-18 8H-7Q0 8 4 0",
    "M18 -8H7Q0 -8 -4 0H-18M18 8H7Q0 8 -4 0", "M-16 10Q-8 -7 2 -7H18", "M16 10Q8 -7 -2 -7H-18",
    "M-18 -7H-9Q-3 -7 0 10Q3 -7 9 -7H18", "M-18 10Q-6 10 -3 -3Q0 -12 3 -3Q6 10 18 10"]


def icon_svg(kind, colour, on):
    w, h = ICON
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="%d" height="%d" fill="#fff" opacity=".012"/>'
            '<g transform="translate(%g %g)" fill="none" stroke="%s" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" opacity="%g">'
            '<path d="%s"/></g></svg>') % (w, h, w, h, w / 2, h / 2, colour if on else "#8793a3", 1 if on else .45, ICONS[kind])


def tint_svg(w, h, colour):
    """behind the selected band's icon and values"""
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="%d" height="%d" rx="8" fill="%s" opacity=".20"/></svg>'
            % (w, h, w, h, colour))


def ring_svg():
    """around the selected band's point"""
    w = DOT + 8
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><circle cx="%g" cy="%g" r="%g" fill="none" stroke="#fff" stroke-width="2.5"/></svg>'
            % (w, w, w / 2, w / 2, w / 2 - 2))


# ---------------------------------------------------------------- what skin_post.py adds to the built skin: parts of Akai's SDK
# the layout file has no word for (docs/ui-reference.md 6.1 ColourBar sliders, 6.2 ValueSlider, 6.13 Envelope, 6.14 XYPad)
def extra():
    """{"defs": [..], "kids": [..]} by parameter key ("$key"); skin_post.py puts the numbers in. All of it goes under the
    graph's touch pad, which therefore takes every touch on the graph"""
    import json as _json
    P = [q["key"] for q in _json.load(open(os.path.join(VST, "params.json")))["params"]]
    par = lambda k: "Parameter %d" % P.index(k)
    W, y, h = NCOL * COL_W, PLOT_Y, PLOT_H
    CLEAR = "00000000"
    def bar(k, c, n, colour, bip):               # MPC draws a ColourBar 2 px inside its box on every side (measured on a Live II)
        return {"b": (c * W // n, 0, W // n + 4, h + 4), "type": "Slider", "data": {
            "version": 2, "sliderType": "ColourBar", "direction": "Vertical", "backgroundColour": "00000000",
            "outlineColour": "00000000", "valueColour": colour, "isBipolar": bip, "handleName": par("%s%d" % (k, c))}}
    def edge(k, c, colour):                      # a bar around a column's edge; the first and the last are half as wide
        cw, x0 = W // FINE, max(0, c * W // FINE - W // FINE // 2)
        b = bar(k, c, FINE, colour, True)
        b["b"] = (x0, 0, min(W, c * W // FINE + cw // 2) - x0 + 4, h + 4)
        return b
    # the curve's line: Akai's "Pitch" envelope (ui-reference.md 6.13) draws one through its levels. Measured on a Live II, with
    # every time at 1: it starts 2 px inside its box on every side, then five stretches of (width - 7) / 5 px, the fourth always
    # flat. So a piece shows its first three (four values), and only the middle of them: the pieces overlap and are cut where
    # both draw the same straight line, which hides the joins
    levels = ("Level1", "Level2", "Level3", "Sustain", "Level5")
    def envelope(colour, width):
        return {"type": "Envelope", "data": dict(
            [("version", 1), ("envelopeType", "Pitch"), ("envelopeStyle", "WithoutHeader"), ("envelopeName", "Curve"),
             ("backgroundColour", CLEAR), ("scaleColour", CLEAR), ("lineColour", colour), ("fillColour", CLEAR), ("highlightColour", CLEAR),
             ("lineWidth", width), ("handleWidth", 0), ("handleHeight", 0), ("handleShape", "Circle"), ("handleLineWidth", 0),
             ("handleLineColour", CLEAR), ("handleFillColour", CLEAR), ("handleTextColour", CLEAR), ("handleLineWidthOnPressed", 0),
             ("handleLineColourOnPressed", CLEAR), ("handleFillColourOnPressed", CLEAR), ("handleTextColourOnPressed", CLEAR),
             ("handleArrowLineColourOnPressed", CLEAR), ("handleArrowFillColourOnPressed", CLEAR)]
            + [("pitchEnvelope%sHandle" % s, par("step") if s in ("Delay", "Attack", "Decay", "Release") else "L%d" % min(3, levels.index(s)))
               for s in ("Level1", "Delay", "Level2", "Attack", "Level3", "Decay", "Sustain", "Release", "Level5")]
            + [("forceHideShapeHandles", True), ("forceCurveShape", 0.5), ("curveType", "Quadratic")])}
    def line(name, key, n, colour, width, when=()):
        """a line through n + 1 values, key0 .. key<n> (definitions, page parts)"""
        cw = W // n
        d = [{"key": name + "0", "size": (5 * cw // 2, h + 4), "kids": [dict(envelope(colour, width), b=(-2, 0, 5 * cw + 7, h + 4))]},
             {"key": name, "size": (2 * cw, h + 4), "kids": [dict(envelope(colour, width), b=(-2 - cw // 2, 0, 5 * cw + 7, h + 4))]}]
        k = []
        for c in range(0, n - 1, 2):                 # the piece from value c: shown from half a column in to half a column before its end
            a, b = c * cw + (cw // 2 if c else 0), min(W, c * cw + 5 * cw // 2)
            k.append({"b": (PLOT_X + a, y - 2, b - a, h + 4), "type": name if c else name + "0", "when": list(when),
                      "map": [("L%d" % q, par("%s%d" % (key, min(n, c + q)))) for q in range(4)]})
        return d, k
    box = (PLOT_X - 2, y - 2, W + 4, h + 4)
    # the analyzer (only while it's on: an empty bar still draws a pixel or two), then the curve's fill
    on = ["IndexedEnabling/1/2/" + par("analyzer")]
    # the analyzer as Logic's Channel EQ draws it: a thin, detailed line, no fill
    an_defs, an_line = line("spAnLine", "n", FINE // 2, "c8b9adbd", 2, on)
    curve_defs, segs = line("spSeg", "k", FINE, "ffdcebff", 4)
    # no fill under the whole curve (as Logic's and FabFilter's): each of its values costs MPC screen work that, on a Live II,
    # took audio blocks while dragging (2026-12-14); the selected band's own fill stays
    defs = an_defs + curve_defs
    kids = list(an_line)
    for i, (_, _, col) in enumerate(BANDS):      # the selected band's shape: one set of bars per colour, only its own shown
        defs.append({"key": "spShape%d" % i, "size": box[2:], "kids": [edge("e", c, "66" + col[1:]) for c in range(FINE + 1)]})
        kids.append({"b": box, "type": "spShape%d" % i, "when": ["IndexedEnabling/%d/%d/%s" % (i, NB, par("sel"))]})
    kids += segs
    for i in range(NB):
        on = "IndexedEnabling/1/2/" + par("b%d_on" % (i + 1))
        # (an XYPad keeps its whole picture inside its box: the box is half a picture bigger all round, so the middle lands right)
        for img, m, when in (("sp_ring.png", DOT // 2 + 4, [on, "IndexedEnabling/%d/%d/%s" % (i, NB, par("sel"))]), ("sp_point_%d.png" % (i + 1), DOT // 2, [on])):
            kids.append({"b": (PLOT_X - m, y - m, W + 2 * m, h + 2 * m), "type": "XYPad", "when": when, "data": {
                "version": 1, "xPositionHandle": par("b%d_freq" % (i + 1)), "yPositionHandle": par("dy_%d" % (i + 1)), "image": img}})
    # the values: text you drag up and down, in the band's colour (grey while the band is off)
    def value(key, colour, size):
        defs.append({"key": key, "size": size, "value": colour, "height": VAL_TEXT})
    vw, vh = COL_PITCH - 4, ROW_H
    for i, (_, _, col) in enumerate(BANDS):
        value("spVal%d" % i, "ff" + col[1:], (vw, vh))
    value("spValOff", "ff8a95a3", (vw, vh))
    for i in range(NB):
        for r, f in enumerate(("freq", "x", "q")):
            for on in (0, 1):
                kids.append({"b": (band_x(i) + 2, VAL_Y + r * ROW_H, vw, vh), "type": "spVal%d" % i if on else "spValOff", "name": f.upper(),
                             "handle": par("b%d_%s" % (i + 1, f)), "focus": True, "when": ["IndexedEnabling/%d/2/%s" % (on, par("b%d_on" % (i + 1)))]})
    for n, (slug, _, t) in enumerate(THEMES):
        value("spMaster%d" % n, "ff" + t["ink"].lstrip("#"), (134, 44))
        kids.append({"b": (MASTER[0] - 92, 7, 134, 44), "type": "spMaster%d" % n, "name": "MASTER", "handle": par("master"), "focus": True,
                     "when": ["IndexedEnabling/%d/%d/%s" % (n, len(THEMES), par("theme"))]})
    return {"defs": defs, "kids": kids, "images": ["sp_ring.png"] + ["sp_point_%d.png" % (i + 1) for i in range(NB)]}


# ---------------------------------------------------------------- layout.conf
def layout():
    L = ["# %s -- 3DTHC." % ("Shapey EQ" if NB == 8 else "Shapey 5-Band EQ") + " Written by tools/make_skin_art.py: edit the design there and rerun it, not this file.",
         "# One page: master and theme on top, the curve display, then one column per band (switch, FREQ, GAIN or SLOPE, Q).",
         "# Every themed part is one line per theme (when=theme:<n>). Coordinates are layout space (skin y + 86).", "",
         "theme_ink=e6eef6", "theme_ink_dim=7d8b9a", "theme_accent=d7dce2", "theme_accent_hi=ffffff", "theme_line=2b3746",
         "theme_box=10151b", "theme_lcd=0a0e13", "theme_seg_active=d7dce2", "theme_seg_inactive=121820", "theme_seg_active_tx=06121c",
         "art_css=popup.css", "", "[tab SHAPEY]"]
    for n, (slug, name, _) in enumerate(THEMES):
        L.append('art file="artwork/bg_%s.svg" when=theme:%d' % (slug, n))
    x, w = THEME_SEL
    L += ["", "# theme: value between the arrows",
          'readout cx=%d cy=%d w=%d h=%d box=0 tsize=%d tcolor=eef1f4 label="THEME" key=theme' % (
              x + w // 2, SEL_Y + SEL_H // 2 + Y, w - 2 * ARROW_W - 8, SEL_H, FIELD_TEXT)]
    ax, ay, aw, ah = ANALYZER
    L += ["", "# the analyzer: a switch in the header, and a 72-column haze behind everything on the graph (display only)",
          'toggle cx=%d cy=%d key=analyzer label="ANALYZER" img=images/analyzer_off.png img_on=images/analyzer_on.png w=%d h=%d ns=0' % (
              ax, ay + Y, aw, ah)]
    L += ["", "# a tap on a band's values selects it (under the values and the TYPE); the selected one is tinted"]
    for i in range(NB):
        cx = band_x(i) + COL_PITCH // 2
        L.append('button cx=%d cy=%d w=%d h=%d key=pick_%d label="" img=images/blank.png img_on=images/blank.png' % (
            cx, TYPE_Y + VALS_H // 2 + Y, COL_PITCH - 8, VALS_H, i + 1))
        L.append('button cx=%d cy=%d w=%d h=%d key=noop label="" img=images/tint_low_%d.png img_on=images/tint_low_%d.png when=sel:%d' % (
            cx, TYPE_Y + VALS_H // 2 + Y, COL_PITCH - 8, VALS_H, i + 1, i + 1, i))
        L.append('button cx=%d cy=%d w=%d h=%d key=noop label="" img=images/tint_top_%d.png img_on=images/tint_top_%d.png when=sel:%d' % (
            cx, ICON_Y + ICON[1] // 2 + Y, ICON[0], ICON[1], i + 1, i + 1, i))
    L += ["", "# the graph's touch pad (skin_post.py makes this slider an XYPad, x = px, y = py, and puts the curve, the analyzer, the",
          "# points and the values in right below it): a touch grabs the nearest numbered point and drags it anywhere"]
    m = DOT // 2 + 4                                      # the points' boxes reach past the pad: this keeps touches off them there
    L.append('button cx=%d cy=%d w=%d h=%d key=noop label="" img=images/cover.png img_on=images/cover.png' % (
        PLOT_X + NCOL * COL_W // 2, PLOT_Y + PLOT_H // 2 + Y, NCOL * COL_W + 2 * m, PLOT_H + 2 * m))
    L.append('slider_h cx=%d cy=%d w=%d h=%d ns=0 vs=8 strip=images/lane.png frames=%d label="PAD" key=px' % (
        PLOT_X + NCOL * COL_W // 2, PLOT_Y + PLOT_H // 2 + Y, NCOL * COL_W, PLOT_H, LANE_FRAMES))
    L += ["", "# above the graph, each band's shape: a tap switches the band on or off. Below it, its TYPE (a tap opens the list)"]
    for i in range(NB):
        cx = band_x(i) + COL_PITCH // 2
        for k in range(len(TYPES)):
            L.append('toggle cx=%d cy=%d key=b%d_on label="ON" img=images/icon_%d_off.png img_on=images/icon_%d_%d.png w=%d h=%d ns=0 when=b%d_type:%d' % (
                cx, ICON_Y + ICON[1] // 2 + Y, i + 1, k, i + 1, k, ICON[0], ICON[1], i + 1, k))
        L.append('popup cx=%d cy=%d w=%d h=%d label="TYPE" key=b%d_type field=none accent=c9d2de cols=2 cw=%d options="%s"' % (
            cx, TYPE_Y + ROW_H // 2 + Y, PILL_W, ROW_H, i + 1, TYPE_CELL, ",".join(TYPES)))
    bx, by, bw, bh = BYPASS
    for n, (slug, _, t) in enumerate(THEMES):
        L += ["", "# ---- theme %d: %s" % (n, slug)]
        L.append('toggle cx=%d cy=%d key=bypass label="BYPASS" img=images/%s_bypass_off.png img_on=images/%s_bypass_on.png w=%d h=%d ns=0 when=theme:%d' % (
            bx, by + Y, slug, slug, bw, bh, n))
        x, w = THEME_SEL
        for side, ax in (("prev", x + ARROW_W // 2), ("next", x + w - ARROW_W // 2)):
            L.append('button cx=%d cy=%d w=%d h=%d key=theme_%s label="" img=images/%s_arrow_%s.png img_on=images/%s_arrow_%s_on.png when=theme:%d' % (
                ax, SEL_Y + SEL_H // 2 + Y, ARROW_W, SEL_H, side, slug, side, slug, side, n))
    L += ["", "# Q-Links: one column of four per band (freq, gain or slope, Q, type), then master"]
    ql = []
    for i, (name, kind, col) in enumerate(BANDS):
        ql += ["b%d_freq" % (i + 1), "b%d_x" % (i + 1), "b%d_q" % (i + 1), "b%d_type" % (i + 1)]
    # ONE Q-Link page (MPC makes each qlinks line a swipeable page with the same screen): 16 knobs at most.
    # 8 bands: each band's frequency and gain / slope; 5 bands: frequency, gain / slope and Q, then master
    if NB == 8:
        keys = [k for i in range(NB) for k in ("b%d_freq" % (i + 1), "b%d_x" % (i + 1))]
    else:
        keys = [k for i in range(NB) for k in ("b%d_freq" % (i + 1), "b%d_x" % (i + 1), "b%d_q" % (i + 1))] + ["master"]
    L.append('qlinks "SHAPEY" = %s' % ",".join(keys))
    L.append("")
    return "\n".join(L)


# ---------------------------------------------------------------- Shapey 5-Band EQ (SHAPEY_BANDS=5): its own geometry
NB = int(os.environ.get("SHAPEY_BANDS", "8"))
NLANES = 1                                               # lanes under the curve: one shared (8 bands) or one per band (5)
TITLE_SUB = "PARAMETRIC EQ"
HDR_H = 58                                               # one slim header row
SEL_Y, SEL_H, ARROW_W = 10, 38, 48
THEME_SEL, BYPASS, MASTER, ANALYZER, FIELD_TEXT = (922, 200), (1200, 29, 120, 38), (662, 29), (385, 29, 170, 38), 30
GRAPH = (6, 60, 1268, 566)                               # one dark screen: shapes, graph, values
PLOT_Y, PLOT_H = 112, 288                                # (the engine's FINE_H is the same 288)
ICON_Y, TYPE_Y, ROW_H = 68, 427, 48                      # the shapes' row; TYPE and, 48 px each (big text: read while standing), frequency, gain / slope, Q
VAL_Y, VALS_H = TYPE_Y + ROW_H, 4 * ROW_H
FINE = 144                                               # the curve's columns, 8 px each (4 px ones moved slower on a Live II)
DOT, PILL_W, TYPE_TEXT, TYPE_CELL, VAL_TEXT = 34, 148, 38, 118, 44
if NB == 5:
    VST = os.path.join(HERE, "..", "vst5")
    TITLE_SUB = "5-BAND EQ"
    BANDS = [("LOW CUT", "cut", "#ff5a5f"), ("LOW SHELF", "shelf", "#ff9f40"), ("BELL", "bell", "#ffd84a"),
             ("HIGH SHELF", "shelf", "#b47cff"), ("HIGH CUT", "cut", "#ff6fc6")]
    COL_PITCH = 249
    PILL_W, TYPE_TEXT, TYPE_CELL, VAL_TEXT = 230, 42, 140, 44
ICON = (COL_PITCH - 8, 38)


def main():
    os.makedirs(os.path.join(VST, "artwork"), exist_ok=True)
    img = os.path.join(VST, "images")
    os.makedirs(img, exist_ok=True)
    items = []
    for slug, _, t in THEMES:
        with open(os.path.join(VST, "artwork", "bg_%s.svg" % slug), "w") as f:
            f.write(background(slug, t) + "\n")
        for on in (0, 1):
            items.append((os.path.join(img, "%s_bypass_%s.png" % (slug, "on" if on else "off")), bypass_svg(slug, t, on), BYPASS[2], BYPASS[3]))
        for side in ("prev", "next"):
            for pressed in (0, 1):
                items.append((os.path.join(img, "%s_arrow_%s%s.png" % (slug, side, "_on" if pressed else "")),
                              arrow_svg(t, side, pressed), ARROW_W, SEL_H))
    add = lambda name, svg, w, h: items.append((os.path.join(img, name), svg, w, h))
    for i, (_, _, col) in enumerate(BANDS):
        for k in range(len(TYPES)):
            add("icon_%d_%d.png" % (i + 1, k), icon_svg(k, col, True), *ICON)
        add("tint_top_%d.png" % (i + 1), tint_svg(ICON[0], ICON[1], col), *ICON)
        add("tint_low_%d.png" % (i + 1), tint_svg(COL_PITCH - 8, VALS_H, col), COL_PITCH - 8, VALS_H)
        add("sp_point_%d.png" % (i + 1), dot_svg(i + 1, col), DOT, DOT)
    for k in range(len(TYPES)):
        add("icon_%d_off.png" % k, icon_svg(k, "", False), *ICON)
    add("xy_puck.png", '<svg xmlns="http://www.w3.org/2000/svg" width="6" height="6"><rect width="6" height="6" fill="#fff" opacity=".01"/></svg>', 6, 6)
    cw, ch = NCOL * COL_W + DOT + 8, PLOT_H + DOT + 8
    add("cover.png", '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="%d" height="%d" fill="#fff" opacity=".006"/></svg>' % (cw, ch, cw, ch), cw, ch)
    add("sp_ring.png", ring_svg(), DOT + 8, DOT + 8)
    add("blank.png", '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"/>' % (COL_PITCH - 8, VALS_H), COL_PITCH - 8, VALS_H)
    add("lane.png", '<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"/>' % (NCOL * COL_W, 26 * LANE_FRAMES), NCOL * COL_W, 26 * LANE_FRAMES)
    for on in (0, 1):
        items.append((os.path.join(img, "analyzer_%s.png" % ("on" if on else "off")), analyzer_svg(on), ANALYZER[2], ANALYZER[3]))
    render_pngs(items)
    with open(os.path.join(VST, "layout.conf"), "w") as f:
        f.write(layout())
    import json
    with open(os.path.join(VST, "skin_extra.json"), "w") as f:
        json.dump(dict(extra(), type_text=TYPE_TEXT), f)
        f.write("\n")
    print("wrote %d themes: backgrounds, %d images, layout.conf" % (len(THEMES), len(items)))


if __name__ == "__main__":
    main()
