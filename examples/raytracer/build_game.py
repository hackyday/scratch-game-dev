# -*- coding: utf-8 -*-
"""Ray tracer in Scratch: sfere, pavimento a scacchi, ombre, riflessi, 5 scene di test."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'scripts'))
import sb3_builder as S

p = S.Project()
blank = '<svg xmlns="http://www.w3.org/2000/svg" width="480" height="360"><rect width="480" height="360" fill="#101018"/></svg>'
p.stage.costume(blank, name="nero", rotation_center=(240, 180))
pen = p.sprite("Raytracer", visible=False)
pen.costume('<svg xmlns="http://www.w3.org/2000/svg" width="2" height="2"/>', name="p", rotation_center=(1, 1))
p.use_extension("pen")

# ---------- mini DSL: ogni uso di un'espressione crea blocchi nuovi ----------
class E:
    def __init__(s, make): s.make = make
    def __add__(a, b): return op("operator_add", a, b)
    def __radd__(a, b): return op("operator_add", b, a)
    def __sub__(a, b): return op("operator_subtract", a, b)
    def __rsub__(a, b): return op("operator_subtract", b, a)
    def __mul__(a, b): return op("operator_multiply", a, b)
    def __rmul__(a, b): return op("operator_multiply", b, a)
    def __truediv__(a, b): return op("operator_divide", a, b)
    def __rtruediv__(a, b): return op("operator_divide", b, a)
    def __gt__(a, b): return cmp("operator_gt", a, b)
    def __lt__(a, b): return cmp("operator_lt", a, b)

def I(x):
    return x.make() if isinstance(x, E) else S.v(x)
def op(code, a, b):
    return E(lambda: S.blk(code, NUM1=I(a), NUM2=I(b)))
def cmp(code, a, b):
    return E(lambda: S.blk(code, OPERAND1=I(a), OPERAND2=I(b)))
def eq(a, b): return cmp("operator_equals", a, b)
def AND(a, b): return E(lambda: S.blk("operator_and", OPERAND1=I(a), OPERAND2=I(b)))
def math(fn, a): return E(lambda: S.blk("operator_mathop", fields={"OPERATOR": [fn, None]}, NUM=I(a)))
def sqrt(a): return math("sqrt", a)
def floor(a): return math("floor", a)
def mod(a, b): return op("operator_mod", a, b)

class Var(E):
    def __init__(s, name, val=0):
        s.name = name; s.id = p.variable(name, val)
        super().__init__(lambda: [3, [12, s.name, s.id], [10, ""]])
    def set(s, x): return S.blk("data_setvariableto", fields={"VARIABLE": [s.name, s.id]}, VALUE=I(x))
    def add(s, x): return S.blk("data_changevariableby", fields={"VARIABLE": [s.name, s.id]}, VALUE=I(x))

class Lst:
    def __init__(s, name): s.name = name; s.id = p.list(name)
    def f(s): return {"LIST": [s.name, s.id]}
    def __getitem__(s, i): return E(lambda: S.blk("data_itemoflist", fields=s.f(), INDEX=I(i)))
    def clear(s): return S.blk("data_deletealloflist", fields=s.f())
    def push(s, x): return S.blk("data_addtolist", fields=s.f(), ITEM=I(x))
    def length(s): return E(lambda: S.blk("data_lengthoflist", fields=s.f()))

def IF(c, *body): return S.blk("control_if", CONDITION=I(c), SUBSTACK=S.seq(*body))
def IFE(c, a, b): return S.blk("control_if_else", CONDITION=I(c), SUBSTACK=S.seq(*a), SUBSTACK2=S.seq(*b))
def REP(n, *body): return S.blk("control_repeat", TIMES=I(n), SUBSTACK=S.seq(*body))

def proc(name):
    return pen.custom_block(name, [], warp=True)
def define(cb, *body): pen.script(cb.definition, *body)
def call(cb): return pen.call(cb)

# ---------- dati ----------
scena = Var("scena", 1); px_size = Var("pixel", 4); maxb = Var("rimbalzi", 3); aa = Var("antialias", 0)
tempo = Var("secondi", 0)
sx, sy, sz, sr, scr, scg, scb, srf = [Lst(n) for n in ("sfX","sfY","sfZ","sfR","sfRed","sfGreen","sfBlue","sfRefl")]
lists = (sx, sy, sz, sr, scr, scg, scb, srf)
lx, ly, lz = Var("luceX"), Var("luceY"), Var("luceZ")
camx, camy, camz, pitch = Var("camX"), Var("camY"), Var("camZ"), Var("camPitch")
f1r, f1g, f1b, f2r, f2g, f2b, frefl = [Var(n) for n in ("p1r","p1g","p1b","p2r","p2g","p2b","pRefl")]
hr, hg, hb, tr, tg, tb = [Var(n) for n in ("orizR","orizG","orizB","cieloR","cieloG","cieloB")]
ox, oy, oz, dx, dy, dz = [Var(n) for n in ("ox","oy","oz","dx","dy","dz")]
t, hit, i, t0, b, c, disc = [Var(n) for n in ("t","hit","i","t0","b","c","disc")]
qx, qy, qz = Var("qx"), Var("qy"), Var("qz")
nx, ny, nz = Var("nx"), Var("ny"), Var("nz")
Lx, Ly, Lz, ldist, ln = [Var(n) for n in ("Lx","Ly","Lz","distLuce","len")]
cr, cg, cb_, refl, weight, shadow, diff, spec, shade, dn, k = [Var(n) for n in ("cr","cg","cb","refl","peso","ombra","diff","spec","shade","dn","k")]
accR, accG, accB, depth, attivo = [Var(n) for n in ("accR","accG","accB","depth","attivo")]
sumR, sumG, sumB, scrx, scry, col, lastcol = [Var(n) for n in ("sumR","sumG","sumB","schermoX","schermoY","colore","ultimoColore")]
ax, ay = Var("aaX"), Var("aaY")

# ---------- intersezione sfera: imposta disc e t0 ----------
sphere_test = proc("intersezione sfera")
define(sphere_test,
    qx.set(ox - sx[i]), qy.set(oy - sy[i]), qz.set(oz - sz[i]),
    b.set(qx*dx + qy*dy + qz*dz),
    c.set(qx*qx + qy*qy + qz*qz - sr[i]*sr[i]),
    disc.set(b*b - c),
    t0.set(-1),
    IF(disc > 0, t0.set((0 - b) - sqrt(disc))),
)

closest = proc("trova oggetto vicino")
define(closest,
    t.set(100000), hit.set(0), i.set(1),
    REP(sx.length(),
        call(sphere_test),
        IF(AND(t0 > 0.001, t0 < t), t.set(t0), hit.set(i)),
        i.add(1)),
    IF(dy < -0.0001,
        t0.set((0 - oy) / dy),
        IF(AND(t0 > 0.001, t0 < t), t.set(t0), hit.set(-1))),
)

shadow_test = proc("calcola ombra")
define(shadow_test,
    shadow.set(0), i.set(1),
    REP(sx.length(),
        call(sphere_test),
        IF(AND(t0 > 0.001, t0 < ldist), shadow.set(1)),
        i.add(1)),
)

sky = proc("colore cielo")
define(sky,
    k.set(dy), IF(k < 0, k.set(0)), k.set(sqrt(k)),
    cr.set(hr + (tr - hr)*k), cg.set(hg + (tg - hg)*k), cb_.set(hb + (tb - hb)*k),
    accR.add(weight*cr), accG.add(weight*cg), accB.add(weight*cb_),
    attivo.set(0),
)

surface = proc("colora superficie")
define(surface,
    # punto colpito
    ox.set(ox + t*dx), oy.set(oy + t*dy), oz.set(oz + t*dz),
    IFE(eq(hit, -1),
        [nx.set(0), ny.set(1), nz.set(0), refl.set(frefl),
         IFE(eq(mod(floor(ox) + floor(oz), 2), 0),
             [cr.set(f1r), cg.set(f1g), cb_.set(f1b)],
             [cr.set(f2r), cg.set(f2g), cb_.set(f2b)])],
        [nx.set((ox - sx[hit]) / sr[hit]), ny.set((oy - sy[hit]) / sr[hit]), nz.set((oz - sz[hit]) / sr[hit]),
         refl.set(srf[hit]), cr.set(scr[hit]), cg.set(scg[hit]), cb_.set(scb[hit])]),
    k.set(t),   # distanza, per la foschia
    # sposto l'origine per evitare auto-intersezioni
    ox.set(ox + 0.002*nx), oy.set(oy + 0.002*ny), oz.set(oz + 0.002*nz),
    Lx.set(lx - ox), Ly.set(ly - oy), Lz.set(lz - oz),
    ldist.set(sqrt(Lx*Lx + Ly*Ly + Lz*Lz)),
    Lx.set(Lx / ldist), Ly.set(Ly / ldist), Lz.set(Lz / ldist),
    diff.set(nx*Lx + ny*Ly + nz*Lz), IF(diff < 0, diff.set(0)),
    dn.set(dx*nx + dy*ny + dz*nz),
    # direzione riflessa (diventa il prossimo raggio)
    dx.set(dx - 2*dn*nx), dy.set(dy - 2*dn*ny), dz.set(dz - 2*dn*nz),
    spec.set(dx*Lx + dy*Ly + dz*Lz), IF(spec < 0, spec.set(0)),
    spec.set(spec*spec), spec.set(spec*spec), spec.set(spec*spec), spec.set(spec*spec), spec.set(spec*spec),
    IF(eq(hit, -1), spec.set(0)),
    # raggio d'ombra: salvo la direzione riflessa
    nx.set(dx), ny.set(dy), nz.set(dz),
    dx.set(Lx), dy.set(Ly), dz.set(Lz),
    call(shadow_test),
    dx.set(nx), dy.set(ny), dz.set(nz),
    IF(eq(shadow, 1), diff.set(0), spec.set(0)),
    shade.set(0.22 + 0.78*diff),
    cr.set(cr*shade + 220*spec), cg.set(cg*shade + 220*spec), cb_.set(cb_*shade + 220*spec),
    # foschia verso l'orizzonte sul pavimento (riduce il moiré)
    IF(AND(eq(hit, -1), k > 12),
        k.set((k - 12) / 30), IF(k > 1, k.set(1)),
        cr.set(cr + (hr - cr)*k), cg.set(cg + (hg - cg)*k), cb_.set(cb_ + (hb - cb_)*k),
        refl.set(refl*(1 - k))),
    IF(depth > maxb - 1, refl.set(0)),
    accR.add(weight*(1 - refl)*cr), accG.add(weight*(1 - refl)*cg), accB.add(weight*(1 - refl)*cb_),
    weight.set(weight*refl),
    IF(weight < 0.01, attivo.set(0)),
)

trace = proc("traccia raggio")
define(trace,
    ox.set(camx), oy.set(camy), oz.set(camz),
    dx.set(ax / 400), dy.set(ay / 400 - pitch), dz.set(1),
    ln.set(sqrt(dx*dx + dy*dy + 1)),
    dx.set(dx / ln), dy.set(dy / ln), dz.set(dz / ln),
    accR.set(0), accG.set(0), accB.set(0), weight.set(1), depth.set(0), attivo.set(1),
    S.blk("control_repeat_until", CONDITION=I(eq(attivo, 0)), SUBSTACK=S.seq(
        call(closest),
        IFE(eq(hit, 0), [call(sky)], [call(surface)]),
        depth.add(1))),
    IF(accR > 255, accR.set(255)), IF(accG > 255, accG.set(255)), IF(accB > 255, accB.set(255)),
)

row = proc("disegna riga")
define(row,
    scrx.set(-240 + px_size/2),
    S.blk("motion_gotoxy", X=I(scrx), Y=I(scry)),
    REP(480 / px_size,
        IFE(eq(aa, 0),
            [ax.set(scrx), ay.set(scry), call(trace), sumR.set(accR), sumG.set(accG), sumB.set(accB)],
            [sumR.set(0), sumG.set(0), sumB.set(0),
             ay.set(scry - px_size/4),
             REP(2,
                 ax.set(scrx - px_size/4),
                 REP(2, call(trace), sumR.add(accR/4), sumG.add(accG/4), sumB.add(accB/4), ax.add(px_size/2)),
                 ay.add(px_size/2))]),
        col.set(floor(sumR)*65536 + floor(sumG)*256 + floor(sumB)),
        S.blk("pen_setPenColorToColor", COLOR=I(col)),
        S.blk("motion_gotoxy", X=I(scrx), Y=I(scry)),
        S.blk("pen_penDown"), S.blk("pen_penUp"),
        scrx.add(px_size)),
)

# ---------- scene ----------
def sphere(x, y, z, r, rgb, rf):
    return [l.push(val) for l, val in zip(lists, (x, y, z, r, *rgb, rf))]
def setup(light, cam, floor1, floor2, floor_r, horizon, top):
    out = []
    for vars_, vals in (((lx,ly,lz), light), ((camx,camy,camz,pitch), cam), ((f1r,f1g,f1b), floor1),
                        ((f2r,f2g,f2b), floor2), ((frefl,), (floor_r,)), ((hr,hg,hb), horizon), ((tr,tg,tb), top)):
        out += [v.set(x) for v, x in zip(vars_, vals)]
    return out

scenes = []
# 1: tre sfere classiche
scenes.append(setup((-5,7,1), (0,1.6,0,0.12), (230,230,230), (40,40,48), 0.15, (190,215,255), (50,100,200))
    + sphere(0,1,6,1,(230,40,40),0.3) + sphere(-2.2,0.8,7,0.8,(40,200,80),0.2) + sphere(2.1,0.7,5.2,0.7,(50,90,240),0.25))
# 2: specchi
scenes.append(setup((0,8,3), (0,2,0,0.18), (240,200,90), (60,30,20), 0.25, (255,170,120), (40,30,90))
    + sphere(-1.6,1.4,7,1.4,(220,220,230),0.85) + sphere(1.6,1.4,7,1.4,(230,210,170),0.85)
    + sphere(0,0.5,5,0.5,(255,30,60),0.1) + sphere(0,0.35,8.8,0.35,(30,220,255),0.1))
# 3: ombre (luce laterale, sfere sospese)
scenes.append(setup((6,6,3), (0,2.4,0,0.25), (210,210,200), (170,170,165), 0.0, (200,200,210), (120,130,160))
    + sphere(0,2.2,6.5,0.8,(250,160,30),0.0) + sphere(-1.9,0.6,6,0.6,(130,70,220),0.0)
    + sphere(1.8,0.9,7.5,0.9,(30,170,170),0.0) + sphere(-0.2,0.3,4.6,0.3,(240,60,140),0.0))
# 4: griglia di sfere con riflettività crescente
s4 = setup((-3,8,0), (0,3,0,0.32), (90,90,100), (30,30,36), 0.3, (120,140,190), (10,12,35))
palette = [(240,60,60),(240,160,40),(230,230,50),(60,210,90),(50,120,240)]
for rz, z in enumerate((6, 8.4)):
    for n in range(5):
        s4 += sphere(-2.8 + 1.4*n, 0.55, z, 0.55, palette[(n + rz*2) % 5], n*0.2)
scenes.append(s4)
# 5: pupazzo di neve
scenes.append(setup((-4,6,1), (0,2,0,0.1), (235,240,255), (205,215,240), 0.05, (150,170,210), (15,25,60))
    + sphere(0,0.9,6,0.9,(245,245,255),0.05) + sphere(0,2.1,6,0.6,(245,245,255),0.05) + sphere(0,2.95,6,0.4,(245,245,255),0.05)
    + sphere(0,2.95,5.58,0.09,(255,130,20),0.0) + sphere(-0.15,3.1,5.64,0.05,(10,10,10),0.0) + sphere(0.15,3.1,5.64,0.05,(10,10,10),0.0)
    + sphere(0,2.3,5.43,0.07,(30,30,40),0.0) + sphere(0,2.0,5.4,0.07,(30,30,40),0.0) + sphere(2.3,0.6,6.5,0.6,(200,30,40),0.5))

load = proc("carica scena")
define(load,
    *[l.clear() for l in lists],
    *[IF(eq(scena, n+1), *body) for n, body in enumerate(scenes)])

# ---------- script principali ----------
pen.script(p.broadcast_receive("render"),
    S.blk("pen_clear"), S.blk("pen_penUp"),
    call(load),
    S.blk("pen_setPenSizeTo", SIZE=I(px_size*1.5)),
    S.blk("sensing_resettimer"),
    scry.set(180 - px_size/2),
    REP(360 / px_size,
        call(row), scry.set(scry - px_size),
        tempo.set(E(lambda: S.blk("sensing_timer")))),
)
pen.script(S.when_flag(), scena.set(1), px_size.set(4), maxb.set(3), aa.set(0), p.broadcast_send("render"))
for n in range(1, 6):
    pen.script(S.when_key(str(n)), scena.set(n), p.broadcast_send("render"))
for key, size in (("q", 8), ("w", 4), ("e", 2), ("r", 1)):
    pen.script(S.when_key(key), px_size.set(size), p.broadcast_send("render"))
pen.script(S.when_key("a"), aa.set(1 - aa), p.broadcast_send("render"))
pen.script(S.when_key("up arrow"), IF(maxb < 6, maxb.add(1)), p.broadcast_send("render"))
pen.script(S.when_key("down arrow"), IF(maxb > 1, maxb.add(-1)), p.broadcast_send("render"))
pen.script(S.when_key("space"), p.broadcast_send("render"))

p.monitor("scena", x=5, y=5)
p.monitor("secondi", x=5, y=32)
p.build(os.path.join(os.path.dirname(os.path.abspath(__file__)), "raytracer.sb3"))
