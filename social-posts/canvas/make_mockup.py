import sys, random
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
W,H=2160,2700; ppi=25.7
nap=Image.open(sys.argv[1]).convert('RGB'); kiss=Image.open(sys.argv[2]).convert('RGB')
# crop kiss to 4:5
kw=int(kiss.height*0.8); kiss=kiss.crop((150,0,150+kw,kiss.height))
floor_y=2330
# wall gradient (light from upper left)
yy,xx=np.mgrid[0:H,0:W]
d=np.sqrt(((xx-300)/W)**2+((yy-200)/H)**2)
base=np.array([236,229,218],float)
wall=base[None,None,:]*(1.04-0.13*d[...,None])
wall+=np.random.normal(0,2.2,(H,W,1))
img=Image.fromarray(np.clip(wall,0,255).astype('uint8'))
dr=ImageDraw.Draw(img)
# floor: oak planks
fl=np.zeros((H-floor_y,W,3)); 
for i in range(0,W,170):
    tone=np.array([196,160,118])+random.uniform(-12,12)
    fl[:,i:i+170]=tone
fy=np.arange(H-floor_y)[:,None,None]
fl*= (0.82+0.25*fy/(H-floor_y))
fl+=np.random.normal(0,4,fl.shape[:2])[...,None]
img.paste(Image.fromarray(np.clip(fl,0,255).astype('uint8')),(0,floor_y))
for i in range(0,W,170): dr.line([(i,floor_y),(i,H)],fill=(150,115,80),width=2)
# baseboard
dr.rectangle([0,floor_y-110,W,floor_y],fill=(244,240,233)); dr.line([(0,floor_y-110),(W,floor_y-110)],fill=(214,208,198),width=4)
dr.line([(0,floor_y),(W,floor_y)],fill=(120,95,70),width=3)
cw,ch=int(24*ppi),int(30*ppi); gap=int(6*ppi); depth=int(1.5*ppi*0.5)
cy=floor_y-int(52*ppi)
x0=(W-(2*cw+gap))//2
def hang(art,x):
    y=cy-ch//2
    sh=Image.new('L',(W,H),0); sd=ImageDraw.Draw(sh)
    sd.rectangle([x+18,y+26,x+cw+depth+30,y+ch+40],fill=120)
    sh=sh.filter(ImageFilter.GaussianBlur(28))
    dark=Image.new('RGB',(W,H),(90,80,70))
    img.paste(dark,(0,0),sh)
    a=art.resize((cw,ch),Image.LANCZOS)
    # wrapped right edge
    edge=a.crop((cw-depth,0,cw,ch)).point(lambda v:int(v*0.72))
    img.paste(edge,(x+cw,y+4))
    img.paste(a,(x,y))
hang(nap,x0); hang(kiss,x0+cw+gap)
# bench
bw,bh=int(64*ppi),int(30*ppi); bx=(W-bw)//2; by=floor_y-bh+40
sh=Image.new('L',(W,H),0); sd=ImageDraw.Draw(sh)
sd.ellipse([bx-40,floor_y+10,bx+bw+40,floor_y+90],fill=150); sh=sh.filter(ImageFilter.GaussianBlur(25))
img.paste(Image.new('RGB',(W,H),(70,55,40)),(0,0),sh)
dr.rectangle([bx,by,bx+bw,by+50],fill=(120,82,52)); dr.rectangle([bx,by+50,bx+bw,by+60],fill=(92,62,40))
for lx in (bx+50,bx+bw-80): dr.rectangle([lx,by+60,lx+30,floor_y+50],fill=(98,66,42))
# books + vase
bxs=bx+140
for i,(c,t) in enumerate([((40,70,90),40),((210,120,140),32),((225,215,195),36)]):
    yb=by-sum([40,32,36][:i+1]); dr.rectangle([bxs-i*8,yb,bxs+250-i*8,yb+t],fill=c)
vx=bx+bw-330; dr.ellipse([vx,by-140,vx+110,by+5],fill=(200,190,175)); dr.rectangle([vx+35,by-175,vx+75,by-110],fill=(200,190,175))
for k in range(0):
    ang=random.uniform(-0.9,0.9); L=random.randint(90,150)
    ex=vx+60+int(L*np.sin(ang)); ey=by-250-int(L*np.cos(ang))
    dr.line([(vx+60,by-250),(ex,ey)],fill=(96,110,70),width=6); dr.ellipse([ex-22,ey-12,ex+22,ey+12],fill=(120,138,86))
img.save(sys.argv[3],quality=92)
