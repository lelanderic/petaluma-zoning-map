import numpy as np, json
from PIL import Image, ImageDraw, ImageChops
from scipy import ndimage as ndi
ZONES=json.load(open('zones_order.json'))
G=json.load(open('georef.json')); S,ox,oy=G['S'],G['ox'],G['oy']
X0,Y0=6365751.8,1865556.9; W,H=3300,2550; GW,GH=2200,1700; F=W/GW
D=json.load(open('/home/claude/work/gisdata/petaluma_gis.json'))
zone=np.load('zone_final.npy'); pid=np.load('pid.npy'); pgp=np.load('pgp.npy'); city=np.load('city.npy'); ov=np.load('ov.npz')
T=lambda p:(ox+(p[0]-X0)/S,oy+(Y0-p[1])/S)
def poly(img,rings,val):
    if not rings: return
    if len(rings)==1: ImageDraw.Draw(img).polygon([T(p) for p in rings[0]],fill=val); return
    m=Image.new('1',img.size,0)
    for r in rings:
        t=Image.new('1',img.size,0); ImageDraw.Draw(t).polygon([T(p) for p in r],fill=1); m=ImageChops.logical_xor(m,t)
    img.paste(val,mask=m)
pud=Image.new('L',(W,H),0)
for i,f in enumerate(D['pud']): poly(pud,f['g'],i+1)
pud=np.array(pud)
gp=pgp[pid]
d,(iy,ix)=ndi.distance_transform_edt(gp==0,return_indices=True); f=(gp==0)&(d<=6); gp[f]=gp[iy[f],ix[f]]
# changed since first reading: PCD -> CI-BP parcels
ch=[c for c in json.load(open('changed.json')) if c[1]=='PCD' and c[2]=='CI-BP']
chm=np.isin(pid,[c[0] for c in ch])
ys,xs=np.where(chm); S2=S*S/43560
names=json.load(open('/home/claude/work/gis/pudn.json'))
from collections import Counter
print('changed parcels',[(c[0],round(c[3]*S2,2)) for c in ch],'total ac',round(chm.sum()*S2,1),'old PUD layer names there',Counter(names[p-1][0] for p in pud[chm] if p).most_common(3),'centroid sp',int(X0+(xs.mean()-ox)*S),int(Y0-(ys.mean()-oy)*S))
bits=np.zeros((H,W),np.uint8)
for b,k in enumerate(['m100','m500','mh','ms','mf','mt']): bits|=(ov[k]&city).astype(np.uint8)<<b
bits[(bits&1>0)&(bits&2>0)]&=np.uint8(255-2)
bits|=(chm.astype(np.uint8)<<6)
yc=np.minimum(((np.arange(GH)+0.5)*F).astype(int),H-1); xc=np.minimum(((np.arange(GW)+0.5)*F).astype(int),W-1)
def samp(a,prefer=True):
    o=a[np.ix_(yc,xc)].copy()
    if prefer:
        for dy,dx in((0,1),(1,0),(0,-1),(-1,0)):
            b=a[np.ix_(np.clip(yc+dy,0,H-1),np.clip(xc+dx,0,W-1))]; m=o==0; o[m]=b[m]
    return o
g=np.zeros((GH,GW,3),np.uint8); g[...,0]=samp(zone)*6; g[...,1]=samp(bits,False)*2; g[...,2]=samp(city.astype(np.uint8),False)*255
Image.fromarray(g).save('grid.png',optimize=True)
g2=np.zeros((GH,GW,3),np.uint8); g2[...,0]=samp(gp)*7; g2[...,1]=samp(pud)
Image.fromarray(g2).save('gp.png',optimize=True)
# base image: sheet 2.A with furniture painted out
base=np.array(Image.open('t-3.png').convert('RGB'))
cd=ndi.binary_dilation(city,np.ones((21,21),bool))
furn=np.zeros((H,W),bool); furn[:2140,:820]=True; furn[0:600,1960:]=True; furn[2150:,:1500]=True; furn[2360:,:]=True
base[furn&~cd]=240
Image.fromarray(base).save('base.webp','WEBP',quality=90,method=6)
Image.fromarray(base).resize((1100,850)).save('render/base_small.png')
import os; print({f:os.path.getsize(f)//1024 for f in ('grid.png','gp.png','base.webp')})
ys,xs=np.where(city); print('city bbox',xs.min(),xs.max(),ys.min(),ys.max())
tot=(zone>0).sum(); print('zoned share of city px',tot/city.sum())
