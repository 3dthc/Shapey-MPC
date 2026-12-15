#!/usr/bin/env bash
# Every offline check for both plugins: tests/run_all.sh <mpc-vst-plugins folder>   (python3 with numpy; PY= to pick one)
# The desktop window has its own: tests/test_desktop.sh
cd "$(dirname "$0")/.."; MV="$1"; W=$(mktemp -d); R=0; I="-I$MV/wrapper"
run() { echo "== $1"; shift; "$@" > "$W/log" 2>&1 || { R=1; grep -E "FAIL|rror" "$W/log" || tail -5 "$W/log"; echo "   FAILED"; }; }
c() { gcc -O2 -DSHAPEY_FINE=144 $I "tests/$1.c" "$W/$2.o" -lstdc++ -lm -lpthread -o "$W/$1$2"; }
for nb in 8 5; do
  g++ -O2 -std=gnu++11 -DSHAPEY_BANDS=$nb -DSHAPEY_FINE=144 $I -c src/engine.cpp -o "$W/e$nb.o"
  for t in test_fine test_pad; do c $t e$nb; run "$t, $nb bands" "$W/${t}e$nb"; done
done
c test_xy e8; run "test_xy, 8 bands" "$W/test_xye8"
c test_state5 e5; run "test_state5, 5 bands" "$W/test_state5e5"
g++ -O2 -std=gnu++11 -DMPC_DESKTOP=1 -DSHAPEY_BANDS=8 -DSHAPEY_FINE=144 $I -c src/engine.cpp -o "$W/d8.o"
c test_fine d8; run "test_fine, desktop build" "$W/test_fined8"
g++ -O2 -std=gnu++11 -DSHAPEY_BANDS=8 $I -c src/engine.cpp -o "$W/plain.o"          # (the old 72-column curve, which test_eq reads)
gcc -O2 $I tests/run_engine.c "$W/plain.o" -lstdc++ -lm -lpthread -o "$W/run"; run "test_eq (the sound)" "${PY:-python3}" tests/test_eq.py "$W/run"
run "test_report (the wrapped plugin)" tests/test_report.sh "$MV"
for d in vst vst5; do run "host test, $d" "$MV/tools/test_port.sh" $d/vst.json; done
rm -rf "$W"; [ $R = 0 ] && echo "ALL PASSED" || echo "SOME FAILED"; exit $R
