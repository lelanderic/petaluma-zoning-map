import numpy as np, json, cv2
from PIL import Image
from scipy import ndimage as ndi
from collections import Counter
p3=np.array(Image.open('t-4.png').convert('RGB')).astype(np.int16)
H,W,_=p3.shape; city=np.load('city.npy')
G=json.load(open('georef.json')); S,ox,oy=G['S'],G['ox'],G['oy']
def disk(r):
    y,x=np.ogrid[-r:r+1,-r:r+1]; return x*x+y*y<=r*r
def old2new(x,y): return (ox+(x-458)*11.65/S, oy+(y-62)*11.65/S)
furn=np.zeros((H,W),bool); furn[:,:820]=True; furn[0:600,1960:]=True; furn[2370:,:]=True
R,Gc,B=p3[...,0],p3[...,1],p3[...,2]
def near(c,t): return (np.abs(p3-np.array(c)).max(2)<=t)&~furn
f100=near((112,160,232),24)
f500=near((124,240,210),30)
hist=near((0,34,112),32)
brown=(R>Gc+25)&(Gc>B+15)&(R>100)&(R<220)&~furn
gdot=near((36,110,6),32)
print({k:int(v.sum()) for k,v in dict(f100=f100,f500=f500,hist=hist,brown=brown,gdot=gdot).items()})
m100=ndi.binary_opening(ndi.binary_closing(f100,disk(6)),disk(2))
m500=ndi.binary_opening(ndi.binary_closing(f500,disk(6)),disk(2))
def fill(mask,r=2):
    d=ndi.binary_dilation(mask,disk(r)); f=ndi.binary_fill_holes(d); return ndi.binary_erosion(f,disk(r))|mask
def keep(m,minsz):
    lab,n=ndi.label(m); sz=ndi.sum(m,lab,range(1,n+1)); print('   comps',sorted([int(s) for s in sz if s>=minsz],reverse=True)); return np.isin(lab,[i+1 for i,s in enumerate(sz) if s>=minsz])
print('hist'); mh=keep(fill(hist),60)
print('smh'); ms=keep(fill(ndi.binary_closing(brown,disk(3))),900)
dg=(p3.max(2)<100)&(p3.max(2)>45)&((p3.max(2)-p3.min(2))<12)
lab,n=ndi.label(ndi.binary_dilation(dg,disk(1)))
ys,xs=np.where(gdot); print('gdot bbox',xs.min(),xs.max(),ys.min(),ys.max())
sub=np.zeros((H,W),bool); sub[ys.min()-60:ys.max()+60,xs.min()-60:xs.max()+60]=True
ids=Counter(lab[sub&(lab>0)]).most_common(3); fo=lab==ids[0][0]; mf=ndi.binary_fill_holes(fo); print('fair area',int(mf.sum()),ids)
blk=p3.max(2)<50
x0,y0=old2new(1540,1440); x1,y1=old2new(1660,1580)
sub=np.zeros((H,W),bool); sub[int(y0):int(y1),int(x0):int(x1)]=True
lab,n=ndi.label(blk&sub); sz=ndi.sum(blk&sub,lab,range(1,n+1)); print('t6o comps',[int(s) for s in sz if s>50], (int(x0),int(y0),int(x1),int(y1)))
to=np.isin(lab,[i+1 for i,s in enumerate(sz) if s>150]); mt=ndi.binary_fill_holes(ndi.binary_dilation(to,disk(1))); print('t6o area',int(mt.sum()))
# landmark stars: template from the legend star
b=(p3.max(2)<70).astype(np.uint8)*255
leg=b[900:1700,0:820]
lab,n=ndi.label(leg>0); best=None
for i,sl in enumerate(ndi.find_objects(lab)):
    h,w=sl[0].stop-sl[0].start,sl[1].stop-sl[1].start; a=(lab[sl]==i+1).sum()
    if 18<=h<=40 and abs(h-w)<=4 and 0.3<a/(h*w)<0.6 and sl[1].start<250:
        best=(sl,a,h,w); print('legend star cand',sl,a,h,w)
stars=[]
if best:
    sl=best[0]; tpl=leg[sl[0].start-2:sl[0].stop+2,sl[1].start-2:sl[1].stop+2]
    res=cv2.matchTemplate(b,tpl,cv2.TM_CCOEFF_NORMED)
    pk=(res>=0.72)&(res==ndi.maximum_filter(res,size=15))
    th,tw=tpl.shape
    for y,x in zip(*np.where(pk)):
        cx,cy=x+tw/2,y+th/2
        if cx>820 and city[int(cy),int(cx)]: stars.append((float(cx),float(cy)))
print('stars',len(stars))
json.dump(stars,open('stars.json','w'))
np.savez_compressed('ov.npz',m100=m100&city,m500=m500&city,mh=mh&city,ms=ms&city,mf=mf&city,mt=mt&city)
vis=np.full((H,W,3),255,np.uint8); vis[city]=[235,235,235]
vis[m500&city]=[150,235,215]; vis[m100&city]=[130,170,235]; vis[mh]=[60,80,160]; vis[ms]=[170,120,60]; vis[mf]=[60,140,40]; vis[mt]=[0,0,0]
for cx,cy in stars: vis[int(cy)-5:int(cy)+5,int(cx)-5:int(cx)+5]=[255,0,0]
Image.fromarray(vis).crop((700,200,3150,2330)).resize((1100,957)).save('render/ov.png')
