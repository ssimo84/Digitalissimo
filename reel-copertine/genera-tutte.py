import numpy as np, math, sys, os
N=int(sys.argv[1]); OUTD=sys.argv[2]
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
S=2; W,H=1080*S,1920*S
COLORS={'cyan':(110,234,255),'green':(130,226,140),'orange':(255,160,90),'purple':(204,160,255),'pink':(255,176,220),'yellow':(255,226,80),'red':(255,96,96)}
CMAP={1:'cyan',2:'green',3:'pink',4:'purple',5:'orange',6:'yellow',7:'cyan',8:'green',9:'pink',10:'purple',11:'orange',12:'yellow',13:'cyan',14:'green',15:'pink',16:'purple',17:'orange',18:'yellow',19:'cyan',20:'green',21:'pink',22:'purple',23:'orange',24:'yellow',25:'red'}
DOORC=COLORS[CMAP[N]]
BANG='fonts/Bangers-Regular.ttf'
INK=(52,40,44,255)
def sc(v): return int(round(v*S))
def font(sz): return ImageFont.truetype(BANG,sc(sz))
def fit(txt,width,maxsz=400):
    lo,hi=10,maxsz
    while hi-lo>1:
        m=(lo+hi)//2
        if ImageFont.truetype(BANG,sc(m)).getlength(txt)<=sc(width): lo=m
        else: hi=m
    return lo
# ---------- sfondo
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
r=np.sqrt(((xx-W*0.52)/(W*0.75))**2+((yy-H*0.5)/(H*0.6))**2); r=np.clip(r,0,1)[...,None]
c1=np.array([255,140,196],np.float32); c2=np.array([255,84,158],np.float32)
bg=Image.fromarray((c1*(1-r)+c2*r).astype(np.uint8)).convert('RGBA')
# ---------- geometria
CX0,CY0,CS=260,640,640         # cavità: x,y,lato
def layer(): return Image.new('RGBA',(W,H),(0,0,0,0))
# alone di luce
g=layer(); ImageDraw.Draw(g).ellipse((sc(CX0-120),sc(CY0-120),sc(CX0+CS+120),sc(CY0+CS+120)),fill=(255,236,120,230))
bg.alpha_composite(g.filter(ImageFilter.GaussianBlur(sc(70))))
# ombra cavità
sh=layer(); ImageDraw.Draw(sh).rounded_rectangle((sc(CX0+14),sc(CY0+18),sc(CX0+CS+14),sc(CY0+CS+18)),sc(46),fill=(60,0,40,120))
bg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(sc(10))))
# interno cavità: gradiente caldo
cw=sc(CS); ch=sc(CS)
y2,x2=np.mgrid[0:ch,0:cw].astype(np.float32)
d=np.sqrt(((x2-cw*0.68)/(cw*0.75))**2+((y2-ch*0.5)/(ch*0.7))**2); d=np.clip(d,0,1)[...,None]
inner=np.array([255,250,200],np.float32)*(1-d)+np.array([255,170,60],np.float32)*d
# ombra a sinistra (dove sta l'anta)
sx=np.clip(1-x2/(cw*0.45),0,1)[...,None]*0.45
inner=inner*(1-sx)+np.array([150,50,60],np.float32)*sx
cav=Image.fromarray(inner.astype(np.uint8)).convert('RGBA')
mk=Image.new('L',(cw,ch),0); ImageDraw.Draw(mk).rounded_rectangle((0,0,cw-1,ch-1),sc(46),fill=255)
cav.putalpha(mk)
bg.alpha_composite(cav,(sc(CX0),sc(CY0)))
ImageDraw.Draw(bg).rounded_rectangle((sc(CX0),sc(CY0),sc(CX0+CS),sc(CY0+CS)),sc(46),outline=INK,width=sc(20))
# ---------- anta (piatta, poi prospettiva)
dw=sc(CS); dh=sc(CS)
door=Image.new('RGBA',(dw,dh),(0,0,0,0)); dd=ImageDraw.Draw(door)
dd.rounded_rectangle((0,0,dw-1,dh-1),sc(46),fill=DOORC+(255,),outline=INK,width=sc(20))
# bordo tratteggiato interno
def rr_path(x0,y0,x1,y1,rad,n=24):
    pts=[]
    for cx,cy,a0 in [(x1-rad,y0+rad,-90),(x1-rad,y1-rad,0),(x0+rad,y1-rad,90),(x0+rad,y0+rad,180)]:
        for i in range(n+1):
            a=math.radians(a0+90*i/n); pts.append((cx+rad*math.cos(a),cy+rad*math.sin(a)))
    pts.append(pts[0]); return pts
pts=rr_path(sc(46),sc(46),dw-sc(46),dh-sc(46),sc(30))
# ricampiono il percorso a passo fine e disegno i trattini
fine=[pts[0]]
for p in pts[1:]:
    q=fine[-1]; L=math.dist(q,p); n=max(1,int(L/sc(3)))
    for i in range(1,n+1): fine.append((q[0]+(p[0]-q[0])*i/n,q[1]+(p[1]-q[1])*i/n))
seg=sc(30); gap=sc(18); on=True; run=0; start=0
for i in range(1,len(fine)):
    run+=math.dist(fine[i-1],fine[i])
    lim=seg if on else gap
    if run>=lim:
        if on: dd.line(fine[start:i+1],fill=(255,255,255,255),width=sc(9),joint='curve')
        on=not on; run=0; start=i
# stella gialla in alto a destra
def star(cx,cy,R,rot=-90):
    pts=[]
    for i in range(10):
        rr=R if i%2==0 else R*0.46; a=math.radians(rot+36*i); pts.append((cx+rr*math.cos(a),cy+rr*math.sin(a)))
    return pts
dd.polygon(star(sc(CS-96),sc(110),sc(46)),fill=(255,214,48,255),outline=INK,width=sc(7))
# numero 1
one=str(N)
f1=font(470 if len(one)==1 else min(470,fit(one,360)))
bb=dd.textbbox((0,0),one,font=f1,stroke_width=sc(16))
tx=(dw-(bb[2]-bb[0]))//2-bb[0]; ty=(dh-(bb[3]-bb[1]))//2-bb[1]+sc(6)
dd.text((tx,ty),one,font=f1,fill='white',stroke_width=sc(16),stroke_fill=INK)
# prospettiva: cardine a sinistra, bordo libero verso di noi
hx=CX0; wproj=CS*math.cos(math.radians(42)); free_h=CS*1.16
cy=CY0+CS/2
quad=[(hx,CY0),(hx+wproj,cy-free_h/2),(hx+wproj,cy+free_h/2),(hx,CY0+CS)]
quad=[(sc(a),sc(b)) for a,b in quad]
src=[(0,0),(dw,0),(dw,dh),(0,dh)]
A=[];B=[]
for (x,y),(u,v) in zip(quad,src):
    A.append([x,y,1,0,0,0,-u*x,-u*y]); B.append(u)
    A.append([0,0,0,x,y,1,-v*x,-v*y]); B.append(v)
co=np.linalg.solve(np.array(A,float),np.array(B,float))
doorT=door.transform((W,H),Image.PERSPECTIVE,tuple(co),Image.BICUBIC)
# ombra dell'anta
ds=Image.new('RGBA',(W,H),(0,0,0,0)); ds.putalpha(doorT.getchannel('A').filter(ImageFilter.GaussianBlur(sc(14))).point(lambda v:int(v*0.4)))
bg.alpha_composite(ds,(sc(12),sc(16)))
# leggera ombreggiatura sull'anta (più scura verso il bordo libero)
sh2=np.linspace(0,1,W,dtype=np.float32)
bg.alpha_composite(doorT)
# ---------- testi
def stext(img,txt,cx,top,width,fill,stroke=10,shadow=(8,10),fixed=None):
    sz=fixed or fit(txt,width); f=font(sz)
    dr=ImageDraw.Draw(img); bb=dr.textbbox((0,0),txt,font=f,stroke_width=sc(stroke))
    x=sc(cx)-(bb[2]-bb[0])//2-bb[0]; y=sc(top)-bb[1]
    sl=layer(); ImageDraw.Draw(sl).text((x+sc(shadow[0]),y+sc(shadow[1])),txt,font=f,fill=(60,0,40,150),stroke_width=sc(stroke),stroke_fill=(60,0,40,150))
    img.alpha_composite(sl.filter(ImageFilter.GaussianBlur(sc(3))))
    ImageDraw.Draw(img).text((x,y),txt,font=f,fill=fill,stroke_width=sc(stroke),stroke_fill=INK)
    return (bb[3]-bb[1])/S
h1=stext(bg,'CALENDARIO',540,288,700,(255,214,48,255),11)
stext(bg,"DELL'AVVENTO",540,288+h1+14,560,(255,255,255,255),9)
# badge in basso
BX,BY,BW,BH=190,1385,700,255
sl=layer(); ImageDraw.Draw(sl).rounded_rectangle((sc(BX+14),sc(BY+16),sc(BX+BW+14),sc(BY+BH+16)),sc(46),fill=(60,0,40,200))
bg.alpha_composite(sl.filter(ImageFilter.GaussianBlur(sc(2))))
ImageDraw.Draw(bg).rounded_rectangle((sc(BX),sc(BY),sc(BX+BW),sc(BY+BH)),sc(46),fill=(255,208,50,255),outline=INK,width=sc(10))
stext(bg,'APRIAMO LA',540,BY+24,330,(255,255,255,255),7,(4,5))
stext(bg,f'CASELLA {N}!',540,BY+100,520,(255,61,139,255),9,(5,6),fixed=fit('CASELLA 24!',520))
out=bg.convert('RGB').resize((1080,1920),Image.LANCZOS)
os.makedirs(OUTD,exist_ok=True); out.save(f'{OUTD}/casella-{N:02d}.jpg',quality=95)
