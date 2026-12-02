import numpy as np, json
from PIL import Image
from scipy import ndimage as ndi
im=np.array(Image.open('t-2.png').convert('RGB')).astype(np.int16)
blk=ndi.binary_dilation(im.max(2)<60,np.ones((3,3),bool))
D=json.load(open('/home/claude/work/gisdata/petaluma_gis.json'))
X0,Y0=6365751.8,1865556.9
pts=[]
for f in D['city']:
    for r in f['g']:
        r=np.array(r,float)
        for a,b in zip(r[:-1],r[1:]):
            n=max(1,int(np.hypot(*(b-a))/40))
            for t in np.linspace(0,1,n,endpoint=False): pts.append(a+(b-a)*t)
pts=np.array(pts); print(len(pts))
def score(S,ox,oy):
    x=np.round(ox+(pts[:,0]-X0)/S).astype(int); y=np.round(oy+(Y0-pts[:,1])/S).astype(int)
    ok=(x>=0)&(x<3300)&(y>=0)&(y<2550)
    return blk[y[ok],x[ok]].sum()/len(pts)
best=(0,)
for S in np.arange(13.4,14.3,0.02):
    for ox in range(690,760,3):
        for oy in range(215,285,3):
            v=score(S,ox,oy)
            if v>best[0]: best=(v,S,ox,oy)
print('coarse',best); _,S1,ox1,oy1=best
for S in np.arange(S1-0.02,S1+0.021,0.004):
    for ox in np.arange(ox1-3,ox1+3.1,0.5):
        for oy in np.arange(oy1-3,oy1+3.1,0.5):
            v=score(S,ox,oy)
            if v>best[0]: best=(v,S,ox,oy)
print('fine',best)
json.dump(dict(S=float(best[1]),ox=float(best[2]),oy=float(best[3])),open('georef.json','w'))
