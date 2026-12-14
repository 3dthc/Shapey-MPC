/* Shapey 5-Band: projects saved by 1.0.0 .. 1.0.2 (eight bands by mistake) keep their five; defaults; own state round trip */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "engine.h"
static const mpc_engine_t *e; static void *p; static int fails; static char v[2048];
static const char *g(const char *k) { v[0] = 0; e->get_param(p, k, v, sizeof v); return v; }
#define IS(k, want) do { int ok = !strcmp(g(k), want); fails += !ok; printf("%s %s = %s\n", ok ? "ok  " : "FAIL", k, v); } while (0)
int main(void) {
    char mine[2048];
    e = mpc_engine(); p = e->create(NULL);
    IS("b4_type_name", "High Shelf"); IS("b5_type_name", "High Cut"); IS("b4_on", "0"); IS("b4_freq_display", "10.0 kHz");
    e->set_param(p, "state", "e3 8 0 2 -3 1 6 1 200 0 43 2 3 1 300 25 60 2 5 1 400 -60 50 2 0 1 534 45 50 2 0 1 699 -120 70 2 0 1 826 0 50 2 0 0 900 0 43 2 2 0 985 0 43 2 4");
    IS("master", "-3"); IS("theme", "2"); IS("b1_on", "1"); IS("b1_type_name", "Low Cut"); IS("b2_type_name", "Notch");
    IS("b3_gain", "-60"); IS("b4_type_name", "Bell"); IS("b4_gain", "45"); IS("b5_freq", "699"); IS("b5_gain", "-120"); IS("sel", "2");
    strcpy(mine, g("state")); e->set_param(p, "b5_gain", "10"); e->set_param(p, "state", mine); IS("b5_gain", "-120");
    printf("%d failure(s)\n", fails); return fails;
}
