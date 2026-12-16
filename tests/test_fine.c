/* the fine graph (SHAPEY_FINE): its curve against the audio itself (a sine through the plugin), the selected band, flat = 0 dB, cost */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include "engine.h"
static const mpc_engine_t *e; static void *p; static int fails; static int16_t in[256], out[256];
#define CHECK(c, ...) do { if (!(c)) ++fails; printf((c) ? "ok   " : "FAIL "); printf(__VA_ARGS__); printf("\n"); } while (0)
static double g(const char *k) { char v[64] = ""; e->get_param(p, k, v, sizeof v); return atof(v); }
static double db(const char *k, int c) { char s[16]; snprintf(s, sizeof s, "%s%d", k, c); return (g(s) - .5) * 36; }
static void set(const char *k, const char *v) { e->set_param(p, k, v); }
static void run(int n) { memset(in, 0, sizeof in); for (int i = 0; i < n; ++i) e->process(p, in, out, 128); }
static double tone(double hz) {
    double ph = 0, a = 0, b = 0;
    for (int i = 0; i < 700; ++i) {
        for (int j = 0; j < 128; ++j) { in[2*j] = in[2*j+1] = (int16_t)(3000 * sin(ph)); ph += 2 * M_PI * hz / 44100; }
        e->process(p, in, out, 128);
        if (i > 350) for (int j = 0; j < 128; ++j) { a += (double)in[2*j] * in[2*j]; b += (double)out[2*j] * out[2*j]; }
    }
    return 10 * log10(b / a);
}
int main(void) {
    const int NF = SHAPEY_FINE;   /* columns; the curve has a value at each one's edge, NF + 1 */
    e = mpc_engine(); p = e->create(NULL); run(50);
    double w = 0; for (int c = 0; c <= NF; ++c) w = fmax(w, fabs(db("k", c)));
    CHECK(w < 1e-6, "flat: every column exactly 0 dB");
    set("b1_type", "3"); set("b1_on", "1"); set("b1_freq", "250");
    set("b3_type", "0"); set("b3_on", "1"); set("b3_freq", "560"); set("b3_gain", "90"); set("b3_q", "60"); run(1);
    set("b4_type", "2"); set("b4_on", "1"); set("b4_freq", "850"); set("b4_gain", "-70"); run(1);
    set("pick_3", "1"); run(400);
    double worst = 0;
    for (int c = NF / 4; c < NF * 29 / 30; c += NF / 18) {
        double hz = 20 * pow(1000, (double)c / NF), a = tone(hz), k = db("k", c);
        if (a > -17 && fabs(a - k) > .15) printf("  %.0f Hz: sound %.2f curve %.2f\n", hz, a, k);
        if (a > -17) worst = fmax(worst, fabs(a - k));
    }
    CHECK(worst < 0.15, "curve matches the sound (worst %.3f dB)", worst);
    CHECK(fabs(db("e", (int)(.56 * NF + .5)) - 9) < .15, "selected band's own shape peaks at +9 (%.2f)", db("e", (int)(.56 * NF + .5)));
    CHECK(fabs(db("e", NF)) < .15, "  and is flat far away (%.2f)", db("e", NF));
    set("pick_4", "1"); run(8); CHECK(fabs(db("e", NF - 4) + 7) < .3, "another band picked: its shape (%.2f)", db("e", NF - 4));
    set("analyzer", "1"); tone(1000); { struct timespec z = {0, 300000000}; nanosleep(&z, NULL); }   /* (its own thread draws it) */
    int best = 0; for (int c = 0; c <= NF / 2; ++c) { char s[16], t[16]; snprintf(s, 16, "n%d", c); snprintf(t, 16, "n%d", best); if (g(s) > g(t)) best = c; }
    CHECK(abs(best - (int)lrint(log10(50) / 3 * NF / 2)) <= 1, "analyzer peaks at 1 kHz (column %d)", best);
    set("bypass", "1"); run(8); w = 0; for (int c = 0; c <= NF; ++c) w = fmax(w, fabs(db("k", c))); CHECK(w < 1e-6, "bypass: flat"); set("bypass", "0");
    struct timespec a, b; clock_gettime(CLOCK_MONOTONIC, &a);
    for (int i = 0; i < 2000; ++i) { set("b3_freq", i & 1 ? "500" : "600"); run(4); }
    clock_gettime(CLOCK_MONOTONIC, &b); printf("redraw + 4 blocks: %.1f us here\n", ((b.tv_sec - a.tv_sec) * 1e9 + b.tv_nsec - a.tv_nsec) / 2e6);
    e->destroy(p); printf("%d failure(s)\n", fails); return fails;
}
