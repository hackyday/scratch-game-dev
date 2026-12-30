import os,sys,io,math,wave,random
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','scripts'))
import numpy as np, sb3_builder as S
from PIL import Image,ImageDraw,ImageFont,ImageFilter
random.seed(7); R=np.random.default_rng(7); W,H=480,360
MAP=["#########","#S..#..P#","###.#.#.#","#P....#.#","#.###...#","#.#P..#.#","#...#...#","###...#P#","#########"]
DIR=[(0,-1),(1,0),(0,1),(-1,0)]
cells=[(x,y) for y,r in enumerate(MAP) for x,c in enumerate(r) if c!='#']
idx={c:i+1 for i,c in enumerate(cells)}
start=idx[(1,1)]; pages=[idx[c] for c in cells if MAP[c[1]][c[0]]=='P']
def png(im,n=64):
    b=io.BytesIO(); im.quantize(n).save(b,'PNG',optimize=True); return b.getvalue()
def font(s,b=''): return ImageFont.truetype(f'/usr/share/fonts/truetype/dejavu/DejaVuSerif{b}.ttf',s)
def noise(sz,s):
    return np.array(Image.fromarray((R.random((s,s))*255).astype(np.uint8)).resize((sz,sz),3),float)/255
def grime(base):
    n=noise(256,8)*.5+noise(256,32)*.3+noise(256,128)*.2
    return np.clip(np.array(base,float)*(.35+1.2*n)[...,None],0,255)
def wall(kind):
    a=grime((120,112,92)); a[170:]*=.55; a[166:172]*=.3
    im=Image.fromarray(a.astype(np.uint8)); d=ImageDraw.Draw(im); red=(105,8,8)
    if kind==1:
        for t,y in (("NON DORMIRE",60),("LEI CONTA",105)):
            d.text((22,y),t,font=font(30,'-Bold'),fill=red)
            for i in range(7): x=random.randint(30,220); d.line((x,y+30,x,y+random.randint(40,90)),fill=red,width=2)
    if kind==2:
        for i in range(32):
            x=20+(i%8)*28; y=40+(i//8)*34
            for k in range(4): d.line((x+k*5,y,x+k*5-2,y+22),fill=(35,28,22),width=2)
            d.line((x-3,y+16,x+19,y+5),fill=red,width=2)
    if kind==3:
        for cx,cy in ((70,100),(175,135),(130,70)):
            d.ellipse((cx-15,cy-10,cx+15,cy+22),fill=red)
            for i in range(5): x=cx-18+i*9; d.line((x,cy-35+abs(i-2)*6,x*.3+cx*.7,cy),fill=red,width=6)
    if kind==4:
        d.rectangle((58,30,198,255),fill=(48,28,18),outline=(15,8,4),width=6)
        for y in (48,140): d.rectangle((76,y,180,y+75),outline=(22,12,6),width=4)
        d.ellipse((172,140,188,156),fill=(150,120,60)); d.text((100,8),"USCITA",font=font(16,'-Bold'),fill=(190,180,150))
    return np.array(im,float)
tex=[wall(k) for k in range(5)]
floor=grime((70,55,42)); floor[::64]*=.3; floor[:,::32]*=.5
ceil=grime((60,58,52)); ceil[:,::128]*=.4
FOV=.66
yy,xx=np.mgrid[0:H,0:W]
spot=np.clip(1.25-np.hypot((xx-240)/270,(yy-190)/230),.06,1)
def deco(x,y,face):
    if (x,y,face)==(1,0,2): return 4   # porta: parete nord della partenza
    h=(x*7+y*13+face*5)%11
    return h if h in(1,2,3) else 0
def render(cx,cy,d):
    dx,dy=DIR[d]; px,py=-dy*FOV,dx*FOV; ox,oy=cx+.5,cy+.5
    img=np.zeros((H,W,3))
    for col in range(W):
        c=2*col/W-1; rx,ry=dx+px*c,dy+py*c
        mx,my=cx,cy; ax=abs(1/rx) if rx else 1e9; ay=abs(1/ry) if ry else 1e9
        sx,sy=(1 if rx>0 else -1),(1 if ry>0 else -1)
        tx=((mx+1-ox) if rx>0 else (ox-mx))*ax; ty=((my+1-oy) if ry>0 else (oy-my))*ay
        while MAP[my][mx]!='#':
            if tx<ty: t,tx,mx,face=tx,tx+ax,mx+sx,(3 if sx>0 else 1)
            else: t,ty,my,face=ty,ty+ay,my+sy,(0 if sy>0 else 2)
        hit=(oy+t*ry) if face in(1,3) else (ox+t*rx); u=hit%1
        if face in(0,1): u=1-u
        lh=H/max(t,.05); top=(H-lh)/2
        y0,y1=max(0,int(top)),min(H,int(top+lh)+1)
        v=np.clip(((np.arange(y0,y1)-top)/lh*256).astype(int),0,255)
        img[y0:y1,col]=tex[deco(mx,my,face)][v,int(u*255)]*(.8 if face%2 else 1)/(1+.28*t*t)
        for a,b,T in ((y1,H,floor),(0,y0,ceil)):
            if b>a:
                rows=np.arange(a,b); rd=(H/2)/np.maximum(abs(rows-H/2),1)
                fx=((ox+rd*rx)*256).astype(int)%256; fy=((oy+rd*ry)*256).astype(int)%256
                img[a:b,col]=T[fy,fx]/(1+.28*rd*rd)[:,None]
    img=img*spot[...,None]*1.5*np.array([1,.94,.8])+R.normal(0,2,(H,W,1))
    return Image.fromarray(np.clip(img,0,255).astype(np.uint8))

def card(text,col=(200,190,170),bg=(8,6,6),size=18):
    im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
    d.multiline_text((240,180),text,font=font(size),fill=col,anchor='mm',align='center',spacing=10); return png(im,32)
def face():
    im=Image.new('RGB',(W,H),(4,0,0)); d=ImageDraw.Draw(im)
    d.ellipse((110,-10,370,390),fill=(196,190,178))
    for x in (182,298):
        d.ellipse((x-44,95,x+44,185),fill=(5,0,0)); d.ellipse((x-4,138,x+4,146),fill=(255,255,230))
        d.line((x,180,x+random.randint(-12,12),300),fill=(60,0,0),width=6)
    d.ellipse((188,215,292,385),fill=(12,0,0))
    for x in range(196,286,12): d.polygon((x,232,x+10,232,x+5,256),fill=(180,170,140))
    for i in range(70):
        x,y=random.randint(0,480),0; pts=[(x,y)]
        for k in range(6): x+=random.randint(-18,18); y+=random.randint(5,35); pts.append((x,y))
        d.line(pts,fill=(10,8,8),width=2)
    return png(im.filter(ImageFilter.GaussianBlur(1.2)))
def figure():
    im=Image.new('RGBA',(200,340)); d=ImageDraw.Draw(im); k=(14,11,12,255)
    d.polygon((78,85,122,85,150,320,50,320),fill=k)
    for s in(-1,1):
        d.line((100+s*20,100,100+s*55,190,100+s*48,285),fill=k,width=9)
        for f in(-8,0,8): d.line((100+s*48,283,100+s*48+f,320),fill=(150,145,135,255),width=2)
    d.ellipse((66,18,134,104),fill=(185,180,170,255))
    for x in(84,116): d.ellipse((x-10,50,x+10,72),fill=(0,0,0,255))
    d.ellipse((92,78,108,100),fill=(0,0,0,255))
    for x in list(range(62,82,3))+list(range(120,140,3)): d.line((100,14,x,random.randint(100,190)),fill=k,width=4)
    b=io.BytesIO(); im.save(b,'PNG'); return b.getvalue()
def paper():
    im=Image.new('RGBA',(60,40)); d=ImageDraw.Draw(im)
    d.polygon((8,12,42,5,54,28,16,36),fill=(225,215,185,255))
    for y in(15,21,27): d.line((18,y+3,42,y-2),fill=(70,50,40,255))
    b=io.BytesIO(); im.save(b,'PNG'); return b.getvalue()
def wav(a,sr=11025):
    b=io.BytesIO()
    with wave.open(b,'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((np.clip(a,-1,1)*32000).astype('<i2').tobytes())
    return b.getvalue()
def t(s): return np.arange(int(11025*s))/11025
def drone():
    x=t(8); return wav((np.sin(2*np.pi*55*x)+np.sin(2*np.pi*58*x)+.4*np.sin(2*np.pi*164*x)*np.sin(2*np.pi*.25*x))*.14+np.convolve(R.normal(0,1,len(x)),np.ones(40)/40,'same')*.25,11025)
def beat():
    x=t(.5); h=lambda o:np.sin(2*np.pi*52*x)*np.exp(-((x-o)*18)**2); return wav(h(.08)+.7*h(.28))
def scream():
    x=t(1.4); f=900+500*np.sin(2*np.pi*11*x)+300*x
    return wav((np.sign(np.sin(2*np.pi*np.cumsum(f)/11025))*.6+R.normal(0,.5,len(x)))*np.exp(-x*.8))
def step():
    x=t(.25); return wav(R.normal(0,.5,len(x))*np.exp(-x*22))
def whisper():
    x=t(1.8); return wav(np.diff(R.normal(0,.5,len(x)+1))*np.maximum(0,np.sin(2*np.pi*2.7*x))**2*.7)

p=S.Project(); st=p.stage
for i,c in enumerate(cells):
    for d in range(4): st.costume(png(render(*c,d)),name=f"v{i*4+d+1}",rotation_center=(240,180))
screens={
"titolo":card("LA CONTA\n\nIstituto Santa Veglia, 1974\n\npremi SPAZIO",(170,20,20),size=26),
"intro1":card("Ogni notte suor Agata contava i bambini.\nDodici letti. Dodici bambini.\n\nLa notte del 3 novembre ne contò tredici.\n\n[SPAZIO]"),
"intro2":card("L'istituto chiuse. Nessun bambino fu mai ritrovato.\n\nStanotte sei entrato a cercare la verità.\nLa porta si è chiusa alle tue spalle.\n\n[SPAZIO]",size=16),
"comandi":card("FRECCIA SU  avanza\nSINISTRA / DESTRA  ruota\nTIENI SPAZIO  spegni la torcia\n\nAl buio non ti vede.\n\nTrova le 4 pagine, poi torna alla porta.\n\n[SPAZIO]"),
"buio":card(""),
"porta":card("Da qualche parte, una serratura scatta.\n\n«Riaccompagnami alla porta.»",(150,20,20)),
"morte":card("TREDICI.\n\nOra sei nel conto.\n\nBandiera verde per riprovare",(160,10,10),size=24),
"fine":card("La porta si apre. Aria fredda. Sei fuori.\n\nDietro di te, la voce di suor Agata:\n\n«Uno... due.»\n\nSei uscito da solo.\nVero?",size=19),
}
notes=["DIARIO DI SUOR AGATA\n\n«Il tredicesimo non ha un letto.\nSi infila in quello degli altri.\nAl mattino, uno di loro\nnon ricorda il proprio nome.»",
"«Ho provato a capire quale fosse.\nHanno tutti la stessa faccia, adesso.\nSorridono quando spengo la lampada.\nAl buio però non mi trova.»",
"«Stanotte ne ho contati sette.\nPoi quattro. Poi uno.\nQuello rimasto è diventato alto.\nMi chiama mamma.»",
"«Non può uscire da sola.\nLe serve qualcuno che apra la porta\ne che creda di essere solo.\nSe leggi questo: CONTATEVI.»"]
for n,a in screens.items(): st.costume(a,name=n,rotation_center=(240,180))
for i,n in enumerate(notes): st.costume(card(n+"\n\n[SPAZIO]",(50,30,20),(196,182,148),17),name=f"nota{i+1}",rotation_center=(240,180))
for n,a in (("drone",drone()),("battito",beat()),("passo",step()),("sussurro",whisper())): st.sound(a,name=n)

nav=[idx.get((x+dx,y+dy),0) for x,y in cells for dx,dy in DIR]
p.list("nav",nav); p.list("cx",[c[0] for c in cells]); p.list("cy",[c[1] for c in cells]); p.list("foglio",[pages.index(i+1)+1 if i+1 in pages else 0 for i in range(len(cells))]); p.list("presa",[0]*4)
B=S.blk; V=p.var; n=S.v
def L(x): return p.listref(x)[1:]
def setv(a,val): return B("data_setvariableto",fields={"VARIABLE":V(a)[1:]},VALUE=val)
def chg(a,val): return B("data_changevariableby",fields={"VARIABLE":V(a)[1:]},VALUE=val)
def item(l,i): return B("data_itemoflist",fields={"LIST":L(l)},INDEX=i)
def put(l,i,val): return B("data_replaceitemoflist",fields={"LIST":L(l)},INDEX=i,ITEM=val)
def add(a,b): return B("operator_add",NUM1=a,NUM2=b)
def sub(a,b): return B("operator_subtract",NUM1=a,NUM2=b)
def mul(a,b): return B("operator_multiply",NUM1=a,NUM2=b)
def mod(a,b): return B("operator_mod",NUM1=a,NUM2=b)
def ab(a): return B("operator_mathop",fields={"OPERATOR":["abs",None]},NUM=a)
def AND(a,b): return B("operator_and",OPERAND1=a,OPERAND2=b)
def OR(a,b): return B("operator_or",OPERAND1=a,OPERAND2=b)
def NOT(a): return B("operator_not",OPERAND=a)
def IF(c,*b): return B("control_if",CONDITION=c,SUBSTACK=S.seq(*b))
def forever(*b): return B("control_forever",SUBSTACK=S.seq(*b))
def wait(s): return B("control_wait",DURATION=S.v(s) if not isinstance(s,(S.Block,list)) else s)
def until(c): return B("control_wait_until",CONDITION=c)
def bg(name): return B("looks_switchbackdropto",BACKDROP=S.menu("looks_backdrops",{"BACKDROP":name}))
def bgv(x): return B("looks_switchbackdropto",BACKDROP=x)
K=S.key_pressed; EQ=S.equals; GT=S.gt; LT=S.lt
def view(): return add(mul(sub(V("pos"),n(1)),n(4)),add(V("dir"),n(1)))
def nxt(c): return item("nav",add(mul(sub(c,n(1)),n(4)),add(V("dir"),n(1))))
def dist(c): return add(ab(sub(item("cx",c),item("cx",V("pos")))),ab(sub(item("cy",c),item("cy",V("pos")))))
def press(k): return [until(NOT(K(k))),]
def show(): return bgv(view())
playing=lambda:EQ(V("stato"),n(1))
MS=max(cells,key=lambda c:abs(c[0]-1)+abs(c[1]-1)); ms=idx[MS]

intro=[]
for s_ in ("titolo","intro1","intro2","comandi"): intro+=[bg(s_),until(K("space")),until(NOT(K("space")))]
st.script(S.when_flag(),setv("stato",n(0)),setv("pos",n(start)),setv("dir",n(1)),setv("mostro",n(ms)),setv("pagine",n(0)),
  *[put("presa",n(i),n(0)) for i in range(1,5)],*intro,setv("stato",n(1)),show(),
  forever(IF(playing(),
    IF(K("space"),bg("buio"),setv("stato",n(5)),until(NOT(K("space"))),setv("stato",n(1)),show()),
    IF(K("left arrow"),setv("dir",mod(add(V("dir"),n(3)),n(4))),show(),*press("left arrow")),
    IF(K("right arrow"),setv("dir",mod(add(V("dir"),n(1)),n(4))),show(),*press("right arrow")),
    IF(K("up arrow"),
      IF(AND(AND(EQ(V("pos"),n(start)),EQ(V("dir"),n(0))),EQ(V("pagine"),n(4))),setv("stato",n(4)),bg("fine"),S.stop("other scripts in sprite")),
      IF(AND(playing(),GT(nxt(V("pos")),n(0))),setv("pos",nxt(V("pos"))),S.play_sound("passo"),show(),
        IF(GT(item("foglio",V("pos")),n(0)),IF(EQ(item("presa",item("foglio",V("pos"))),n(0)),
          put("presa",item("foglio",V("pos")),n(1)),chg("pagine",n(1)),setv("stato",n(2)),
          bgv(B("operator_join",STRING1=S.s("nota"),STRING2=item("foglio",V("pos")))),S.play_sound("sussurro"),
          until(K("space")),until(NOT(K("space"))),IF(EQ(V("pagine"),n(4)),bg("porta"),S.play_sound("sussurro"),wait(3.5)),setv("stato",n(1)),show()))),
      *press("up arrow")))))
# il mostro: insegue se la torcia è accesa, vaga se è spenta
st.script(S.when_flag(),forever(until(OR(playing(),EQ(V("stato"),n(5)))),wait(sub(n(1.6),mul(V("pagine"),n(0.22)))),
  IF(OR(playing(),EQ(V("stato"),n(5))),
    setv("try",item("nav",add(mul(sub(V("mostro"),n(1)),n(4)),S.random(1,4)))),
    IF(GT(V("try"),n(0)),IF(OR(OR(EQ(V("stato"),n(5)),LT(dist(V("try")),dist(V("mostro")))),EQ(S.random(1,4),n(1))),setv("mostro",V("try")))),
    IF(AND(playing(),AND(EQ(V("mostro"),V("pos")),GT(V("pagine"),n(0)))),setv("stato",n(3))))))
st.script(S.when_flag(),forever(S.play_sound("drone"),wait(7.9)))
st.script(S.when_flag(),forever(IF(OR(playing(),EQ(V("stato"),n(5))),S.play_sound("battito")),wait(add(n(0.5),mul(dist(V("mostro")),n(0.18))))))

m=p.sprite("Mostro",visible=False); m.costume(figure(),name="lei",rotation_center=(100,170))
def seen(size,y,cell): return IF(EQ(V("mostro"),cell),B("looks_setsizeto",SIZE=n(size)),B("motion_gotoxy",X=S.random(-4,4),Y=n(y)),setv("vis",n(1)))
a1=lambda:nxt(V("pos")); a2=lambda:nxt(a1()); a3=lambda:nxt(a2())
m.script(S.when_flag(),B("looks_hide"),forever(setv("vis",n(0)),
  IF(playing(),IF(GT(a1(),n(0)),seen(90,-15,a1()),IF(GT(a2(),n(0)),seen(50,-5,a2()),IF(GT(a3(),n(0)),seen(30,0,a3()))))),
  B("control_if_else",CONDITION=EQ(V("vis"),n(1)),SUBSTACK=S.seq(B("looks_show"),S.set_effect("BRIGHTNESS",S.random(-35,0))),SUBSTACK2=S.seq(B("looks_hide")))))
f=p.sprite("Pagina",y=-110,visible=False); f.costume(paper(),name="pagina",rotation_center=(30,20))
f.script(S.when_flag(),B("looks_hide"),forever(setv("pf",n(0)),
  IF(AND(playing(),GT(a1(),n(0))),IF(GT(item("foglio",a1()),n(0)),IF(EQ(item("presa",item("foglio",a1())),n(0)),setv("pf",n(1))))),
  B("control_if_else",CONDITION=EQ(V("pf"),n(1)),SUBSTACK=S.seq(B("looks_show")),SUBSTACK2=S.seq(B("looks_hide")))))
j=p.sprite("Urlo",visible=False); j.costume(face(),name="faccia",rotation_center=(240,180)); j.sound(scream(),name="urlo")
j.script(S.when_flag(),B("looks_hide"),until(EQ(V("stato"),n(3))),B("looks_gotofrontback",fields={"FRONT_BACK":["front",None]}),B("looks_show"),S.play_sound("urlo"),
  B("control_repeat",TIMES=n(30),SUBSTACK=S.seq(B("looks_setsizeto",SIZE=S.random(100,150)),B("motion_gotoxy",X=S.random(-25,25),Y=S.random(-20,20)),wait(0.03))),
  B("looks_hide"),bg("morte"))
def chalk(k):
    m=Image.new('L',(140,60)); d=ImageDraw.Draw(m)
    d.text((6,2),f"pagine {k}/4",font=font(18),fill=235)
    for i in range(k):
        x=16+i*16
        for o in (0,2): d.line((x+o+random.randint(-2,2),29,x+o+random.randint(-4,2),53),fill=210,width=2)
    a=np.array(m.filter(ImageFilter.GaussianBlur(.4)),float)*np.clip(R.random((60,140))*1.6,0,1)
    im=Image.new('RGBA',(140,60),(232,232,222,0)); im.putalpha(Image.fromarray(a.astype(np.uint8)))
    b=io.BytesIO(); im.save(b,'PNG'); return b.getvalue()
g=p.sprite("Gesso",x=-165,y=145,visible=False)
for k in range(5): g.costume(chalk(k),name=f"g{k}",rotation_center=(70,30))
g.script(S.when_flag(),B("looks_hide"),forever(
  B("looks_switchcostumeto",COSTUME=add(V("pagine"),n(1))),
  B("control_if_else",CONDITION=playing(),SUBSTACK=S.seq(B("looks_show")),SUBSTACK2=S.seq(B("looks_hide")))))
p.build(os.path.join(os.path.dirname(os.path.abspath(__file__)),'la_conta.sb3')); print(len(cells),pages)
