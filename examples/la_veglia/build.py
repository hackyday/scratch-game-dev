import sys,io,wave,numpy as np,textwrap
import os
sys.path.insert(0,os.environ.get('SB3_SCRIPTS',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','scripts')))
import sb3_builder as S
from PIL import Image,ImageDraw,ImageFont
from scipy.signal import butter,lfilter

# ---------- suoni
R=22050;rng=np.random.default_rng(7)
def T(d): return np.arange(int(R*d))/R
def nz(d): return rng.uniform(-1,1,int(R*d))
def band(x,lo,hi): b,a=butter(2,[lo/(R/2),hi/(R/2)],'band');return lfilter(b,a,x)
def wav(x,vol=.8):
    x=x/max(1e-6,np.abs(x).max())*vol;b=io.BytesIO()
    with wave.open(b,'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(R);w.writeframes((x*32767).astype('<i2').tobytes())
    return b.getvalue()
def put(base,x,at): i=int(at*R);n=min(len(x),len(base)-i);base[i:i+n]+=x[:n]
def thump(f=70,d=.3): t=T(d);return np.sin(2*np.pi*f*t)*np.exp(-t*16)+band(nz(d),80,500)*np.exp(-t*30)
def drone():
    t=T(12);x=sum(np.sin(2*np.pi*f*t)*a for f,a in ((55,1),(55.5,.8),(82.5,.3),(116.75,.12)))
    x+=band(nz(12),200,600)*(.5+.5*np.sin(2*np.pi*t/6))*1.2
    x*=np.minimum(1,np.minimum(t,12-t)*3);return wav(x,.35)
def knock():
    x=np.zeros(int(R*1.2))
    for at in (0,.3,.62): put(x,thump(110,.3),at)
    return wav(x,.9)
def creak(d=1.1):
    t=T(d);ph=np.cumsum(38+25*np.sin(3*t)+rng.normal(0,6,len(t)))/R
    return wav(band((ph%1-.5),300,2500)*np.sin(np.pi*t/d),.6)
def cloth_s(): t=T(.7);return wav(band(nz(.7),900,4000)*np.sin(np.pi*t/.7)**2*(.6+.4*np.sin(40*t)),.6)
def match(): t=T(.8);return wav(band(nz(.8),2000,8000)*np.exp(-t*5)+band(nz(.8),300,900)*np.exp(-t*2)*.4,.6)
def bell():
    t=T(3);return wav(sum(np.sin(2*np.pi*f*t)*a*np.exp(-t*k) for f,a,k in ((196,1,1),(392.5,.6,1.5),(587,.4,2),(831,.25,3))),.7)
def whisper():
    d=3.5;x=np.zeros(int(R*d));at=.05
    while at<d-.3:
        l=rng.uniform(.07,.22);f=rng.uniform(900,3000);t=T(l)
        put(x,band(nz(l),f,f*1.8)*np.sin(np.pi*t/l),at);at+=l+rng.uniform(.01,.12)
    return wav(x,.75)
def heart():
    x=np.zeros(int(R*.9));put(x,thump(52),0);put(x,thump(46)*.7,.22);return wav(x,.9)
def breath():
    t=T(5);return wav(band(nz(5),250,1200)*np.sin(np.pi*t/1.7)**2,.5)
def scream():
    t=T(1.6);x=0
    for f in (430,611,877,1290):
        ph=np.cumsum(f*(1+.08*np.sin(2*np.pi*31*t)+.35*t*np.exp(-t))+rng.normal(0,f*.05,len(t)))/R
        x=x+(ph%1-.5)
    x=np.tanh((x+band(nz(1.6),1000,7000)*2.5)*3)*np.minimum(1,(1.6-t)*3)
    return wav(x,1.0)

# ---------- immagini di testo
FD='/usr/share/fonts/truetype/dejavu/'
def F(n,s): return ImageFont.truetype(FD+n,s)
def png(im):
    b=io.BytesIO();im.save(b,'PNG',optimize=True);return b.getvalue()
def canvas(a=0): return Image.new('RGBA',(960,720),(0,0,0,a))
def page(title,body,foot='clicca per continuare',a=225,col=(214,204,180),tc=(170,30,25)):
    im=canvas(a);d=ImageDraw.Draw(im)
    lines=[]
    for par in body.split('\n'): lines+=textwrap.wrap(par,52) or ['']
    h=90+len(lines)*38;y=max(40,(690-h)//2)
    d.text((480,y),title,font=F('DejaVuSerif-Bold.ttf',46),fill=tc,anchor='mm');y+=75
    for l in lines: d.text((480,y),l,font=F('DejaVuSerif.ttf',27),fill=col,anchor='mm');y+=38
    d.text((480,690),foot,font=F('DejaVuSerif.ttf',20),fill=(130,120,110),anchor='mm')
    return png(im)
def label(text,xy,size=30,col=(225,215,190),anchor='mm'):
    im=canvas();d=ImageDraw.Draw(im)
    d.text(xy,text,font=F('DejaVuSerif-Bold.ttf',size),fill=col,anchor=anchor,stroke_width=3,stroke_fill=(0,0,0))
    return png(im)

PAGES={
'titolo':page('LA VEGLIA','\nCasa Ferrando. Dicembre.\n\nFinché qualcuno la guarda,\nresta dov’è.','clicca per cominciare  •  usa le cuffie  •  contiene lampi e urla',a=150),
'lettera':page('La lettera','Gentile custode,\nmia figlia Adele è mancata. Da noi il morto si veglia fino all’alba, con gli specchi coperti e la porta chiusa. Lei non deve fare nulla: solo guardarla. La paga è sul tavolo. Non esca prima delle sei.\n\nMarta Ferrando'),
'regole':page('Le regole della veglia','1. Guardala. Quando ti giri, lei si muove.\n2. Se bussano, chiudi la porta.\n3. Se il telo scivola, copri lo specchio.\n4. La candela non deve spegnersi (clicca la candela davanti alla bara).\n5. Se sussurra: tieni premuto il mouse e NON muoverlo finché tace.\n\nFrecce ← → (o A D, o i tasti in basso) per voltarti.'),
'p1':page('Ore 01:00','Un biglietto sotto la sedia, scritto a matita:\n\n«Sono il terzo custode. Se la senti vicino all’orecchio, chiudi gli occhi. Non ti muovere. Lei cerca chi la vede.»'),
'p2':page('Ore 02:00','Ritaglio di giornale, 1961:\n\n«Bambina annega nel lavatoio di famiglia. La madre dichiara: stavo solo guardando altrove.»'),
'p3':page('Ore 03:00','Diario di Marta Ferrando:\n\n«Ogni dicembre torna su, bagnata, e la rimettiamo nella cassa. Se qualcuno la veglia, sta buona. Ho finito i parenti.»'),
'p4':page('Ore 04:00','Il registro dei custodi ha 65 righe. Accanto a ogni nome c’è un appunto: «un sopracciglio», «le labbra», «l’occhio sinistro».\n\nL’ultima riga è il tuo nome. Accanto: «l’occhio destro».'),
'p5':page('Ore 05:00','Certificato di morte.\nMarta Ferrando. Deceduta nel 1974.\n\nLa carta della lettera che hai in tasca è ancora bagnata.'),
'm_corpo':page('Hai guardato altrove','Ora è lei che guarda te.','clicca per ricominciare la notte',a=235),
'm_porta':page('La porta era aperta','Non bussava per entrare. Bussava per sapere dov’eri.','clicca per ricominciare la notte',a=235),
'm_specchio':page('Lo specchio','Nel riflesso lei era già seduta al tuo posto.','clicca per ricominciare la notte',a=235),
'm_buio':page('Buio','Al buio non la guarda nessuno.','clicca per ricominciare la notte',a=235),
'm_occhi':page('Ti ha visto vedere','Dovevi tenere gli occhi chiusi. E restare immobile.','clicca per ricominciare la notte',a=235),
'vittoria':page('06:00','È l’alba. Il telo è a terra e lo specchio è scoperto.\nQuello che vedi è il tuo viso, finalmente intero sul suo.\n\n«Grazie», dice con la tua voce. «A dicembre ti riportiamo su.»\n\nFINE','clicca per tornare al titolo',a=140),
'chiudi':label('CHIUDI GLI OCCHI  (tieni premuto)',(480,360),40,(220,40,30)),
'nero':page('','\n\n\nnon muoverti','',a=255,col=(70,60,60)),
}

p=S.Project();st=p.stage
for n in 'f0 f1 f2 f3 f4 d0 d1 d2 m0 m1 m2 fine buio'.split():
    st.costume(f'img/{n}.png',name=n,rotation_center=(480,360),bitmap_resolution=2)
for n,fn in (('drone',drone),('bussa',knock),('porta',creak),('telo',cloth_s),('fiammifero',match),('campana',bell),('sussurro',whisper),('cuore',heart),('respiro',breath)):
    st.sound(fn(),name=n,rate=R)

G={}
for n,v in dict(testo='titolo',gioco=0,vista=2,ora=0,tempo=0,candela=100,fiammiferi=4,corpo=0,porta=0,specchio=0,evento=0,et=0,fatto=0,esito='',last=0,dt=0,
                md=0,clic=0,tk=0,dirz=0,fade=0,guardata=0,buio_t=0,bussa_t=0,mx0=0,my0=0,visto=0,lampo=0,prima_p=0,prima_s=0).items(): G[n]=p.variable(n,v)

# ---------- mini DSL
B=S.blk
def V(n): return B('data_variable',fields={'VARIABLE':[n,G[n]]})
def X(a): return a if isinstance(a,(S.Block,list)) else (S.s(a) if isinstance(a,str) else S.v(a))
def Set(n,a): return B('data_setvariableto',fields={'VARIABLE':[n,G[n]]},VALUE=X(a))
def Add(n,a): return B('data_changevariableby',fields={'VARIABLE':[n,G[n]]},VALUE=X(a))
def op(o,a,b): return B('operator_'+o,NUM1=X(a),NUM2=X(b))
add=lambda a,b:op('add',a,b); sub=lambda a,b:op('subtract',a,b); mul=lambda a,b:op('multiply',a,b)
gt=lambda a,b:S.gt(X(a),X(b)); lt=lambda a,b:S.lt(X(a),X(b)); eq=lambda a,b:S.equals(X(a),X(b))
def And(*c):
    r=c[0]
    for x in c[1:]: r=B('operator_and',OPERAND1=r,OPERAND2=x)
    return r
def Or(*c):
    r=c[0]
    for x in c[1:]: r=B('operator_or',OPERAND1=r,OPERAND2=x)
    return r
Not=lambda c:B('operator_not',OPERAND=c)
def If(c,*a): return B('control_if',CONDITION=c,SUBSTACK=S.seq(*a))
def IfE(c,a,b): return B('control_if_else',CONDITION=c,SUBSTACK=S.seq(*a),SUBSTACK2=S.seq(*b))
def Until(c,*a): return B('control_repeat_until',CONDITION=c,SUBSTACK=S.seq(*a))
def Forever(*a): return B('control_forever',SUBSTACK=S.seq(*a))
def WaitU(c): return B('control_wait_until',CONDITION=c)
def Wait(t): return B('control_wait',DURATION=S.v(t))
def Rnd(a,b): return S.random(a,b)
def MX(): return B('sensing_mousex')
def MY(): return B('sensing_mousey')
def MD(): return S.mouse_down()
def Abs(a): return B('operator_mathop',fields={'OPERATOR':['abs',None]},NUM=a)
def Floor(a): return B('operator_mathop',fields={'OPERATOR':['floor',None]},NUM=a)
def Join(a,b): return B('operator_join',STRING1=X(a),STRING2=X(b))
def Snd(n): return S.play_sound(n)
def Timer(): return B('sensing_timer')
def click_wait(): return [WaitU(Not(MD())),WaitU(MD()),WaitU(Not(MD())),Set('md',0)]
def show_page(name): return [Set('testo',name),*click_wait(),Set('testo','')]
def bright(a): return S.set_effect('BRIGHTNESS',a)

def back(prefix,var):   # costume in base al livello di minaccia
    return IfE(lt(V(var),2),[Set_bg(prefix+'0')],[IfE(lt(V(var),3),[Set_bg(prefix+'1')],[Set_bg(prefix+'2')])])
def Set_bg(n):
    inp=n if isinstance(n,S.Block) else S.menu('looks_backdrops',{'BACKDROP':n})
    return B('looks_switchbackdropto',BACKDROP=inp)

reset=[Set(n,v) for n,v in dict(vista=2,ora=0,tempo=0,candela=100,fiammiferi=4,corpo=0,porta=0,specchio=0,evento=0,fatto=0,esito='',fade=1,guardata=0,buio_t=0,lampo=0,gioco=1,testo='').items()]

arrow=lambda side:And(eq(V('clic'),1),lt(MY(),-110),(lt(MX(),-170) if side<0 else gt(MX(),170)))
inputs=[
 Set('clic',0), IfE(MD(),[If(eq(V('md'),0),Set('clic',1)),Set('md',1)],[Set('md',0)]),
 Set('dirz',0),
 If(Or(S.key_pressed('left arrow'),S.key_pressed('a')),Set('dirz',-1)),
 If(Or(S.key_pressed('right arrow'),S.key_pressed('d')),Set('dirz',1)),
 IfE(eq(V('dirz'),0),[Set('tk',0)],[IfE(eq(V('tk'),1),[Set('dirz',0)],[Set('tk',1)])]),
 If(arrow(-1),Set('dirz',-1),Set('clic',0)), If(arrow(1),Set('dirz',1),Set('clic',0)),
]
turn=[If(Not(eq(V('dirz'),0)),
        If(And(gt(add(V('vista'),V('dirz')),0),lt(add(V('vista'),V('dirz')),4)),
           Add('vista',V('dirz')),Set('fade',1),
           If(eq(Rnd(1,14),1),Set('lampo',1))))]
actions=[
 If(eq(V('clic'),1),
    IfE(lt(V('candela'),1),
        [If(gt(V('fiammiferi'),0),Set('candela',100),Add('fiammiferi',-1),Snd('fiammifero'))],
        [If(And(eq(V('vista'),2),lt(MX(),-140),gt(MY(),-90),lt(MY(),50),lt(V('candela'),70),gt(V('fiammiferi'),0)),
              Set('candela',100),Add('fiammiferi',-1),Snd('fiammifero')),
         If(And(eq(V('vista'),1),gt(V('porta'),0),lt(Abs(MX()),110)),Set('porta',0),Snd('porta')),
         If(And(eq(V('vista'),3),gt(V('specchio'),0),lt(Abs(MX()),130)),Set('specchio',0),Snd('telo'))]))]

speed=lambda:add(1,mul(V("ora"),0.16))
threats=[
 Set('candela',sub(V('candela'),mul(V('dt'),add(1.25,mul(V('ora'),0.08))))),
 IfE(lt(V('candela'),1),[Set('candela',0),Add('buio_t',V('dt'))],[Set('buio_t',0)]),
 IfE(And(eq(V('vista'),2),gt(V('candela'),0)),
     [Add('guardata',V('dt')),If(And(gt(V('guardata'),0.8),gt(V('corpo'),0)),Set('corpo',sub(V('corpo'),mul(V('dt'),1.1))))],
     [Set('guardata',0),Set('corpo',add(V('corpo'),mul(V('dt'),mul(0.11,speed()))))]),
 If(lt(V('corpo'),0),Set('corpo',0)),
 Set('prima_p',V('porta')),
 IfE(eq(V('porta'),0),
     [If(lt(Rnd(0.0,1000.0),mul(V('dt'),add(55,mul(V('ora'),14)))),Set('porta',1),Set('bussa_t',0),Snd('bussa'))],
     [Set('porta',add(V('porta'),mul(V('dt'),mul(0.13,speed())))),Add('bussa_t',V('dt')),
      If(And(gt(V('bussa_t'),3),lt(V('porta'),2)),Set('bussa_t',0),Snd('bussa'))]),
 If(And(lt(V('prima_p'),2),gt(V('porta'),2)),Snd('porta')),
 Set('prima_s',V('specchio')),
 IfE(eq(V('specchio'),0),
     [If(lt(Rnd(0.0,1000.0),mul(V('dt'),add(35,mul(V('ora'),12)))),Set('specchio',1),Snd('telo'))],
     [Set('specchio',add(V('specchio'),mul(V('dt'),mul(0.11,speed()))))]),
 If(And(lt(V('prima_s'),2),gt(V('specchio'),2)),Snd('telo')),
 If(gt(V('corpo'),5),Set('esito','corpo')), If(gt(V('porta'),4),Set('esito','porta')),
 If(gt(V('specchio'),4),Set('esito','specchio')), If(gt(V('buio_t'),7),Set('esito','buio')),
]
def hour_page(i): return If(eq(V('ora'),i),*show_page(f'p{i}'))
clock=[
 Add('tempo',V('dt')),
 If(And(gt(V('tempo'),40),eq(V('esito'),'')),
    Set('tempo',0),Add('ora',1),
    IfE(eq(V('ora'),6),[Set('esito','alba')],
        [Snd('campana'),Set('corpo',0),Set('porta',0),Set('specchio',0),*[hour_page(i) for i in range(1,6)],Set('last',Timer()),Set('fade',1)])),
 If(And(Or(eq(V('ora'),2),eq(V('ora'),4)),gt(V('tempo'),16),Not(eq(V('fatto'),V('ora'))),eq(V('esito'),'')),
    Set('fatto',V('ora')),Set('evento',1),Set('et',0),Set('testo','chiudi'),Snd('sussurro')),
]
eyes=[
 Add('et',V('dt')),
 IfE(eq(V('evento'),1),
     [IfE(MD(),[Set('evento',2),Set('et',0),Set('mx0',MX()),Set('my0',MY()),Set('testo','nero'),Snd('respiro')],
               [If(gt(V('et'),3),Set('esito','occhi'))])],
     [If(Or(Not(MD()),gt(add(Abs(sub(MX(),V('mx0'))),Abs(sub(MY(),V('my0')))),14)),Set('esito','occhi')),
      If(And(gt(V('et'),5),eq(V('esito'),'')),Set('evento',0),Set('testo',''),Set('fade',1),Set('md',1))]),
]
draw=[
 IfE(lt(V('candela'),1),[Set_bg('buio')],
     [If(eq(V('vista'),1),back('d','porta')),
      If(eq(V('vista'),2),IfE(lt(V('corpo'),4),[Set_bg(Join('f',Floor(V('corpo'))))],[Set_bg('f4')])),
      If(eq(V('vista'),3),back('m','specchio'))]),
 If(gt(V('fade'),0),Set('fade',sub(V('fade'),mul(V('dt'),4)))),
 If(lt(V('fade'),0),Set('fade',0)),
 IfE(lt(V('candela'),25),[bright(add(mul(V('fade'),-100),Rnd(-30,0)))],[bright(add(mul(V('fade'),-100),Rnd(-5,0)))]),
]
tick=[Set('dt',sub(Timer(),V('last'))),Set('last',Timer()),If(gt(V('dt'),0.2),Set('dt',0.2)),*inputs,
      IfE(eq(V('evento'),0),[*turn,*actions,*threats,*clock],eyes), *draw]

st.script(S.when_flag(),
 Set('visto',0),
 Forever(
   Set('gioco',0),Set('evento',0),bright(S.v(0)),
   If(eq(V('visto'),0),Set_bg('f2'),*show_page('titolo'),Set_bg('f0'),*show_page('lettera'),*show_page('regole'),Set('visto',1)),
   *reset,Set('last',Timer()),
   Until(Not(eq(V('esito'),'')),*tick),
   Set('gioco',0),Set('testo',''),bright(S.v(0)),
   IfE(eq(V('esito'),'alba'),
       [Set_bg('buio'),Snd('campana'),Wait(2),Set_bg('fine'),Wait(4),*show_page('vittoria'),Set('visto',0)],
       [p.broadcast_send('urlo',and_wait=True),*show_page(Join('m_',V('esito')))])))
st.script(S.when_flag(),Forever(B('sound_playuntildone',SOUND_MENU=S.menu('sound_sounds_menu',{'SOUND_MENU':'drone'}))))
st.script(S.when_flag(),Forever(If(And(eq(V('gioco'),1),Or(gt(V('corpo'),3),gt(V('porta'),3),gt(V('specchio'),3),lt(V('candela'),1))),
    B('sound_playuntildone',SOUND_MENU=S.menu('sound_sounds_menu',{'SOUND_MENU':'cuore'})))))

# ---------- sprite
def overlay(name,costumes,cond,costume_expr):
    sp=p.sprite(name,visible=False,rotationStyle="don't rotate")
    for n,data in costumes: sp.costume(data,name=n,rotation_center=(480,360),bitmap_resolution=2)
    sp.script(S.when_flag(),Forever(IfE(cond(),[B('looks_switchcostumeto',COSTUME=costume_expr()),B('looks_show')],[B('looks_hide')])))
    return sp
playing=lambda:And(eq(V('gioco'),1),eq(V('testo'),''))
overlay('Orologio',[(f'o{i}',label(f'0{i}:00',(930,40),38,anchor='rm')) for i in range(6)],playing,lambda:Join('o',V('ora')))
def fm(n): return label(f'fiammiferi: {n}',(30,40),24,anchor='lm')
overlay('Fiammiferi',[(f'n{i}',fm(i)) for i in range(5)],playing,lambda:Join('n',V('fiammiferi')))
def wax(i):
    im=canvas();d=ImageDraw.Draw(im);d.text((30,80),'candela',font=F('DejaVuSerif.ttf',20),fill=(200,190,170),anchor='lm')
    for k in range(5): d.rectangle((125+k*24,70,143+k*24,90),fill=(235,150,50) if k<i else (50,35,25))
    return png(im)
overlay('Cera',[(f'c{i}',wax(i)) for i in range(6)],playing,lambda:Join('c',B('operator_mathop',fields={'OPERATOR':['ceiling',None]},NUM=op('divide',V('candela'),20))))
def arrows(v):
    im=canvas();d=ImageDraw.Draw(im)
    names={1:('','bara ▶'),2:('◀ porta','specchio ▶'),3:('◀ bara','')}[v]
    for t,x,a in ((names[0],30,'lm'),(names[1],930,'rm')):
        if t: d.text((x,675),t,font=F('DejaVuSans-Bold.ttf',28),fill=(200,190,170,210),anchor=a,stroke_width=3,stroke_fill=(0,0,0))
    return png(im)
overlay('Frecce',[(f'a{i}',arrows(i)) for i in (1,2,3)],playing,lambda:Join('a',V('vista')))
overlay('Testo',list(PAGES.items()),lambda:Not(eq(V('testo'),'')),lambda:V('testo'))

u=p.sprite('Urlo',visible=False,rotationStyle="don't rotate")
for n in ('j0','j1'): u.costume(f'img/{n}.png',name=n,rotation_center=(480,360),bitmap_resolution=2)
u.sound(scream(),name='urlo',rate=R)
def cos(n): return B('looks_switchcostumeto',COSTUME=S.menu('looks_costume',{'COSTUME':n}))
def front(): return B('looks_gotofrontback',fields={'FRONT_BACK':['front',None]})
def size(a): return B('looks_setsizeto',SIZE=a)
u.script(p.broadcast_receive('urlo'),front(),cos('j0'),B('looks_show'),Snd('urlo'),
  B('control_repeat',TIMES=S.v(9),SUBSTACK=S.seq(cos('j0'),size(Rnd(100,125)),B('motion_gotoxy',X=Rnd(-18,18),Y=Rnd(-14,14)),Wait(0.07),cos('j1'),size(Rnd(115,145)),Wait(0.05))),
  B('looks_hide'),B('motion_gotoxy',X=S.v(0),Y=S.v(0)),size(S.v(100)))
u.script(S.when_flag(),B('looks_hide'),Forever(If(eq(V('lampo'),1),Set('lampo',0),front(),size(S.v(100)),cos('j0'),S.set_effect('GHOST',S.v(55)),B('looks_show'),Wait(0.08),B('looks_hide'),S.set_effect('GHOST',S.v(0)))))
p.build('La_Veglia.sb3')
