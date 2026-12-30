from render import *
import sys,time
WOOD=(.23,.12,.06);SKIN=(.50,.53,.46);SHEET=(.55,.55,.52);BLACK=(.004,.003,.003);HAIR=(.012,.01,.008);BRASS=(.5,.36,.12)
def room(back=-2.6):
    return [O(lambda p:p[:,1]+0,(.14,.09,.05),(0,0,0),99,tex=wood),
            O(lambda p:p[:,2]-back,(.20,.22,.17),(0,0,0),99,tex=paper),
            O(lambda p:p[:,0]+2.5,(.18,.20,.16),(0,0,0),99,tex=paper),
            O(lambda p:2.5-p[:,0],(.18,.20,.16),(0,0,0),99,tex=paper),
            O(lambda p:3.0-p[:,1],(.07,.06,.05),(0,0,0),99,tex=cloth)]
def candle(x,y,z,lit=True):
    o=[cap((x,y,z),(x,y+.22,z),.035,(.7,.62,.45),spec=.2),cap((x,y-.03,z),(x,y-.02,z),.09,BRASS,spec=.6)]
    if lit: o+=[ell((x,y+.32,z),(.022,.06,.022),(1,.62,.2),emit=1.7)]
    return o
def face(x,y,z,s=1.0,mouth=1.0,eyes='black',yaw=0.0):
    c,sn=np.cos(yaw),np.sin(yaw)
    def P(a,b,d): return (x+(a*c+d*sn)*s,y+b*s,z+(-a*sn+d*c)*s)
    R=lambda a,b,d:(a*s,b*s,d*s)
    head=smooth([ell(P(0,.02,0),R(.19,.23,.19),SKIN),ell(P(0,-.13,.04),R(.12,.13,.12),SKIN),
                 ell(P(-.09,-.04,.11),R(.07,.05,.06),SKIN),ell(P(.09,-.04,.11),R(.07,.05,.06),SKIN),
                 cap(P(0,.04,.18),P(0,-.05,.205),.026*s,SKIN),cap(P(-.13,.085,.15),P(.13,.085,.15),.035*s,SKIN)],SKIN,k=.05*s,tex=skin,spec=.25)
    for sx in (-.078,.078): carve(head,ell(P(sx,.028,.19),R(.058,.042,.08),SKIN))
    carve(head,ell(P(0,-.13,.17),R(.052,.028+.055*mouth,.11),SKIN))
    o=[head]
    for sx in (-.078,.078):
        if eyes=='white': o+=[ell(P(sx,.028,.135),R(.036,.028,.03),(.75,.74,.66),spec=.9),ell(P(sx+.004,.026,.167),R(.006,.006,.004),BLACK,spec=1)]
        else: o+=[ell(P(sx,.028,.11),R(.05,.038,.035),BLACK,spec=.5)]
    o+=[ell(P(0,-.13,.08),R(.06,.085,.04),BLACK)]
    if mouth>.6:
        for i in range(-3,4):
            a=i*.013;h=.024+.008*(i%2)
            top=-.13+(.028+.055*mouth)*.9;bot=-.13-(.028+.055*mouth)*.9
            o+=[cap(P(a,top,.14),P(a*.9,top-h,.142),.0048*s,(.36,.30,.16),spec=.5),cap(P(a,bot,.135),P(a*.9,bot+h*.8,.137),.0045*s,(.3,.24,.12),spec=.5)]
    o+=[smooth([ell(P(0,.15,-.05),R(.215,.15,.2),HAIR),cap(P(-.19,.12,0),P(-.21,-.4,.06),.055*s,HAIR),
                cap(P(.19,.12,0),P(.22,-.45,.05),.06*s,HAIR),cap(P(-.02,.22,.13),P(-.12,.0,.21),.006*s,HAIR),
                cap(P(.05,.22,.14),P(.11,-.22,.21),.004*s,HAIR)],HAIR,k=.05*s,wr=.004,spec=.3)]
    return o
def coffin():
    w=[box((0,.72,-1.35),(1.05,.05,.42),WOOD,tex=wood,spec=.3)]
    for z in (-1.75,-.95): w.append(box((0,.87,z),(1.05,.15,.035),WOOD,tex=wood,spec=.4))
    for x in (-1.05,1.05): w.append(box((x,.87,-1.35),(.035,.15,.42),WOOD,tex=wood,spec=.4))
    for x in (-.8,.8): w.append(box((x,.34,-1.35),(.1,.34,.3),(.05,.02,.02),tex=cloth))
    for x in (-.55,0,.55): w.append(cap((x-.09,.87,-.9),(x+.09,.87,-.9),.018,BRASS,spec=.8))
    return w
def body(stage):
    if stage<=1:
        o=[smooth([ell((-.68,1.02,-1.35),(.17,.17,.18),SHEET),ell((-.25,.96,-1.35),(.34,.19,.27),SHEET),
                   ell((.25,.92,-1.35),(.4,.15,.23),SHEET),ell((.82,.98,-1.35),(.1,.18,.17),SHEET)],SHEET,k=.16,wr=.007,tex=cloth)]
        if stage==1:
            o+=[cap((-.2,1.06,-1.1),(-.12,1.0,-.88),.035,SKIN,tex=skin),cap((-.12,1.0,-.88),(-.1,.78,-.82),.028,SKIN,tex=skin)]
            for i in range(4): o+=[cap((-.14+i*.032,.79,-.82),(-.17+i*.05,.62-.02*(i%2),-.81),.011,SKIN,tex=skin)]
        return o
    if stage==2:
        return [smooth([ell((-.25,.96,-1.35),(.34,.19,.27),SHEET),ell((.25,.92,-1.35),(.4,.15,.23),SHEET),ell((.82,.98,-1.35),(.1,.18,.17),SHEET)],SHEET,k=.16,wr=.007,tex=cloth)]+face(-.7,1.14,-1.22,.95,.3,'white',0.15)
    if stage==3:
        o=[smooth([ell((.25,.92,-1.35),(.45,.17,.25),SHEET),ell((.82,.98,-1.35),(.1,.18,.17),SHEET),ell((-.15,.95,-1.35),(.25,.18,.26),SHEET)],SHEET,k=.16,wr=.007,tex=cloth),
           smooth([cap((-.4,.95,-1.35),(-.42,1.52,-1.3),.17,SHEET),ell((-.42,1.52,-1.3),(.27,.13,.15),SHEET)],SHEET,k=.1,wr=.008,tex=cloth)]
        for sx in (-.68,-.16): o+=[cap((sx,1.5,-1.27),(sx*1.02,1.0,-.92),.04,SKIN,tex=skin),cap((sx,1.0,-.92),(sx,.7,-.86),.022,SKIN,tex=skin)]
        return o+face(-.42,1.83,-1.2,.95,.8,'white')
    return [box((0,.8,-1.35),(1.0,.03,.38),(.1,.09,.08),tex=cloth)]+[ell((x,.84,-1.3),(.09,.008,.06),(.02,.025,.02),spec=1) for x in (-.3,0,.35,.7)]
def front(stage,out):
    o=room()+coffin()+body(stage)
    o+=[box((-1.0,.6,-.55),(.19,.025,.19),WOOD,tex=wood),cap((-1.0,0,-.55),(-1.0,.6,-.55),.045,WOOD)]+candle(-1.0,.66,-.55)
    o+=candle(1.45,1.0,-2.3)+[box((1.45,.93,-2.4),(.25,.03,.18),WOOD,tex=wood)]
    o+=[box((.15,2.05,-2.57),(.34,.43,.03),BRASS,spec=.7),box((.15,2.05,-2.53),(.28,.37,.01),(.1,.085,.065),tex=cloth)]+face(.15,2.07,-2.55,.62,0,'white' if stage>=4 else 'black')
    render(o,[((-.95,1.14,-.5),(1,.55,.22),4.2),((1.4,1.45,-2.0),(1,.5,.2),1.1),((1.8,2.5,.8),(.25,.35,.6),2.2)],(0,1.9,1.45),(0,1.02,-1.3),58,out=out)
def door(state,out):
    o=room()
    o[1]=carve(o[1],box((0,1.1,-2.6),(.62,1.1,.5),(0,0,0)))
    o+=[O(lambda p:p[:,2]+4.6,(.02,.02,.025),(0,0,0),99,tex=paper)]
    for x in (-.69,.69): o.append(box((x,1.15,-2.57),(.08,1.17,.08),WOOD,tex=wood))
    o.append(box((0,2.28,-2.57),(.77,.08,.08),WOOD,tex=wood))
    ang=[0,.45,1.25][state];c,s=np.cos(ang),np.sin(ang)
    def rot(f,centre,r):
        def g(p):
            q=p-V(-.6,0,-2.6);x=q[:,0]*c+q[:,2]*s;z=-q[:,0]*s+q[:,2]*c
            return f(np.stack([x,q[:,1],z],1)+V(-.6,0,-2.6))
        cx,cy,cz=np.array(centre)-V(-.6,0,-2.6)
        nc=V(cx*c-cz*s,cy,cx*s+cz*c)+V(-.6,0,-2.6);return g,nc
    parts=[box((0,1.1,-2.6),(.6,1.09,.035),(.17,.085,.045),tex=wood,spec=.3),ell((.45,1.05,-2.54),(.05,.05,.05),BRASS,spec=1)]
    parts+=[box((0,y,-2.56),(.4,h,.015),(.12,.06,.03),tex=wood) for y,h in ((1.6,.38),(.55,.34))]
    for q in parts:
        q.f,q.c=rot(q.f,q.c,q.r);o.append(q)
    if state==1:
        o+=face(.33,1.62,-2.95,.75,.2,'white')+[cap((.5,1.3,-2.75),(.55,1.36,-2.52),.018,SKIN),cap((.5,1.22,-2.75),(.56,1.27,-2.52),.018,SKIN),cap((.5,1.14,-2.75),(.55,1.17,-2.52),.018,SKIN)]
    if state==2:
        o+=[smooth([cap((.05,.25,-2.75),(.05,1.45,-2.75),.2,SHEET),ell((.05,.25,-2.75),(.3,.25,.22),SHEET),ell((.05,1.45,-2.75),(.29,.12,.14),SHEET)],SHEET,k=.15,wr=.01,tex=cloth)]
        o+=face(.12,1.82,-2.64,1.0,1.2,'white',0)
        for sx in (-.23,.33): o+=[cap((sx,1.42,-2.7),(sx*1.25,.72,-2.55),.032,SKIN,tex=skin)]
    o+=[box((1.55,.45,-2.3),(.28,.45,.22),WOOD,tex=wood)]+candle(1.55,.93,-2.2)
    render(o,[((1.45,1.35,-1.9),(1,.55,.23),3.6),((-1.5,2.6,.5),(.25,.33,.55),2.0),((.9,2.2,-3.3),(.2,.3,.45),.7)],(0,1.5,1.0),(0,1.2,-2.6),58,out=out)
def mirror(state,out,self_face=False):
    o=room()
    for x in (-.66,.66): o.append(box((x,1.55,-2.55),(.07,.82,.07),BRASS,spec=.8,tex=skin))
    for y in (.75,2.35): o.append(box((0,y,-2.55),(.72,.07,.07),BRASS,spec=.8,tex=skin))
    o.append(box((0,1.55,-2.59),(.6,.75,.012),(.035,.05,.06),spec=1.0,tex=cloth))
    if state==0:
        o+=[smooth([box((0,1.62,-2.45),(.78,.82,.035),SHEET),cap((-.75,2.45,-2.45),(.75,2.45,-2.45),.08,SHEET),cap((-.45,2.4,-2.38),(-.55,.75,-2.38),.04,SHEET),cap((.3,2.4,-2.38),(.45,.8,-2.38),.05,SHEET)],SHEET,k=.1,wr=.012,tex=cloth)]
    if state==1:
        o+=[smooth([cap((-.75,2.35,-2.43),(.75,1.45,-2.43),.09,SHEET),box((-.28,1.3,-2.45),(.45,.55,.03),SHEET),cap((-.65,2.3,-2.4),(-.62,.6,-2.4),.09,SHEET)],SHEET,k=.18,wr=.012,tex=cloth)]
        o+=face(.28,1.93,-2.64,.62,0,'white')
    if state==2:
        o+=[smooth([ell((-.2,.12,-2.2),(.8,.14,.35),SHEET),ell((.35,.14,-2.1),(.45,.11,.3),SHEET)],SHEET,k=.2,wr=.012,tex=cloth)]
        if not self_face:
            o+=[smooth([ell((.02,1.12,-2.5),(.3,.2,.07),(.025,.022,.02))],(.025,.022,.02),tex=cloth)]
        o+=face(0,1.62,-2.48,1.45 if not self_face else 1.6,0.0 if self_face else 1.25,'white')
    o+=[box((-1.35,.45,-2.3),(.28,.45,.22),WOOD,tex=wood)]+candle(-1.35,.93,-2.2)
    render(o,[((-1.2,1.35,-1.8),(1,.55,.23),3.8),((1.6,2.4,.2),(.28,.38,.6),2.0)],(0,1.55,.6),(0,1.45,-2.55),56,out=out)
def dark(out):
    o=room()+coffin()+face(.55,1.55,-1.5,1.0,.4,'white')
    for q in o[-3:-1]: pass
    render(o,[((.55,1.3,-.6),(.3,.42,.7),.28),((-2,2.5,0),(.2,.3,.6),.7)],(0,1.9,1.45),(0,1.02,-1.3),58,amb=(.003,.004,.008),out=out)
def scare(n,out):
    o=[O(lambda p:p[:,2]+3,(.02,.0,.0),(0,0,0),99)]+face(0,0,0,2.4,1.0 if n==0 else 1.7,'white' if n==0 else 'black',0)
    render(o,[((-.7 if n==0 else .1,-.8,1.3),(1,.55,.3) if n==0 else (1,.2,.15),4.5),((1.3,.8,1.0),(.4,.6,.8),1.4)],(0,-.04,1.65 if n==0 else 1.4),(0,-.03,0),56,out=out,seed=n)
JOBS={**{f'f{i}':(lambda i=i:front(i,f'img/f{i}.png')) for i in range(5)},
      **{f'd{i}':(lambda i=i:door(i,f'img/d{i}.png')) for i in range(3)},
      **{f'm{i}':(lambda i=i:mirror(i,f'img/m{i}.png')) for i in range(3)},
      'fine':lambda:mirror(2,'img/fine.png',True),'buio':lambda:dark('img/buio.png'),
      'j0':lambda:scare(0,'img/j0.png'),'j1':lambda:scare(1,'img/j1.png')}
for j in sys.argv[1:]:
    t=time.time();JOBS[j]();print(j,round(time.time()-t),flush=True)
