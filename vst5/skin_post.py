#!/usr/bin/env python3
"""Shapey skin touch-up, run by gen_vst.py after the skin is built (vst.json "skin_post"):

    python3 skin_post.py "<skin dir>"

Adds what tools/make_skin_art.py wrote to skin_extra.json (the curve, the analyzer, the points and the values, as parts of
Akai's SDK the layout file has no word for) right under the graph's touch pad, makes the pad an XYPad, and sizes the TYPE
text. Same file in vst/ and vst5/. Fails if it doesn't find what it expects, so a builder change can't silently undo it.
"""
import copy
import json
import os
import shutil
import sys

here = os.path.dirname(os.path.abspath(__file__))
skin = sys.argv[1]
d = os.path.join(skin, "Plugin Skins") if os.path.isdir(os.path.join(skin, "Plugin Skins")) else skin
path = os.path.join(d, "TUI.json")
tui = json.load(open(path))
extra = json.load(open(os.path.join(here, "skin_extra.json")))
keys = [p["key"] for p in json.load(open(os.path.join(here, "params.json")))["params"]]
defs = tui["pageData"]["componentDefinitions"]["localComponentDefinitions"]
page = next(x for x in defs if x["key"] == "SHAPEY|SHAPEY")["value"]["componentsData"]
pad = next(i for i, c in enumerate(page) if c["componentData"]["type"].startswith("shSlider_h_1152x"))
pad_def = next(x for x in defs if x["key"] == page[pad]["componentData"]["type"])
plain = copy.deepcopy(pad_def["value"])                    # a widget's frame, with its Q-Link and overlay actions


def sub(type_, data, box, handles=(), when=(), name=None, focus="No"):
    return {"version": 2, "componentData": {"version": 1, "name": name or type_, "type": type_, "data": data},
            "handle remapping": {"version": 1, "map": [{"key": k, "value": v} for k, v in handles]},
            "bounds": {"version": 2, "acceptsHWFocus": focus, "showWhenDataModelInvalid": "Show", "whenVisible": "Always",
                       "boundsType": "Absolute", "bounds": "%d %d %d %d" % tuple(box), "additionalInvalidatingHandles": list(when)}}


def place(k):
    if "data" in k:
        return sub(k["type"], k["data"], k["b"], when=k.get("when", ()))
    return sub(k["type"], {"version": 1, "handleName": "Data"}, k["b"], k.get("map") or ([("Data", k["handle"])] if "handle" in k else ()), k.get("when", ()),
               k.get("name"), "Yes" if k.get("focus") else "No")


for x in extra["defs"]:
    v = copy.deepcopy(plain)
    if "kids" in x:
        v["actions"] = []
        v["componentsData"] = [place(k) for k in x["kids"]]
    else:
        v["componentsData"] = [sub("Knob", {"version": 4, "knobType": "ValueSlider", "textStyle": {
            "version": 1, "font": {"version": 1, "name": "Titillium Web", "style": "SemiBold", "height": float(x["height"])},
            "colour": x["value"], "justification": "horizontallyCentred verticallyCentred", "case": "Original"},
            "dragOrientation": "Vertical", "handleName": "Data"}, (0, 0, *x["size"]), name="Value")]
    defs.insert(0, {"key": x["key"], "value": v})

# the pad: a slider until now; its value label would print over the frequency scale
comps = [c for c in pad_def["value"]["componentsData"] if c["componentData"]["type"] != "Label"]
for c in comps:
    if c["componentData"]["type"] == "Knob":
        c["componentData"].update({"type": "XYPad", "name": "XY", "data": {
            "version": 1, "xPositionHandle": "Data", "yPositionHandle": "Y", "image": "xy_puck.png"}})
pad_def["value"]["componentsData"] = comps
page[pad]["handle remapping"]["map"].append({"key": "Y", "value": "Parameter %d" % keys.index("py")})
cover = pad - 1                                            # the touch cover right under the pad: all of it goes below that
if page[cover]["bounds"]["bounds"].split()[2] < page[pad]["bounds"]["bounds"].split()[2]:
    raise SystemExit("skin_post.py: the touch cover isn't right under the pad")
page[cover:cover] = [place(k) for k in extra["kids"]]
for f in extra["images"] + ["xy_puck.png"]:
    shutil.copy(os.path.join(here, "images", f), os.path.join(d, f))

fields = 0
for x in defs:
    if x["key"].startswith("shPopField"):
        for c in x["value"]["componentsData"]:
            cd = c["componentData"]
            if cd["type"] == "Label" and cd["data"].get("type") == "Value":
                cd["data"]["textStyle"]["font"]["height"] = float(extra["type_text"])
                _, y, w, h = (int(n) for n in c["bounds"]["bounds"].split())
                c["bounds"]["bounds"] = "2 %d %d %d" % (y, w + 40, h)   # the builder keeps 44 px for an arrow not drawn here
                fields += 1
if not fields or not any(c["componentData"]["type"] == "XYPad" for c in comps):
    raise SystemExit("skin_post.py: no TYPE field or no graph pad found (did the skin builder change?)")
json.dump(tui, open(path, "w"), separators=(",", ":"))
print("skin_post.py: %d parts and %d definitions added, %d TYPE field(s) sized" % (len(extra["kids"]), len(extra["defs"]), fields))
