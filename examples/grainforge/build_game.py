import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "scripts"))
import sb3_builder as S, assets as A

# name color kind(0 solid,1 powder,2 liquid,3 gas) density spawnT hotAt hotTo coldAt coldTo life lifeTo
E = """
Air #0b0d12 3 1
Border #555555 0 999
Wall #8a8f99 0 999
Sand #e8c873 1 16 . 900 Glass
Water #3b82f6 2 10 . 100 Steam 0 Ice
Salt #f4f4f0 1 15 . 800 MoltenSalt
SaltWater #5fa0d8 2 11 . 105 Steam -12 Ice
Stone #777b82 0 50 . 1000 Lava
Gravel #9a958c 1 20 . 1000 Lava
Dirt #7a5230 1 14
Mud #54392a 2 17 . 120 Dirt
Clay #b5785a 1 15 . 600 Brick
Brick #a8432f 0 50 . 1400 Lava
Glass #bfe8ee 0 30 . 1100 MoltenGlass
MoltenGlass #ffb36b 2 24 1300 . . 700 Glass
Lava #ff5a1f 2 30 1300 . . 700 Stone
Obsidian #2b2140 0 50 . 1500 Lava
Ice #b7e3ff 0 9 -15 3 Water
Snow #eef6ff 1 3 -8 3 Water
Steam #cfd8e3 3 0.5 120 . . 85 Water
Cloud #e9eef5 3 0.9 . . . . . 500 Water
Fire #ff8c1a 3 0.3 800 . . 100 Smoke 25 Smoke
Smoke #55545a 3 0.6 . . . . . 100 Air
Ash #a9a7a3 1 7
Wood #8b5a2b 0 40 . 320 Ember
Ember #d9481c 0 40 600 . . 90 Ash 80 Ash
Sawdust #d2a86e 1 6 . 280 Fire
Coal #23232a 1 18 . 450 Ember
Plant #3faa45 0 30 . 220 Fire
Seed #b9d36a 1 12 . 220 Fire
Flower #ff78c4 0 30 . 200 Fire
Fungus #c9a0dc 0 30 . 180 Fire
Oil #6b5324 2 8 . 250 Fire
Petrol #c7b34a 2 7 . 150 Fire
Alcohol #c9e6f5 2 8 . 120 Fire
Wax #f3e3b5 0 20 . 70 MoltenWax
MoltenWax #ffe9a0 2 9 90 400 Fire 45 Wax
Gas #8fae7a 3 0.7 . 250 Fire
Hydrogen #d5c2ff 3 0.1 . 400 Blast
Oxygen #a8d8ff 3 1.1
Methane #a3c4a0 3 0.6 . 350 Blast
Acid #9dff3d 2 12
AcidGas #c4ff8a 3 0.8 . . . . . 120 Air
Metal #b8c0cc 0 60 . 1500 MoltenMetal
MoltenMetal #ffc25c 2 40 1700 . . 1200 Metal
Rust #a4512a 1 25 . 1500 MoltenMetal
Copper #c97b4a 0 60 . 1085 Lava
Charge #fff45c 0 60 . . . . . 2 Cooling
Cooling #e09a66 0 60 . . . . . 4 Copper
Battery #2fbf71 0 999
MoltenSalt #ffd9a8 2 22 900 . . 750 Salt
Sugar #fffaf0 1 14 . 190 Caramel
Caramel #b86b1e 2 13 . 350 Ember
Gunpowder #4d4d55 1 17 . 200 Blast
TNT #d92e4a 0 40 . 200 Blast
Blast #fff0a0 3 0.2 1500 . . . . 4 Fire
Virus #b026ff 2 10 . 300 Fire 
Cure #35f0d0 2 10
Ant #7b1f12 1 13 . 150 Ash
Fish #ff9f68 1 10 . 90 Ash
Algae #1f7a5c 2 10 . 150 Ash
Void #3a0050 0 999
Cloner #c8a000 0 999
Heater #ff3030 0 999 900
Freezer #30b8ff 0 999 -80
""".split("\n")
E = [l.split() for l in E if l.strip()]
names = [e[0] for e in E]; N = len(E)
ID = {n: i+1 for i, n in enumerate(names)}
def col(e, k, d): return e[k] if len(e) > k and e[k] != "." else d
def eid(n): return ID[n] if n else 0

RA, RB, RC = [0]*(N*N), [0]*(N*N), [0]*(N*N)
def R(a, b, na, nb, ch=100):
    for x, y, p, q in ((a, b, na, nb), (b, a, nb, na)):
        k = (ID[x]-1)*N + ID[y]-1
        RA[k], RB[k], RC[k] = ID[p], ID[q], ch
R("Water","Salt","SaltWater","Air",30); R("Water","Dirt","Mud","Air",20)
R("Water","Lava","Steam","Obsidian"); R("Water","Fire","Steam","Air")
R("Water","Sugar","Water","Air",5); R("Salt","Ice","Air","SaltWater",10)
R("Water","Seed","Air","Plant",10); R("Water","Plant","Plant","Plant",3)
R("Mud","Seed","Dirt","Flower",5); R("Water","Fungus","Fungus","Fungus",2)
R("Water","Algae","Algae","Algae",1); R("Fish","Algae","Fish","Water",10)
R("Ant","Sugar","Ant","Air",20); R("Ant","Plant","Ant","Air",3)
R("Water","Metal","Water","Rust",1); R("SaltWater","Metal","SaltWater","Rust",4)
for t in ["Sand","Stone","Gravel","Dirt","Wood","Metal","Copper","Glass","Plant","Brick","Rust","Ash","Ant","Flower","Fungus"]:
    if t != "Glass": R("Acid", t, "AcidGas", "Air", 8)
for t in ["Plant","Water","Fish","Ant","Flower","Fungus","Algae","Sand","Wood"]:
    R("Virus", t, "Virus", "Virus", 8); R("Cure", "Virus", "Cure", "Cure", 40)
for t in ["Wood","Plant","Coal","Oil","Petrol","Alcohol","Sawdust","Fungus","Flower","Seed","Gas"]:
    R("Fire", t, "Fire", "Ember" if t in ("Wood","Coal") else "Fire", 12)
for t in ["Gunpowder","TNT","Hydrogen","Methane"]:
    R("Fire", t, "Fire", "Blast", 60); R("Blast", t, "Blast", "Blast", 90)
for t in ["Sand","Dirt","Wood","Glass","Plant","Brick","Gravel","Stone","Water"]:
    R("Blast", t, "Blast", "Fire", 20)
R("Battery","Copper","Battery","Charge"); R("Charge","Copper","Charge","Charge")
for t in ["Gunpowder","TNT","Hydrogen"]: R("Charge", t, "Charge", "Blast")

p = S.Project(); p.use_extension("pen")
p.stage.costume(A.backdrop("#0b0d12", "#0b0d12"), name="bg", rotation_center=(240, 180))
sp = p.sprite("Engine", visible=False); sp.costume(A.circle("#ffffff"), name="dot", rotation_center=(32, 32))
W, H = 98, 62

tables = {
 "name": names, "color": [e[1] for e in E], "kind": [int(e[2]) for e in E],
 "dens": [float(e[3]) for e in E], "spawnT": [col(e,4,20) for e in E],
 "hotAt": [col(e,5,99999) for e in E], "hotTo": [eid(col(e,6,"")) for e in E],
 "coldAt": [col(e,7,-9999) for e in E], "coldTo": [eid(col(e,8,"")) for e in E],
 "life": [col(e,9,0) for e in E], "lifeTo": [eid(col(e,10,"")) for e in E],
 "RA": RA, "RB": RB, "RC": RC}
for k, val in tables.items(): p.list(k, val)
for k in ["cell","temp","age","moved"]: p.list(k, [])

def V(n): return p.var(n)
def B(op, **k): return S.blk(op, **k)
def L(n): return p.listref(n)[1:]
def item(l, i): return B("data_itemoflist", INDEX=i, fields={"LIST": L(l)})
def put(l, i, x): return B("data_replaceitemoflist", INDEX=i, ITEM=x, fields={"LIST": L(l)})
def add(l, x): return B("data_addtolist", ITEM=x, fields={"LIST": L(l)})
def wipe(l): return B("data_deletealloflist", fields={"LIST": L(l)})
def VID(n): V(n); return [n, p.var(n)[2]]
def st(n, x): return B("data_setvariableto", VALUE=x, fields={"VARIABLE": VID(n)})
def ch(n, x): return B("data_changevariableby", VALUE=x, fields={"VARIABLE": VID(n)})
def op(o, a, b): return B("operator_"+o, NUM1=a, NUM2=b)
def add_(a,b): return op("add",a,b)
def sub(a,b): return op("subtract",a,b)
def mul(a,b): return op("multiply",a,b)
def div(a,b): return op("divide",a,b)
def mod(a,b): return op("mod",a,b)
def cmp(o,a,b): return B("operator_"+o, OPERAND1=a, OPERAND2=b)
gt=lambda a,b: cmp("gt",a,b); lt=lambda a,b: cmp("lt",a,b); eq=lambda a,b: cmp("equals",a,b)
def AND(a,b): return B("operator_and", OPERAND1=a, OPERAND2=b)
def NOT(a): return B("operator_not", OPERAND=a)
def rnd(a,b): return S.random(a,b)
def IF(c, *x): return B("control_if", CONDITION=c, SUBSTACK=S.seq(*x))
def IFE(c, x, y): return B("control_if_else", CONDITION=c, SUBSTACK=S.seq(*x), SUBSTACK2=S.seq(*y))
def REP(n, *x): return B("control_repeat", TIMES=n, SUBSTACK=S.seq(*x))
n = S.v
i, j, a = lambda: V("i"), lambda: V("j"), S.arg

def proc(sig, args, body):
    cb = sp.custom_block(sig, [(x, 0) for x in args], warp=True)
    sp.script(cb.definition, *body); return cb
def call(cb, **k): return p.call(cb, **k)

setc = proc("set %n to %n", ["P","T"], [
    put("cell", a("P"), a("T")),
    IF(NOT(eq(item("spawnT", a("T")), n(20))), put("temp", a("P"), item("spawnT", a("T")))),
    IFE(gt(item("life", a("T")), n(0)), [put("age", a("P"), add_(item("life", a("T")), rnd(0,6)))], [put("age", a("P"), n(0))])])

swap = proc("swap %n %n", ["P","Q"], [
    *[S_ for l in ["cell","temp","age"] for S_ in (st("tmp", item(l, a("P"))), put(l, a("P"), item(l, a("Q"))), put(l, a("Q"), V("tmp")))],
    put("moved", a("Q"), V("frame")), st("done", n(1))])

# try to move cell i to q
move = proc("move %n", ["Q"], [
    IF(eq(V("done"), n(0)),
      st("t", item("cell", a("Q"))),
      IF(gt(item("kind", V("t")), n(1)),
        IFE(eq(V("k"), n(3)),
            [IF(eq(V("t"), n(1)), call(swap, P=i(), Q=a("Q")))],
            [IF(lt(item("dens", V("t")), item("dens", V("c"))), call(swap, P=i(), Q=a("Q")))])))])

update = proc("update", [], [
    st("c", item("cell", i())),
    IF(AND(gt(V("c"), n(2)), NOT(eq(item("moved", i()), V("frame")))),
      st("r", rnd(1,4)),
      IF(eq(V("r"), n(1)), st("j", add_(i(), n(1)))),
      IF(eq(V("r"), n(2)), st("j", sub(i(), n(1)))),
      IF(eq(V("r"), n(3)), st("j", add_(i(), n(W)))),
      IF(eq(V("r"), n(4)), st("j", sub(i(), n(W)))),
      st("d", item("cell", j())),
      # heat exchange
      st("t", div(add_(item("temp", i()), item("temp", j())), n(2))),
      put("temp", i(), V("t")), put("temp", j(), V("t")),
      IF(NOT(eq(item("spawnT", V("c")), n(20))),
         IF(gt(V("c"), n(N-2)), put("temp", i(), item("spawnT", V("c"))))),
      IF(gt(item("temp", i()), item("hotAt", V("c"))), call(setc, P=i(), T=item("hotTo", V("c")))),
      IF(lt(item("temp", i()), item("coldAt", V("c"))), call(setc, P=i(), T=item("coldTo", V("c")))),
      IF(gt(item("age", i()), n(0)),
         put("age", i(), sub(item("age", i()), n(1))),
         IF(lt(item("age", i()), n(1)), call(setc, P=i(), T=item("lifeTo", V("c"))))),
      st("c", item("cell", i())),
      IF(AND(eq(V("c"), n(ID["Void"])), gt(V("d"), n(ID["Wall"]))),
         IF(lt(V("d"), n(ID["Void"])), call(setc, P=j(), T=n(1)))),
      IF(eq(V("c"), n(ID["Cloner"])),
         IF(AND(gt(V("d"), n(ID["Wall"])), NOT(eq(V("d"), n(ID["Cloner"])))), st("src", V("d"))),
         IF(AND(eq(V("d"), n(1)), gt(V("src"), n(2))), call(setc, P=j(), T=V("src")))),
      st("key", add_(mul(sub(V("c"), n(1)), n(N)), item("cell", j()))),
      IF(gt(item("RA", V("key")), n(0)),
         IF(lt(rnd(1,100), add_(item("RC", V("key")), n(1))),
            call(setc, P=i(), T=item("RA", V("key"))),
            call(setc, P=j(), T=item("RB", V("key"))),
            put("moved", j(), V("frame")))),
      st("c", item("cell", i())), st("k", item("kind", V("c"))), st("done", n(0)),
      st("side", sub(mul(rnd(0,1), n(2)), n(1))),
      IF(gt(V("k"), n(0)),
         st("dy", n(-W)),
         IF(AND(eq(V("k"), n(3)), lt(item("dens", V("c")), n(1))), st("dy", n(W))),
         IF(eq(V("k"), n(3)), IF(lt(rnd(1,3), n(2)), st("dy", n(0)))),
         call(move, Q=add_(i(), V("dy"))),
         call(move, Q=add_(add_(i(), V("dy")), V("side"))),
         IF(gt(V("k"), n(1)), call(move, Q=add_(i(), V("side"))))))])

sim = proc("simulate", [], [
    ch("frame", n(1)), st("y", n(1)),
    REP(n(H-2),
        st("x", n(0)),
        REP(n(W-2),
            IFE(eq(mod(V("frame"), n(2)), n(0)),
                [st("i", add_(mul(V("y"), n(W)), add_(V("x"), n(2))))],
                [st("i", add_(mul(V("y"), n(W)), sub(n(W-1), V("x"))))]),
            call(update), ch("x", n(1))),
        ch("y", n(1)))])

clear = proc("clear", [], [
    wipe("cell"), wipe("temp"), wipe("age"), wipe("moved"), st("i", n(0)),
    REP(n(W*H),
        st("x", mod(i(), n(W))), st("y", B("operator_mathop", NUM=div(i(), n(W)), fields={"OPERATOR": ["floor", None]})),
        st("c", n(1)),
        IF(eq(V("x"), n(0)), st("c", n(2))),
        IF(eq(V("x"), n(W-1)), st("c", n(2))),
        IF(eq(V("y"), n(0)), st("c", n(2))),
        IF(eq(V("y"), n(H-1)), st("c", n(2))),
        add("cell", V("c")), add("temp", n(20)), add("age", n(0)), add("moved", n(0)),
        ch("i", n(1)))])

def line(x1, y, x2, colr, size):
    return [B("pen_setPenSizeTo", SIZE=n(size)), B("pen_setPenColorToColor", COLOR=colr),
            B("motion_gotoxy", X=x1, Y=y), B("pen_penDown"), B("motion_setx", X=x2), B("pen_penUp")]
def sx(x): return add_(mul(x, n(5)), n(-242.5))

run = proc("run %n %n %s", ["X1","X2","C"], [
    IF(NOT(eq(a("C"), S.s("#0b0d12"))), *line(sx(a("X1")), V("py"), sx(a("X2")), a("C"), 5))])

draw = proc("draw", [], [
    B("pen_clear"), st("y", n(1)),
    REP(n(H-2),
        st("py", add_(mul(V("y"), n(5)), n(-122.5))),
        st("x", n(1)), st("start", n(1)), st("run", S.s("#0b0d12")),
        REP(n(W-2),
            st("i", add_(mul(V("y"), n(W)), add_(V("x"), n(1)))),
            st("col", item("color", item("cell", i()))),
            IF(eq(V("heatview"), n(1)),
               st("col", S.s("#2244aa")),
               IF(lt(item("temp", i()), n(0)), st("col", S.s("#88e0ff"))),
               IF(gt(item("temp", i()), n(40)), st("col", S.s("#cc55aa"))),
               IF(gt(item("temp", i()), n(200)), st("col", S.s("#ff5522"))),
               IF(gt(item("temp", i()), n(900)), st("col", S.s("#ffee66")))),
            IF(NOT(eq(V("col"), V("run"))),
               call(run, X1=V("start"), X2=sub(V("x"), n(1)), C=V("run")),
               st("run", V("col")), st("start", V("x"))),
            ch("x", n(1))),
        call(run, X1=V("start"), X2=n(W-2), C=V("run")),
        ch("y", n(1))),
    # palette: 24 per row
    st("m", n(1)),
    REP(n(N),
        st("x", add_(mul(mod(sub(V("m"), n(1)), n(24)), n(20)), n(-230))),
        st("py", sub(n(-130), mul(B("operator_mathop", NUM=div(sub(V("m"), n(1)), n(24)), fields={"OPERATOR": ["floor", None]}), n(19)))),
        IF(eq(V("m"), V("sel")), *line(sub(V("x"), n(1)), V("py"), add_(V("x"), n(1)), S.color("#ffffff"), 19)),
        *line(sub(V("x"), n(1)), V("py"), add_(V("x"), n(1)), item("color", V("m")), 15),
        ch("m", n(1)))])

mx, my = lambda: B("sensing_mousex"), lambda: B("sensing_mousey")
def floor(x): return B("operator_mathop", NUM=x, fields={"OPERATOR": ["floor", None]})

paint = proc("paint", [], [
    IF(B("sensing_mousedown"),
      IFE(lt(my(), n(-120)),
        [st("m", add_(add_(floor(div(add_(mx(), n(240)), n(20))), n(1)), mul(floor(div(sub(n(-120.5), my()), n(19))), n(24)))),
         IF(AND(gt(V("m"), n(0)), lt(V("m"), n(N+1))),
            IF(NOT(eq(V("m"), n(2))), st("sel", V("m")), st("element", item("name", V("m")))))],
        [st("bx", add_(floor(div(add_(mx(), n(240)), n(5))), n(1))),
         st("by", add_(floor(div(add_(my(), n(120)), n(5))), n(1))),
         st("u", sub(n(0), V("brush"))),
         REP(add_(mul(V("brush"), n(2)), n(1)),
             st("w", sub(n(0), V("brush"))),
             REP(add_(mul(V("brush"), n(2)), n(1)),
                 st("x", add_(V("bx"), V("u"))), st("y", add_(V("by"), V("w"))),
                 IF(AND(AND(gt(V("x"), n(0)), lt(V("x"), n(W-1))), AND(gt(V("y"), n(0)), lt(V("y"), n(H-1)))),
                    st("j", add_(mul(V("y"), n(W)), add_(V("x"), n(1)))),
                    IF(B("operator_or", OPERAND1=eq(V("sel"), n(1)), OPERAND2=eq(item("cell", j()), n(1))),
                       put("temp", j(), n(20)), call(setc, P=j(), T=V("sel")))),
                 ch("w", n(1))),
             ch("u", n(1)))]))])

sp.script(S.when_flag(), st("frame", n(0)), st("sel", n(ID["Sand"])), st("element", S.s("Sand")),
    st("brush", n(2)), st("paused", n(0)), st("heatview", n(0)), st("src", n(0)), call(clear),
    B("control_forever", SUBSTACK=S.seq(call(paint), IF(eq(V("paused"), n(0)), call(sim)), call(draw))))
def key(k, *x): sp.script(S.when_key(k), *x)
key("space", st("paused", sub(n(1), V("paused"))))
key("right arrow", IF(eq(V("paused"), n(1)), call(sim)))
key("up arrow", IF(lt(V("brush"), n(8)), ch("brush", n(1))))
key("down arrow", IF(gt(V("brush"), n(0)), ch("brush", n(-1))))
key("t", st("heatview", sub(n(1), V("heatview"))))
key("c", st("paused", n(1)), call(clear), st("paused", n(0)))
p.monitor("element", x=5, y=5); p.monitor("brush", x=5, y=32)
p.build(os.path.join(os.path.dirname(os.path.abspath(__file__)), "grainforge.sb3"))
print(N, "elements,", sum(1 for x in RA if x)//2, "reaction pairs")
