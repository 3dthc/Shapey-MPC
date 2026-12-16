# Shapey EQ and Shapey 5-Band EQ

[![Support me on Ko-fi](https://img.shields.io/badge/Support%20me%20on-Ko--fi-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/3dthc)

Two touch-first parametric EQs for Akai MPC OS standalone devices, as native VST2 audio effects built with
[mpc-vst-plugins](https://github.com/sd88me/mpc-vst-plugins). They run on the same engine and come as **two separate
plugins with their own releases**. Install either one or both; they show up in the plugin list under their own names.

| Shapey EQ (8 bands) | Shapey 5-Band EQ |
|---|---|
| ![Shapey EQ](docs/shapey-eq.png) | ![Shapey 5-Band EQ](docs/shapey-5-band-eq.png) |

## What they do
- **Drag the numbered points.** Each band is a point on the graph in its own colour. Grab one and move it anywhere: left and right for
  frequency, up and down for gain, both at once. Touch an empty spot and the selected band jumps there.
- **A smooth, filled curve**, with the selected band's own shape in its colour.
- **Big values underneath:** type, frequency, gain (or slope) and Q for every band, in text you can read while standing. Drag a value up or
  down to change it, or tap the type to pick another. The icons on top switch bands on and off.
- **Any band, any type:** Bell, Low Shelf, High Shelf, Low Cut, High Cut, Notch or Band Pass.
  - The value under the frequency follows the type: gain for bells and shelves, slope (6/12/24/48 dB per octave) for cuts, none for notch and band pass.
  - Each band keeps its gain and its slope separately, so switching a type and back loses nothing.
  - A type change fades the band out and back in, so there's no click.
- **Live analyzer** (switchable) behind the curve, showing the sound after the EQ.
- Zero latency, smooth (click-free) changes, master gain, bypass, presets in MPC's own preset menu, four colour themes and
  a Q-Link page.

Default bands:
- **Shapey EQ:** Low Cut, Low Shelf, Bell 1-4, High Shelf, High Cut.
- **Shapey 5-Band EQ:** Low Cut, Low Shelf, Bell, High Shelf, High Cut.

## Install
Download the zip for the plugin you want from [Releases](../../releases):
- `Shapey-EQ-<version>-mpc-armv7.zip`
- `Shapey-5-Band-EQ-<version>-mpc-armv7.zip`

Each zip has an `INSTALL.md` with the requirements and steps. The scripted install runs `install.sh` as root on the device,
so it is for modded units. Gen1 devices (MPC Live/One/X/Key 61/Force); tested on an MPC Live II.

## On a computer (MPC Desktop, Logic Pro, DAWs)

Each release also has Shapey EQ and Shapey 5-Band EQ for a computer, with the same sound and touchscreen skin. Drag the points with the mouse; the wheel over the graph changes the selected band's Q (a cut's slope). A project saved on the MPC opens in MPC Desktop (controller mode) with the plugin in place.


### Installing on macOS (Audio Unit and VST3)
**Which zip?**
- **Logic Pro / GarageBand:** `<Name>-<version>-macos-au.zip` (the **Audio Unit**)
- **MPC Desktop / other VST3 hosts:** `<Name>-<version>-macos-vst3.zip` (the **VST3**)

Both work on **Apple Silicon and Intel** Macs. Download one or both.

**1. Leave the zip(s) in your Downloads folder.** Unzipped or not, both are fine.

**2. Open Terminal** (Applications › Utilities › Terminal), **paste this and press Return.** It installs the plugins and clears macOS's *"can't be verified"* block. No password needed.
```
curl -fsSL https://raw.githubusercontent.com/3dthc/mpc-vst-plugins/desktop-vst3-openmpc/tools/install_mac_vst3.sh | bash
```

**3. Check the Audio Unit:** paste this and press Return. **Every plugin should say `PASS`.**
```
curl -fsSL https://raw.githubusercontent.com/3dthc/mpc-vst-plugins/desktop-vst3-openmpc/tools/install_mac_vst3.sh | bash -s -- --check
```

**4. Restart Logic Pro** (it looks for new Audio Units when it starts), **or rescan plugins in MPC Desktop.**

### Installing on Windows
**64-bit.** `-windows-vst3.zip` is a single `.vst3` file; copy it into `C:\Program Files\Common Files\VST3`. Then rescan plugins in MPC Desktop or your DAW.

## Build
Needs a checkout of [mpc-vst-plugins](https://github.com/sd88me/mpc-vst-plugins) next to this one, and Docker.
```bash
MV=../mpc-vst-plugins
$MV/tools/test_port.sh vst/vst.json  && $MV/tools/build_port.sh vst/vst.json     # Shapey EQ
$MV/tools/test_port.sh vst5/vst.json && $MV/tools/build_port.sh vst5/vst.json    # Shapey 5-Band EQ
```
- Engine tests and the on-device checklist: [TESTING.md](TESTING.md).
- Release zips are built by GitHub Actions: **Actions → Release → Run workflow**, then pick the plugin and the version. That makes a draft release.
- The skin artwork is pre-drawn:
  - `tools/make_skin_art.py` redraws it (`SHAPEY_BANDS=5` for the 5-band version).
  - `tools/make_params.py` writes both parameter lists and preset banks.

## License
MIT. See [LICENSE](LICENSE). The DSP (RBJ biquads, the analyzer) is original code. The fonts used to draw the skin come from
mpc-vst-plugins (Titillium Web, SIL Open Font License).
