import numpy as np, sys
from PIL import Image, ImageFilter
W,H=640,480
def L(x): return np.sqrt((x*x).sum(-1))
def V(*a): return np.array(a,np.float32)
class O:
    def __init__(s,f,col,c,r,spec=0.05,emit=0,tex=None): s.f,s.col,s.c,s.r,s.spec,s.emit,s.tex=f,V(*col),V(*c),r,spec,emit,tex
def box(c,h,col,rad=0.01,**k):
    c=V(*c);h=V(*h)
    def f(p):
        q=np.abs(p-c)-h+rad
        return L(np.maximum(q,0))+np.minimum(q.max(-1),0)-rad
    return O(f,col,c,float(L(h)),**k)
def ell(c,r,col,**k):
    c=V(*c);r=V(*r)
    def f(p):
        q=p-c;k0=L(q/r);k1=L(q/(r*r))
        return k0*(k0-1)/np.maximum(k1,1e-6)
    return O(f,col,c,float(r.max()),**k)
def cap(a,b,r,col,**k):
    a=V(*a);b=V(*b);ab=b-a
    def f(p):
        q=p-a;h=np.clip((q@ab)/(ab@ab),0,1)
        return L(q-h[:,None]*ab)-r
    return O(f,col,(a+b)/2,float(L(ab)/2+r),**k)
def smooth(parts,col,k=0.08,wr=0.0,**kw):
    c=np.mean([o.c for o in parts],0)
    r=max(float(L(o.c-c))+o.r for o in parts)+k
    def f(p):
        d=parts[0].f(p)
        for o in parts[1:]:
            e=o.f(p);h=np.clip(.5+.5*(e-d)/k,0,1)
            d=e+(d-e)*h-k*h*(1-h)
        if wr: d=d+wr*np.sin(p[:,0]*23+np.sin(p[:,2]*9)*3)*np.sin(p[:,2]*7+p[:,1]*17)
        return d
    return O(f,col,c,r,**kw)
def carve(base,cut):
    bf=base.f;base.f=lambda p:np.maximum(bf(p),-cut.f(p));return base

def noise(p,s):
    q=p*s;i=np.floor(q);f=q-i;f=f*f*(3-2*f)
    def h(a): return np.modf(np.abs(np.sin(a@V(12.9898,78.233,37.719))*43758.5453))[0]
    r=0
    for dx in (0,1):
     for dy in (0,1):
      for dz in (0,1):
        w=(f[:,0] if dx else 1-f[:,0])*(f[:,1] if dy else 1-f[:,1])*(f[:,2] if dz else 1-f[:,2])
        r=r+w*h(i+V(dx,dy,dz))
    return r
def wood(p,c): return c*(0.55+0.6*noise(p*V(14,1.2,1.2),1)+0.25*noise(p,23))[:,None]*np.where(np.abs((p[:,0]*3.2)%1-.5)>.47,.25,1)[:,None]
def paper(p,c):
    stripe=np.where(np.sin((p[:,0]+p[:,2])*38)>0.6,0.65,1.0)
    stain=0.35+0.75*noise(p,2.3)+0.25*noise(p,11)
    return c*(stripe*stain)[:,None]
def skin(p,c):
    vein=1-np.clip(1-np.abs(noise(p,11)+.3*noise(p,31)-.65)/.03,0,1)*.45
    blot=np.clip(noise(p,6)*1.6-.3,.45,1)
    return c*((0.55+0.35*noise(p,14)+0.25*noise(p,60))*vein*(.5+.5*blot))[:,None]
def cloth(p,c): return c*(0.75+0.25*noise(p,6)+0.12*noise(p,60))[:,None]

def scene_d(objs,p):
    d=np.full(len(p),1e3,np.float32);idx=np.zeros(len(p),np.int16)
    for n,o in enumerate(objs):
        if o.r<50:
            b=L(p-o.c)-o.r
            near=np.nonzero((b<0.05)&(b<d))[0]
            far=(b>=0.05)&(b<d); d[far]=b[far]; idx[far]=n
            if near.size==0: continue
            e=o.f(p[near]);m=e<d[near];s=near[m];d[s]=e[m];idx[s]=n
        else:
            e=o.f(p);m=e<d;d[m]=e[m];idx[m]=n
    return d,idx

def march(objs,ro,rd,maxt,steps):
    t=np.full(len(rd),0.02,np.float32);hit=np.zeros(len(rd),bool);who=np.zeros(len(rd),np.int16)
    act=np.arange(len(rd))
    for _ in range(steps):
        if not act.size: break
        p=(ro if ro.ndim==1 else ro[act])+rd[act]*t[act,None]
        d,i=scene_d(objs,p)
        h=d<0.0025
        hit[act[h]]=True;who[act[h]]=i[h]
        t[act]+=d*0.85
        mt=maxt if np.isscalar(maxt) else maxt[act]
        act=act[(~h)&(t[act]<mt)]
    return t,hit,who

def render(objs,lights,cam,look,fov=62,amb=(.018,.02,.03),out='x.png',grade=1.0,fog=0.05,seed=0):
    cam=V(*cam);fw=V(*look)-cam;fw/=L(fw)
    rt=np.cross(fw,V(0,1,0));rt/=L(rt);up=np.cross(rt,fw)
    k=np.tan(np.radians(fov)/2)
    x,y=np.meshgrid((np.arange(W)+.5)/W*2-1,1-(np.arange(H)+.5)/H*2)
    rd=(fw+rt*(x[...,None]*k)+up*(y[...,None]*k*H/W)).reshape(-1,3).astype(np.float32);rd/=L(rd)[:,None]
    t,hit,who=march(objs,cam,rd,14.0,110)
    col=np.zeros((W*H,3),np.float32)
    ids=np.nonzero(hit)[0];p=cam+rd[ids]*t[ids,None]
    e=0.003;n=np.zeros_like(p)
    for s in (V(1,-1,-1),V(-1,-1,1),V(-1,1,-1),V(1,1,1)):
        n+=s*scene_d(objs,p+s*e)[0][:,None]
    n/=np.maximum(L(n),1e-6)[:,None]
    alb=np.zeros_like(p);spec=np.zeros(len(p),np.float32);em=np.zeros(len(p),np.float32)
    for i,o in enumerate(objs):
        m=who[ids]==i
        if m.any():
            alb[m]=o.tex(p[m],o.col) if o.tex else o.col
            spec[m]=o.spec;em[m]=o.emit
    ao=np.ones(len(p),np.float32)
    for h,w in ((.05,.5),(.14,.3),(.3,.2)):
        d=scene_d(objs,p+n*h)[0];ao-=w*np.clip(1-d/h,0,1)
    c=alb*V(*amb)*ao[:,None]*6
    solid=[o for o in objs if not o.emit]
    for pos,lc,power in lights:
        pos=V(*pos);l=pos-p;dist=L(l);l/=dist[:,None]
        nl=np.clip((n*l).sum(1),0,1)
        need=np.nonzero((nl>0.01)&(em==0))[0]
        vis=np.zeros(len(p),np.float32);vis[need]=1
        _,sh,_=march(solid,p[need]+n[need]*.012,l[need],dist[need]-.08,48)
        vis[need[sh]]=0
        att=power/(1+dist*dist*1.3)
        hv=l-rd[ids];hv/=L(hv)[:,None]
        sp=np.clip((n*hv).sum(1),0,1)**30*spec
        c+=(alb*nl[:,None]+sp[:,None])*V(*lc)*(att*vis)[:,None]*(0.55+0.45*ao)[:,None]
    c[em>0]=alb[em>0]*em[em>0,None]
    c*=np.exp(-fog*np.maximum(t[ids]-2,0))[:,None]
    col[ids]=c
    img=col.reshape(H,W,3)*grade
    img=img/(1+img*.55)*1.35
    img=np.clip(img,0,1)**(1/1.9)
    yy,xx=np.mgrid[0:H,0:W];v=1-0.75*np.clip(((xx/W-.5)**2+(yy/H-.5)**2)*1.9,0,1)
    img*=v[...,None]
    im=Image.fromarray((np.clip(img,0,1)*255).astype(np.uint8))
    glow=im.point(lambda q:max(q-150,0)*2).filter(ImageFilter.GaussianBlur(9))
    a=np.asarray(im,np.float32)+np.asarray(glow,np.float32)*.55
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).resize((960,720),Image.LANCZOS)
    a=np.asarray(im,np.float32)+np.random.default_rng(seed).normal(0,5,(720,960,1))
    Image.fromarray(np.clip(a,0,255).astype(np.uint8)).quantize(192).save(out,optimize=True)
