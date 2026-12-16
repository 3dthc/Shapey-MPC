#!/usr/bin/env bash
# tests/test_report.c for both plugins: tests/test_report.sh <mpc-vst-plugins folder>
set -e
MV="$1"; cd "$(dirname "$0")/.."; W=$(mktemp -d); R=0
for d in vst vst5; do
  eval "$(python3 "$MV/tools/gen_vst.py" $d/vst.json --shell)"; python3 "$MV/tools/gen_vst.py" $d/vst.json --params-h >/dev/null
  g++ -std=gnu++11 $CFLAGS -I$d/build -I"$MV/wrapper" -c src/engine.cpp -o $W/e.o
  gcc -O1 -std=gnu11 $CFLAGS -I$d/build -c "$MV/wrapper/vst2_wrap.c" -o $W/w.o
  gcc -O1 $CFLAGS -I$d/build -I"$MV/wrapper" -c tests/test_report.c -o $W/m.o
  g++ $W/e.o $W/w.o $W/m.o -lm -lpthread -o $W/t; echo "== $d"; $W/t || R=1
done
rm -rf $W; exit $R
