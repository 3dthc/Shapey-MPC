#!/usr/bin/env bash
# tests/test_desktop.c for both plugins (Linux; needs the built skins, cairo, freetype and X11):
#   tests/test_desktop.sh <mpc-vst-plugins folder> <folder for pictures>
set -eo pipefail
MV="$1"; OUT="$2"; cd "$(dirname "$0")/.."; R=0
[ -n "$DISPLAY" ] || { Xvfb :77 -screen 0 1400x900x24 >/dev/null 2>&1 & trap "kill $!" EXIT; export DISPLAY=:77; sleep 2; }
for d in vst vst5; do
  mkdir -p "$OUT/$d"; echo "== $d"
  "$MV/tools/test_vst3.sh" $d/vst.json --shots "$OUT/$d" 2>&1 | grep -E "FAIL|passed|warning|ERROR|editor|rror:" || R=1
  gcc -g -fsanitize=address,undefined -std=gnu11 -DHOST_X11 -I"$MV/tools" -I"$MV/wrapper" -I$d/build tests/test_desktop.c -ldl -lm -lX11 -o $d/build/test_desktop
  ASAN_OPTIONS=detect_leaks=0 $d/build/test_desktop "$(ls "$PWD/$d"/build/vst3-san/*.vst3/Contents/*/*.so)" "$OUT/$d" || R=1
done
exit $R
