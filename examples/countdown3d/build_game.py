import os, sys, datetime as D
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'scripts'))
import sb3_builder as S
sys.path.insert(0, HERE)
import grafica as G

def easter(y):
    a, b, c = y % 19, y // 100, y % 100
    d, e = divmod(b, 4); g = (8*b + 13) // 25
    h = (19*a + b - d - g + 15) % 30; i, k = divmod(c, 4)
    l = (32 + 2*e + 2*i - h - k) % 7; m = (a + 11*h + 19*l) // 433
    month = (h + l - 7*m + 90) // 25
    return D.date(y, month, (h + l - 7*m + 33*month + 19) % 32)

FIXED = [(1,1,"Capodanno"), (1,6,"Epifania"), (4,25,"Liberazione"), (5,1,"Festa del Lavoro"),
         (6,2,"Festa della Repubblica"), (6,24,"San Giovanni (Genova)"), (8,15,"Ferragosto"),
         (10,4,"San Francesco"), (11,1,"Ognissanti"), (12,8,"Immacolata"), (12,25,"Natale"), (12,26,"Santo Stefano")]
hol = []
for y in range(2026, 2031):
    hol += [(D.date(y, m, d), n) for m, d, n in FIXED]
    hol += [(easter(y), "Pasqua"), (easter(y) + D.timedelta(1), "Pasquetta")]
hol.sort()
names = sorted({n for _, n in hol})

p = S.Project()
for t in G.NOMI:
    p.stage.costume(G.scena(t), name=t, rotation_center=(240,180))
label = p.sprite("Scheda")
for k, (d, n) in enumerate(hol):
    label.costume(G.card(hol, k), name=f"{n} {d.year}", rotation_center=(240,180))
pen = p.sprite("Cifre", visible=False)
for d in range(10):
    for f in range(G.FRAMES):
        pen.costume(G.digit(d, f), name=f"{d}_{f}", rotation_center=(110,120))
p.use_extension("pen")
def V(name, val=0):
    i = p.variable(name, val); return lambda: [3, [12, name, i], [10, ""]]
def setv(name, x): return S.blk("data_setvariableto", fields={"VARIABLE":[name, p.var(name)[2]]}, VALUE=x() if callable(x) else S.v(x))
def addv(name, x): return S.blk("data_changevariableby", fields={"VARIABLE":[name, p.var(name)[2]]}, VALUE=x() if callable(x) else S.v(x))
def L(name, items):
    i = p.list(name, items)
    return lambda idx: (lambda: S.blk("data_itemoflist", fields={"LIST":[name,i]}, INDEX=I(idx)))
def I(x): return x() if callable(x) else S.v(x)
def two(code, k1, k2):
    return lambda a, b: (lambda: S.blk(code, **{k1: I(a), k2: I(b)}))
add, sub, mul, div = [two(f"operator_{n}", "NUM1", "NUM2") for n in ("add","subtract","multiply","divide")]
lt, gt, eq = [two(f"operator_{n}", "OPERAND1", "OPERAND2") for n in ("lt","gt","equals")]
def mop(f, a): return lambda: S.blk("operator_mathop", fields={"OPERATOR":[f,None]}, NUM=I(a))
def IF(c, *b): return S.blk("control_if", CONDITION=c(), SUBSTACK=S.seq(*b))
def REP(n, *b): return S.blk("control_repeat", TIMES=I(n), SUBSTACK=S.seq(*b))

DAY = L("giorniFeste", [(d - D.date(2000,1,1)).days for d, _ in hol])
TEMA = L("tema", [G.NOMI.index(n)+1 for _, n in hol])
CUM = L("mesi", [0,31,59,90,120,151,181,212,243,273,304,334])
def now(k): return lambda: S.blk("sensing_current", fields={"CURRENTMENU":[k,None]})
year, month, date = now("YEAR"), now("MONTH"), now("DATE")
today = add(add(mul(sub(year, 2000), 365), mop("floor", div(sub(year, 1997), 4))), add(CUM(month), sub(date, 1)))

num, testo, n, oggi, idx, extra, fr = [V(a) for a in ("giorni","testo","n","oggi","indice","extra","fotogramma")]
def size(): return lambda: S.blk("operator_length", STRING=num())
frame = pen.custom_block("disegna", [], warp=True)
pen.script(frame.definition,
    S.blk("pen_clear"),
    setv("oggi", today),
    IF(lambda: S.blk("operator_and", OPERAND1=eq(lambda: S.blk("operator_mod", NUM1=year(), NUM2=S.v(4)), 0)(), OPERAND2=gt(month, 2)()), addv("oggi", 1)),
    setv("indice", 1),
    S.blk("control_repeat_until", CONDITION=I(gt(DAY(idx), sub(oggi, 0.5))), SUBSTACK=S.seq(addv("indice", 1))),
    addv("indice", extra),
    setv("giorni", sub(DAY(idx), oggi)),
    # oscillazione: fotogramma 0..24
    setv("fotogramma", mop("floor", add(12.5, mul(12, mop("sin", mul(lambda: S.blk("sensing_timer"), 80)))))),
    setv("n", 1),
    REP(size(),
        setv("testo", lambda: S.blk("operator_letter_of", LETTER=n(), STRING=num())),
        S.blk("looks_switchcostumeto", COSTUME=add(add(mul(testo, G.FRAMES), fr), 1)()),
        S.blk("motion_gotoxy", X=I(mul(sub(n, div(add(size(), 1), 2)), 122)), Y=S.v(-14)),
        S.blk("pen_stamp"),
        addv("n", 1)))
pen.script(S.when_flag(), setv("extra", 0), S.blk("sensing_resettimer"),
    S.blk("control_forever", SUBSTACK=S.seq(pen.call(frame))))
limit = len(hol) - 25
pen.script(S.when_key("right arrow"), IF(lt(extra, limit), addv("extra", 1)))
pen.script(S.when_key("left arrow"), IF(gt(extra, 0), addv("extra", -1)))
label.script(S.when_flag(), S.blk("control_forever", SUBSTACK=S.seq(
    S.blk("looks_switchcostumeto", COSTUME=idx()))))
def cost(x): return S.blk("looks_switchcostumeto", COSTUME=x)
def forever(*k): return S.blk("control_forever", SUBSTACK=S.seq(*k))
tema = lambda: TEMA(idx)()
p.stage.script(S.when_flag(), forever(S.blk("looks_switchbackdropto", BACKDROP=tema())))
p.build(os.path.join(HERE, "countdown3d.sb3"))
