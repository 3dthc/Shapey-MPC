# Testing Shapey EQ and Shapey 5-Band EQ

## Offline (Ubuntu, before the device)

```bash
MV=../mpc-vst-plugins
tests/run_all.sh $MV                      # must end "ALL PASSED" (needs numpy; PY=<python> picks one)
$MV/tools/build_port.sh vst/vst.json all  # the skins, which the next one draws
$MV/tools/build_port.sh vst5/vst.json all
tests/test_desktop.sh $MV /tmp/shots      # the plugin window on a computer, driven with a real mouse (cairo, freetype, X11, Xvfb)
```

| Test | Checks |
|---|---|
| `test_eq.py` | The sound: response of every type against textbook values, bypass, latency, clicks, CPU |
| `test_fine.c` | The drawn curve against the sound, the selected band's shape, the analyzer |
| `test_pad.c` | The MPC's touch pad: which point a touch grabs, and where it goes |
| `test_xy.c` | The same for a computer's mouse, and the wheel |
| `test_state5.c` | 5-Band defaults, and projects saved by 1.0.0 to 1.0.2 |
| `test_report.sh` | The whole plugin with its real build flags: a change reaches the host as new curve heights |
| `test_desktop.sh` | The window: points, values, icons, the TYPE list, themes; pictures of each |

`tools/make_params.py` writes both parameter lists and preset banks, `tools/make_skin_art.py` the artwork and layout
(`SHAPEY_BANDS=5` for the 5-Band). Run them in that order after a design change.

## On the MPC (both plugins)

| # | Do | Expect |
|---|----|--------|
| 1 | Insert the plugin | One page, a flat line at 0 dB, the bells' icons lit and the rest grey |
| 2 | Drag a point anywhere | It follows your finger across and up; the curve and the values follow; it gets the white ring |
| 3 | Touch an empty part of the graph | The selected band jumps there |
| 4 | Drag a point to each edge, then grab it again | It stops at the edge and can be picked up |
| 5 | Drag each value under the graph | Type row: a list opens. Frequency, gain or slope, Q: they change smoothly |
| 6 | Tap an icon on top | The band switches on or off (its point and colour come and go), no click |
| 7 | TYPE: pick Low Cut, Notch, Bell | The gain becomes a slope, then "-", then the old gain again |
| 8 | ANALYZER on while playing, drag points for a minute | The spectrum moves behind the curve, no dropouts |
| 9 | MASTER, BYPASS, THEME arrows, every preset | The curve follows; the four themes read well |
| 10 | Turn each Q-Link | One page: frequency and gain or slope (5-Band: Q and master too) |
| 11 | Save the project, reload | Everything comes back. 5-Band projects from 1.0.x keep their five bands |

## On a computer (Mac and Windows, in a DAW and MPC Desktop)

| # | Do | Expect |
|---|----|--------|
| 1 | Open the window | The same page with a smooth curve |
| 2 | Drag points, scroll over the graph | Free movement; the wheel is the selected band's Q or slope |
| 3 | Open the DAW's automation list | Each band's on, type, freq, gain, Q, then master, bypass, analyzer; no internal values |
| 4 | Open a project saved on the MPC | Same sound and settings |
