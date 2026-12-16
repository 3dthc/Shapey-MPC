/* The desktop plugin window (mpc-vst-plugins tools/build_vst3.sh) driven with a real mouse in an X11 window: points, values,
 * icons and the TYPE list. tests/test_desktop.sh builds and runs it for both plugins; <shots> gets pictures of the page. */
#define main host_main
#include "vst3_host_test.c"
#undef main
#include "params.h"

typedef struct { const IComponentHandlerVtbl *v; int n, begins, ends; uint32_t id[512]; double val[512]; } rec_t;
static tresult rb(void *s, uint32_t id) { (void)id; ((rec_t *)s)->begins++; return kResultOk; }
static tresult rp(void *s, uint32_t id, double v) { rec_t *r = s; if (r->n < 512) { r->id[r->n] = id; r->val[r->n++] = v; } return kResultOk; }
static tresult re(void *s, uint32_t id) { (void)id; ((rec_t *)s)->ends++; return kResultOk; }
static const IComponentHandlerVtbl rec_vt = { fh_q, fh_ref, fh_ref, rb, rp, re, fh_restart };
static rec_t rec = { &rec_vt, 0, 0, 0, {0}, {0} };
static fake_frame_t ff = { &fr_vtbl, &rl_vtbl, NULL, NULL, -1, 1 };
static plug_t pl;
static Display *dpy; static Window win, rootw; static double sc;
static char skinfile[1024];

static int P(const char *k) { for (int i = 0; i < NPARAMS; i++) if (!strcmp(PARAMS[i].key, k)) return i; printf("no param %s\n", k); exit(2); }
static double G(const char *k) { return pl.e->getParamNormalized(pl.ctrl, (uint32_t)P(k)); }
static int stopped;   /* the DAW's transport stands still and it calls no process() */
static void audio(int blocks) {   /* the host's side: the window's edits go back in with process() */
    static float b[4][128]; static unsigned s = 1; static float lp;
    for (int k = 0; k < blocks && !stopped; k++) {
        changes_t pc; changes_init(&pc);
        for (int i = 0; i < rec.n; i++) changes_set(&pc, rec.id[i], rec.val[i]);
        rec.n = 0;
        for (int i = 0; i < 128; i++) { s = s * 1664525u + 1013904223u; float r = (float)(int)(s >> 8 & 0xffff) / 32768 - 1; lp += .05f * (r - lp); b[0][i] = b[1][i] = lp * .6f + r * .02f; }
        run(&pl, b[0], b[1], b[2], b[3], 128, &pc, NULL, NULL);
    }
}
static void ev(int type, int button, double x, double y) {   /* skin coordinates; the tab strip is 44 px above */
    XEvent e; memset(&e, 0, sizeof e);
    e.type = type;
    if (type == MotionNotify) { e.xmotion.display = dpy; e.xmotion.window = win; e.xmotion.root = rootw; e.xmotion.x = (int)lround(x * sc); e.xmotion.y = (int)lround((y + 44) * sc); e.xmotion.same_screen = True; }
    else { e.xbutton.display = dpy; e.xbutton.window = win; e.xbutton.root = rootw; e.xbutton.button = (unsigned)button; e.xbutton.x = (int)lround(x * sc); e.xbutton.y = (int)lround((y + 44) * sc); e.xbutton.same_screen = True; }
    XSendEvent(dpy, win, False, type == MotionNotify ? PointerMotionMask : type == ButtonPress ? ButtonPressMask : ButtonReleaseMask, &e);
    XFlush(dpy); pump(&ff, 40); audio(12);
}
static void click(double x, double y) { ev(ButtonPress, 1, x, y); ev(ButtonRelease, 1, x, y); }
static void drag(double x0, double y0, double x1, double y1) {
    ev(ButtonPress, 1, x0, y0);
    for (int i = 1; i <= 6; i++) ev(MotionNotify, 0, x0 + (x1 - x0) * i / 6, y0 + (y1 - y0) * i / 6);
    ev(ButtonRelease, 1, x1, y1);
}
static int hit(const char *key, const char *mode, int id, double *x, double *y) {   /* middle of a control, from desktop.skin */
    FILE *f = fopen(skinfile, "r"); char l[4096], want[64]; int ok = 0;
    snprintf(want, sizeof want, "param=%d\tmode=%s\tid=%d\t", P(key), mode, id);
    while (f && fgets(l, sizeof l, f)) { int a, b, c, d; if (!strncmp(l, "hit\t", 4) && strstr(l, want) && sscanf(l, "hit\tx=%d\ty=%d\tw=%d\th=%d", &a, &b, &c, &d) == 4) { *x = a + c / 2.0; *y = b + d / 2.0; ok = 1; break; } }
    if (f) fclose(f);
    CHECK(ok, "no %s control for %s", mode, key);
    return ok;
}
static double px(const char *f) { return 72 + 1152 * G(f); }
static double py(const char *d) { return 112 + 288 * (1 - G(d)); }
static void shot(void *h, const char *dir, const char *name) {
    int (*snap)(void *, int, const char *) = (int (*)(void *, int, const char *))dlsym(h, "mpc_vst3_snapshot"); char p[1024];
    snprintf(p, sizeof p, "%s/%s.png", dir, name); CHECK(snap && snap(pl.comp, 0, p), "no picture %s", p);
}

int main(int argc, char **argv) {
    if (argc < 3) return 2;
    void *h = dlopen(argv[1], RTLD_NOW); if (!h) { printf("%s\n", dlerror()); return 1; }
    snprintf(skinfile, sizeof skinfile, "%s", argv[1]); strcpy(strrchr(skinfile, '/'), "/../Resources/skin/desktop.skin");
    ((int (*)(void *))dlsym(h, "ModuleEntry"))(h);
    g_factory = ((void *(*)(void))dlsym(h, "GetPluginFactory"))();
    PClassInfo2 ci; VT(FactoryVtbl, g_factory)->getClassInfo2(g_factory, 0, &ci); memcpy(g_cid, ci.cid, 16); g_effect = 1;
    if (!plug_new(&pl) || !setup(&pl, 44100)) return 1;
    pl.e->setComponentHandler(pl.ctrl, (IComponentHandler *)&rec);
    dpy = XOpenDisplay(NULL); if (!dpy) { printf("no X display\n"); return 1; }
    Window parent = XCreateSimpleWindow(dpy, DefaultRootWindow(dpy), 0, 0, 1280, 700, 0, 0, 0), par, *kids; unsigned nk; XFlush(dpy);
    void *view = pl.e->createView(pl.ctrl, "editor"); const PlugViewVtbl *v = VT(PlugViewVtbl, view);
    v->setFrame(view, &ff.frame); v->attached(view, (void *)(uintptr_t)parent, "X11EmbedWindowID"); pump(&ff, 100);
    XQueryTree(dpy, parent, &rootw, &par, &kids, &nk); if (nk != 1) return 1; win = kids[0];
    ViewRect r; v->getSize(view, &r); sc = r.right / 1280.0;
    audio(50);
    shot(h, argv[2], "flat");
    double x, y, a, b;
#define NEAR(k, want, tol, what) do { double g_ = G(k); CHECK(fabs(g_ - (want)) < (tol), what ": %s is %.3f, not %.3f", k, g_, (double)(want)); } while (0)

    x = px("b3_freq"); y = py("dy_3");                     /* a point: across and up at once */
    drag(x, y, x + 150, y - 100);
    NEAR("b3_freq", (x + 150 - 72) / 1152, .004, "point drag"); NEAR("dy_3", 1 - (y - 100 - 112) / 288, .006, "point drag");
    ev(ButtonPress, 1, px("b3_freq"), py("dy_3")); a = G("b3_freq"); ev(ButtonRelease, 1, px("b3_freq"), py("dy_3"));
    NEAR("b3_freq", a, 1e-6, "a click on a point must not move it");
    a = G("b3_q"); ev(ButtonPress, 4, 600, 250); audio(5); CHECK(G("b3_q") > a, "wheel over the graph: Q did not rise");
    drag(px("b3_freq"), py("dy_3"), 1400, -50);             /* out of the graph: held at the edge */
    NEAR("b3_freq", 1, 1e-3, "drag past the edge"); NEAR("dy_3", 1, 1e-3, "drag past the edge");
    drag(px("b3_freq"), py("dy_3"), 700, 200);

    stopped = 1; a = G("k20"); ev(ButtonPress, 1, px("b4_freq"), py("dy_4")); ev(MotionNotify, 0, 72 + 1152 * 20 / 144, 150); ev(ButtonRelease, 1, 72 + 1152 * 20 / 144, 150);
    CHECK(G("k20") > a + .2, "with the DAW stopped, the curve did not follow the mouse (%.3f, was %.3f)", G("k20"), a);
    shot(h, argv[2], "stopped"); stopped = 0; audio(20);

    if (hit("b3_x", "drag", 0, &x, &y)) { a = G("b3_x"); drag(x, y, x, y + 60); NEAR("b3_x", a - .2, .02, "value drag"); }
    if (hit("b3_freq", "drag", 0, &x, &y)) { a = G("b3_freq"); drag(x, y, x, y - 30); NEAR("b3_freq", a + .1, .02, "value drag"); }
    if (hit("master", "drag", 0, &x, &y)) { a = G("master"); drag(x, y, x, y - 30); NEAR("master", a + .1, .02, "master drag"); drag(x, y, x, y + 30); }
    CHECK(rec.begins == rec.ends && rec.begins >= 3, "gestures: %d begun, %d ended", rec.begins, rec.ends);
    if (hit("b1_on", "toggle", 1, &x, &y)) { a = G("b1_on"); click(x, y); NEAR("b1_on", 1 - a, .01, "icon"); NEAR("sel", 0, .01, "icon selects its band"); }
    if (hit("analyzer", "toggle", 1, &x, &y)) { click(x, y); NEAR("analyzer", 1, .01, "analyzer"); audio(400); }
    shot(h, argv[2], "curve");
    double tx = 0, ty = 0; char fld[16]; int open = -1;     /* band 2's TYPE list */
    snprintf(fld, sizeof fld, "b2_type");
    for (int i = 0; i < NPARAMS; i++) if (PARAMS[i].popup_of == P(fld)) open = i;
    CHECK(open >= 0, "no TYPE list");
    if (open >= 0 && hit(PARAMS[open].key, "toggle", 1, &tx, &ty)) {
        click(tx, ty); shot(h, argv[2], "types");
        if (hit(fld, "radio", 5, &x, &y)) { click(x, y); NEAR(fld, 5 / 6.0, .01, "TYPE pick"); }
        a = px("b3_freq"); b = py("dy_3");
        click(tx, ty); click(a + 250, b > 250 ? 130 : 380);  /* beside the list: closes it and moves nothing */
        NEAR("b3_freq", (a - 72) / 1152, 1e-6, "a click beside the open list");
        shot(h, argv[2], "closed");
        ev(ButtonPress, 1, a, b); ev(MotionNotify, 0, a + 60, b); ev(ButtonRelease, 1, a + 60, b);
        NEAR("b3_freq", (a + 60 - 72) / 1152, .004, "the list closed: points move again");
    }
    if (hit("theme_next", "toggle", 1, &x, &y)) { a = G("theme"); click(x, y); audio(20); CHECK(fabs(G("theme") - a) > .2, "theme arrow"); shot(h, argv[2], "theme2"); }
    v->removed(view); v->release(view); pl.e->setComponentHandler(pl.ctrl, NULL); teardown(&pl); plug_free(&pl);
    printf(failures ? "%d FAILED\n" : "desktop window: all passed\n", failures);
    return failures != 0;
}
