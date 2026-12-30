import math, re, datetime as D
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
from fontTools.pens.svgPathPen import SVGPathPen
F = TTFont('/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf')
GS, CM, HM, UPM = F.getGlyphSet(), F.getBestCmap(), F['hmtx'], F['head'].unitsPerEm
MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()
GIORNI = "lunedì martedì mercoledì giovedì venerdì sabato domenica".split()
INK, RED, GREY, PAPER = "#1d1b18", "#e8492e", "#7d766a", "#ede7da"
FRAMES = 25

class Flat(BasePen):
    """contorni del glifo -> poligoni"""
    def __init__(s): super().__init__(GS); s.c = []
    def _moveTo(s, p): s.c.append([p])
    def _lineTo(s, p): s.c[-1].append(p)
    def _qCurveToOne(s, a, c):
        p = s.c[-1][-1]
        for i in range(1, 7):
            t = i/6; u = 1-t
            s.c[-1].append(tuple(u*u*p[k] + 2*u*t*a[k] + t*t*c[k] for k in (0, 1)))
    def _curveToOne(s, a, b, c):
        p = s.c[-1][-1]
        for i in range(1, 9):
            t = i/8; u = 1-t
            s.c[-1].append(tuple(u**3*p[k] + 3*u*u*t*a[k] + 3*u*t*t*b[k] + t**3*c[k] for k in (0, 1)))

def svg(body, w=480, h=360):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'

PAL = [('#ff5d8f','#a8234f'), ('#35a7ff','#14609e'), ('#58c945','#287a20'), ('#ff9f1c','#b25a05')]
def rgb(h): return [int(h[i:i+2], 16) for i in (1,3,5)]
def digit(d, frame):
    pen = Flat(); GS[CM[ord(str(d))]].draw(pen)
    xs = [x for c in pen.c for x, _ in c]; ys = [y for c in pen.c for _, y in c]
    k = 160/(max(ys)-min(ys)); mx, my = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
    cont = [[((x-mx)*k, (y-my)*k) for x, y in c] for c in pen.c]
    a = math.radians(-34 + 68*frame/(FRAMES-1)); b = math.radians(-14)
    def rot(x, y, z):
        x, z = x*math.cos(a) - z*math.sin(a), x*math.sin(a) + z*math.cos(a)
        y, z = y*math.cos(b) - z*math.sin(b), y*math.sin(b) + z*math.cos(b)
        return x, y, z
    def proj(p):
        s = 900/(900+p[2]); return f"{110+p[0]*s:.1f},{120-p[1]*s:.1f}"
    T = 36  # mezzo spessore
    faces = []
    for c in cont:
        for p, q in zip(c, c[1:] + c[:1]):
            dx, dy = q[0]-p[0], q[1]-p[1]; L = math.hypot(dx, dy)
            if L < .01: continue
            n = rot(-dy/L, dx/L, 0)  # TrueType: contorni orari
            pts = [rot(*p, -T), rot(*q, -T), rot(*q, T), rot(*p, T)]
            m = [sum(v[i] for v in pts)/4 for i in range(3)]
            if -n[0]*m[0] - n[1]*m[1] + n[2]*(-900-m[2]) <= 0: continue
            light = max(0, min(1, .45 - .55*n[0] + .5*n[1]))
            col = "#%02x%02x%02x" % tuple(int(u + (v-u)*light) for u, v in zip((96, 44, 10), (206, 122, 22)))
            faces.append((m[2], f'<path d="M{" ".join(map(proj, pts))}Z" fill="{col}" stroke="{col}" stroke-width="7" stroke-linejoin="round"/>'))
    faces.sort(reverse=True)
    front = "".join("M" + " ".join(proj(rot(*p, -T)) for p in c) + "Z" for c in cont)
    return svg("".join(f for _, f in faces)
               + f'<path d="{front}" fill="#ffc832" stroke="#ffe9a0" stroke-width="2" stroke-linejoin="round"/>', 220, 240)

def text(s, x, y, size, fill=INK, right=False, track=0):
    k = size/UPM
    adv = [HM[CM[ord(c)]][0]*k + track for c in s]
    if right: x -= sum(adv) - track
    out = []
    for c, w in zip(s, adv):
        pen = SVGPathPen(GS, lambda v: f"{v:.0f}"); GS[CM[ord(c)]].draw(pen)
        if pen.getCommands():
            out.append(f'<path transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})" d="{pen.getCommands()}"/>')
        x += w
    return f'<g fill="{fill}">{"".join(out)}</g>'

import random
def C(x,y,r,f,extra=""): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{f}" {extra}/>'
def P(d,f,extra=""): return f'<path d="{d}" fill="{f}" {extra}/>'
def R(x,y,w,h,f): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{f}"/>'
def L(d,c,w,extra=""): return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" {extra}/>'

# nome: (cielo, piano lontano, primo piano, scena)
TEMI = {
 "Capodanno": ("#161a4a","#2b2f6e","#0b0d28","fuochi"),
 "Epifania": ("#24245c","#3d3a7a","#12122f","befana"),
 "Pasqua": ("#e07a6a","#8a4f7d","#2e2346","campanile"),
 "Pasquetta": ("#2a8fa8","#2f7a58","#153c34","aquilone"),
 "Liberazione": ("#3b7fb5","#4d8a4a","#1f3d29","papaveri"),
 "Festa del Lavoro": ("#d9774a","#7d4a5a","#2a2136","cantiere"),
 "Festa della Repubblica": ("#2463a8","#2d4a7a","#132443","frecce"),
 "San Giovanni (Genova)": ("#2b2560","#a0476a","#141236","falo"),
 "Ferragosto": ("#c9546a","#2a5d86","#152c45","mare"),
 "San Francesco": ("#c98a4a","#7a6a34","#2f321c","bosco"),
 "Ognissanti": ("#5a3a66","#7a4040","#251a2e","autunno"),
 "Immacolata": ("#2b5590","#8fb0d8","#1a2e52","monti"),
 "Natale": ("#14305c","#2f5585","#0a1a34","pini"),
 "Santo Stefano": ("#4a6fa5","#b9cfe8","#22365c","sci"),
}
NOMI = list(TEMI)

def scena(n):
    sky, far, near, k = TEMI[n]
    r = random.Random(NOMI.index(n)); ri = r.randint
    b = R(0,0,480,360,sky)
    notte = k in ("fuochi","befana","falo","pini","autunno")
    if notte:
        b += "".join(C(ri(0,480), ri(0,200), r.choice((.8,1,1.4)), "#fff", 'opacity=".7"') for _ in range(60))
    hills = P("M0 232Q90 196 190 228T380 214T480 222V360H0Z", far)
    if k == "fuochi":
        for x,y,c,q in ((75,85,"#ff6b8a",46),(405,70,"#6fd6ff",40),(390,185,"#ffd45a",28),(95,190,"#8dffb0",22)):
            for i in range(18):
                ca, sa = math.cos(i*.349), math.sin(i*.349)
                b += L(f"M{x+q*.45*ca:.0f} {y+q*.45*sa:.0f}L{x+q*ca:.0f} {y+q*sa:.0f}", c, 2) + C(round(x+q*1.2*ca), round(y+q*1.2*sa), 1.5, c)
    if k in ("fuochi","befana","cantiere"):
        x = 0
        while x < 480:
            w, h = ri(28,52), ri(20,66)
            tetto = f"L{x+w/2} {262-h-16}" if k == "befana" else ""
            b += P(f"M{x} 360V{262-h}{tetto}L{x+w} {262-h}V360Z", far)
            b += "".join(R(x+7+i*12, 270-h+j*14, 4, 6, "#ffd45a") for i in range((w-8)//12) for j in range(h//16) if r.random() < .25)
            x += w+1
        if k == "befana":
            b += C(390,90,40,"#f6e7b0")
            b += L("M345 112L440 82", near, 4) + P("M345 112L315 108L320 130Z", near) + P("M378 100Q385 70 402 68L414 92Z", near) + C(408,66,9,near) + P("M392 64L430 58L412 34Z", near)
        if k == "cantiere":
            b += C(100,120,34,"#ffd98a") + L("M400 250V70M350 70H465M400 45L350 70M400 45L465 70M365 70V120", near, 5) + R(352,120,26,18,near)
    else:
        if k in ("mare","falo"):
            b += C(120 if k == "mare" else 380, 205 if k == "mare" else 70, 52 if k == "mare" else 20, "#ffc46b" if k == "mare" else "#f6e7b0") + R(0,222,480,138,far)
            b += "".join(L(f"M{ri(0,440)} {ri(230,268)}h{ri(12,40)}", "#fff", 2, 'opacity=".25"') for _ in range(30))
        elif k in ("monti","sci","pini"):
            b += P("M0 250L80 130L130 190L210 110L300 215L380 140L480 230V360H0Z", far)
            b += "".join(P(f"M{x-22} {y+27}L{x} {y}L{x+22} {y+24}L{x+8} {y+20}L{x} {y+30}L{x-9} {y+19}Z", "#eef5ff") for x,y in ((80,130),(210,110),(380,140)))
        else:
            b += hills
    if k == "campanile":
        b += C(240,235,70,"#ffc97a",'opacity=".8"') + hills + R(392,140,30,100,near) + P("M387 142L407 100L427 142Z", near) + R(401,155,12,18,"#ffc97a") + L("M407 100V84M400 90h14", near, 3)
    if k == "aquilone":
        b += P("M90 55L120 95L90 140L60 95Z","#ff8a5a") + L("M90 55V140M60 95H120", near, 2) + L("M90 140Q120 180 95 215T130 262", "#fff", 1.5)
    if k == "frecce":
        for dy,c in ((0,"#2fbf6b"),(17,"#ffffff"),(34,"#ff5252")):
            b += L(f"M-10 {190+dy}Q200 {90+dy} 420 {45+dy}", c, 11) + P(f"M420 {39+dy}L446 {42+dy}L420 {52+dy}Z", near)
    if k == "falo":
        b += P("M400 240L407 130H425L432 240Z","#e8d8c0") + R(404,116,24,14,near) + R(410,119,12,9,"#ffd45a") + P("M428 123L480 105V141Z","#ffd45a",'opacity=".2"')
    if k == "mare":
        b += L("M425 290Q410 210 425 150", near, 9) + "".join(L(f"M425 150q{dx} {dy} {dx*2} {dy+24}", near, 7) for dx,dy in ((-32,-26),(30,-28),(-36,0),(34,-2),(-4,-32)))
    if k in ("bosco","autunno"):
        for x,y in ((35,190),(95,215),(395,200),(445,175)):
            b += L(f"M{x} 265V{y}M{x} {y+35}l-18 -22M{x} {y+20}l16 -24", near, 6)
            if k == "bosco": b += C(x,y-8,26,near)
        if k == "bosco": b += "".join(L(f"M{x} {y}q8 -8 14 0q6 -8 14 0", near, 2.5) for x,y in ((100,70),(140,95),(360,60),(395,90)))
        else: b += C(390,75,30,"#f2c98a") + "".join(P(f"M{x} {y}q9 -7 12 3q-9 7 -12 -3Z","#e8843a") for x,y in ((ri(0,470),ri(60,250)) for _ in range(22)))
    front = P("M0 268Q130 246 250 266T480 258V360H0Z", near)
    if k in ("pini","monti","sci"):
        for x in (20,52,88,400,436,468):
            h = ri(45,80)
            b += P(f"M{x} {268-h}L{x+13} {268-h*.6}H{x+7}L{x+20} {268-h*.25}H{x+12}L{x+24} 272H{x-24}L{x-12} {268-h*.25}H{x-20}L{x-7} {268-h*.6}H{x-13}Z", near)
    b += front
    if k == "sci":
        b += C(118,208,8,near) + L("M116 218L108 234L122 244L116 256M110 228L132 232L142 250", near, 6) + L("M92 254L140 266", near, 4)
    if k == "papaveri":
        for _ in range(34):
            x = r.choice((ri(5,130), ri(350,475))); y = ri(240,280)
            b += L(f"M{x} {y}v18", near, 2) + C(x,y,ri(4,7),"#e8473c") + C(x,y,1.8,near)
    if k == "falo":
        b += L("M70 272l52 -14M70 258l52 14", "#6b4030", 7) + P("M96 196Q128 232 114 254Q96 270 79 254Q68 232 87 218Q88 232 96 232Q86 214 96 196Z","#ff8a2a") + P("M97 228q14 16 6 27q-9 9 -17 0q-6 -11 11 -27Z","#ffd45a")
    if k in ("pini","befana","sci"):
        b += "".join(C(ri(0,480), ri(0,270), r.choice((1.2,1.8,2.4)), "#fff", 'opacity=".75"') for _ in range(70))
    return svg(b)

def card(hol, i):
    d, n = hol[i]
    x, m = hol[min(i+1, len(hol)-1)]
    nome = n.replace(" (Genova)", "")
    size = min(27, 290*UPM/sum(HM[CM[ord(c)]][0] for c in nome))
    return svg(text("GIORNI MANCANTI", 22, 30, 11, "#fff", track=2.5)
        + text(nome, 22, 317, size, "#fff")
        + text(f"{GIORNI[d.weekday()]} {d.day} {MESI[d.month-1]} {d.year}", 23, 340, 12, "#ffc832")
        + text("POI", 458, 317, 9, "#fff", True, 2)
        + text(f"{m.replace(' (Genova)','')}, {x.day} {MESI[x.month-1][:3]}", 458, 340, 12, "#fff", True))
