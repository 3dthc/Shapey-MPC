/* XYPad on the graph: a touch near Bell 2 grabs it, a drag moves freq and gain together; px/py read back the point */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "engine.h"
static const mpc_engine_t *e; static void *p; static int16_t in[256], out[256]; static int fails;
static void run(int n) { for (int i = 0; i < n; ++i) e->process(p, in, out, 128); }
static double g(const char *k) { char v[64] = ""; e->get_param(p, k, v, sizeof v); return atof(v); }
#define CHECK(c, ...) do { printf((c) ? "ok   " : "FAIL "); printf(__VA_ARGS__); printf("\n"); fails += !(c); } while (0)
int main(void) {
    e = mpc_engine(); p = e->create(NULL); run(10);
    /* the same start on both builds (the 5-band's bands 4 and 5 are a shelf and a cut, off): two flat bells, apart */
    e->set_param(p, "b4_type", "Bell"); e->set_param(p, "b5_type", "Bell");
    e->set_param(p, "b4_on", "1"); e->set_param(p, "b5_on", "1");
    e->set_param(p, "b4_freq", "500"); e->set_param(p, "b5_freq", "700"); run(400);
    double x4 = g("b4_freq") / 1000.0, x5 = g("b5_freq") / 1000.0;
    char v[32];
    e->set_param(p, "pick_5", "1"); run(3);
    CHECK((int)g("sel") == 4, "Bell 3 selected");
    CHECK(fabs(g("px") - x5) < 1e-3 && fabs(g("py") - 0.5) < 1e-3, "idle pad reads Bell 3's point (%.3f %.3f)", g("px"), g("py"));
    snprintf(v, sizeof v, "%.4f", x4 + 0.01); e->set_param(p, "px", v); e->set_param(p, "py", "0.52"); run(1);
    CHECK((int)g("sel") == 3, "a touch near Bell 2's point grabs it (sel %d)", (int)g("sel"));
    CHECK(fabs(g("b4_freq") / 1000.0 - x4) < 1e-3, "  without moving it");
    e->set_param(p, "px", "0.6"); e->set_param(p, "py", "0.75"); run(2);
    CHECK(fabs(g("b4_freq") - 600) < 0.5, "drag: Bell 2 frequency follows (pos %.1f)", g("b4_freq"));
    CHECK(fabs(g("b4_gain") - 90) < 1, "  and gain (+9 dB: %.1f)", g("b4_gain") / 10);
    CHECK(fabs(g("b5_freq") / 1000.0 - x5) < 1e-3, "  Bell 3 untouched");
    run(80);
    CHECK(fabs(g("px") - 0.6) < 1e-3 && fabs(g("py") - 0.75) < 1e-3, "lifted: pad reads Bell 2's new point");
    e->set_param(p, "b4_freq", "300"); run(2);
    char k[32]; int seen = 0; extern int mpc_engine_changed(void*, char*, int);
    for (int i = 0; i < 50 && mpc_engine_changed(p, k, sizeof k) > 0; ++i) if (k[0] == 'p' && k[1] == 'x') seen = 1;
    CHECK(seen && fabs(g("px") - 0.3) < 1e-3, "a knob turn moves the puck (px reported, %.3f)", g("px"));
    CHECK(fabs(g("dy_4") - 0.75) < 1e-3, "Bell 2's point drawn at +9 dB (dy %.3f)", g("dy_4"));
    CHECK(fabs(g("dy_5") - 0.5) < 1e-3, "Bell 3's point at 0 dB");
    printf("%d failure(s)\n", fails); return fails;
}
