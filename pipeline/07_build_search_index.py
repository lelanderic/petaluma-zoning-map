import numpy as np, json, re, base64, sys
from PIL import Image, ImageDraw, ImageChops
from scipy import ndimage as ndi
from collections import Counter, defaultdict
W2='/home/claude/work2/'
D=json.load(open(sys.argv[1]))
G=json.load(open(W2+'georef.json')); S,ox,oy=G['S'],G['ox'],G['oy']
X0,Y0=6365751.8,1865556.9; W,H=3300,2550
T=lambda p:(ox+(p[0]-X0)/S,oy+(Y0-p[1])/S)
ZONES=json.load(open(W2+'zones_order.json')); NZ=len(ZONES)+1
city=np.load(W2+'city.npy'); zone=np.load(W2+'zone_final.npy'); cls=np.load(W2+'cls_px.npy'); pidg=np.load(W2+'pid.npy'); pgp=np.load(W2+'pgp.npy')
gp=pgp[pidg]
ov=np.load(W2+'ov.npz')
bits=np.zeros((H,W),np.uint8)
for b,k in enumerate(['m100','m500','mh','ms','mf','mt']): bits|=(ov[k]&city).astype(np.uint8)<<b
bits[(bits&1>0)&(bits&2>0)]&=np.uint8(255-2)
ch=[c for c in json.load(open(W2+'changed.json')) if c[1]=='PCD' and c[2]=='CI-BP']
bits|=(np.isin(pidg,[c[0] for c in ch]).astype(np.uint8)<<6)
G0=json.load(open('/home/claude/work/gisdata/petaluma_gis.json'))
pud=Image.new('L',(W,H),0)
def poly(img,rings,val):
    if not rings: return
    if len(rings)==1: ImageDraw.Draw(img).polygon([T(p) for p in rings[0]],fill=val); return
    m=Image.new('1',img.size,0)
    for r in rings:
        t=Image.new('1',img.size,0); ImageDraw.Draw(t).polygon([T(p) for p in r],fill=1); m=ImageChops.logical_xor(m,t)
    img.paste(val,mask=m)
for i,f in enumerate(G0['pud']): poly(pud,f['g'],i+1)
pud=np.array(pud)
P=[p for p in D['parcels'] if p[2] and p[0]]
print('parcels with geometry',len(P))
idr=Image.new('I',(W,H),0)
order=sorted(range(len(P)),key=lambda i:-sum(len(r) for r in P[i][2]))   # big first so small ones stay on top
for i in order: poly(idr,P[i][2],i+1)
idr=np.array(idr).astype(np.int32); n=len(P)
area=np.bincount(idr.ravel(),minlength=n+1)
inc=np.bincount(idr[city].ravel(),minlength=n+1)
def table(a,k):
    return np.bincount((idr.astype(np.int64)*k+a).ravel(),minlength=(n+1)*k).reshape(n+1,k)
zt=table(zone,NZ)[:,1:]; ztot=zt.sum(1); zmaj=zt.argmax(1)+1; zshare=zt.max(1)/np.maximum(ztot,1)
vis=table((cls>0).astype(np.uint8),2)[:,1]
gt=table(gp,40)[:,1:]; gmaj=np.where(gt.sum(1)>0,gt.argmax(1)+1,0)
pt=table(pud,256); pmaj=np.where(pt[:,1:].max(1)>0.5*np.maximum(area,1),pt[:,1:].argmax(1)+1,0)
obits=np.zeros(n+1,np.uint8)
for b in range(7):
    c=table(((bits>>b)&1).astype(np.uint8),2)[:,1]
    obits|=((c>=np.maximum(2,0.15*area)).astype(np.uint8)<<b)
com=ndi.center_of_mass(np.ones_like(idr),idr,range(1,n+1))
def simplify(pts,eps):
    # Douglas-Peucker
    if len(pts)<4: return pts
    keep=np.zeros(len(pts),bool); keep[0]=keep[-1]=True; st=[(0,len(pts)-1)]
    while st:
        a,b=st.pop()
        if b<=a+1: continue
        p=pts[a+1:b]; va=pts[b]-pts[a]; L=np.hypot(*va)
        d=np.abs((p[:,0]-pts[a][0])*va[1]-(p[:,1]-pts[a][1])*va[0])/L if L>0 else np.hypot(*(p-pts[a]).T)
        k=d.argmax()
        if d[k]>eps: keep[a+1+k]=True; st+=[(a,a+1+k),(a+1+k,b)]
    return pts[keep]
out=dict(apn=[],x=[],y=[],z=[],gp=[],pud=[],ov=[],fl=[],ro=[],rn=[],bb=[])
coords=[]; newidx={}; skipped=Counter()
for i in range(1,n+1):
    apn,situs,rings=P[i-1]
    if area[i]==0:
        # sub-pixel parcel: sample at its first vertex
        x,y=T(rings[0][0]); xi,yi=int(round(x)),int(round(y))
        if not(0<=xi<W and 0<=yi<H and city[yi,xi]): skipped['outside']+=1; continue
        cx,cy=x,y; z=zone[yi,xi]; g=gp[yi,xi]; pu=pud[yi,xi]; o=bits[yi,xi]; fl=2 if cls[yi,xi]==0 else 0
    else:
        if inc[i]<0.5*area[i]: skipped['outside']+=1; continue
        cy,cx=com[i-1]; xi,yi=int(round(cx)),int(round(cy))
        if idr[yi,xi]!=i:
            ys,xs=np.where(idr[max(0,yi-200):yi+200,max(0,xi-200):xi+200]==i)
            if len(xs)==0: ys,xs=np.where(idr==i); offx=offy=0
            else: offx,offy=max(0,xi-200),max(0,yi-200)
            k=np.argmin((xs+offx-cx)**2+(ys+offy-cy)**2); cx,cy=float(xs[k]+offx)+0.5,float(ys[k]+offy)+0.5; xi,yi=int(cx),int(cy)
        z=zmaj[i] if ztot[i]>0 else 0; g=gmaj[i]; pu=pmaj[i]; o=obits[i]
        fl=2 if (vis[i]<3 or vis[i]<0.15*area[i]) else (1 if (ztot[i]>0 and zshare[i]<0.8) else 0)
    if z==0:
        sub=zone[max(0,yi-6):yi+7,max(0,xi-6):xi+7]; nzv=sub[sub>0]
        if len(nzv)==0: skipped['no zone']+=1; continue
        z=np.bincount(nzv).argmax(); fl=2
    newidx[i]=len(out['apn'])
    out['apn'].append(apn); out['x'].append(round(cx,1)); out['y'].append(round(cy,1)); out['z'].append(int(z)); out['gp'].append(int(g)); out['pud'].append(int(pu)); out['ov'].append(int(o)); out['fl'].append(int(fl))
    out['ro'].append(len(coords)//2); cnt=0; xs_=[];ys_=[]
    for r in sorted(rings,key=len,reverse=True)[:3]:
        pts=np.array([T(p) for p in r]); pts=simplify(pts,0.35)
        q=np.clip(np.round(pts*8),0,32767).astype(int)
        coords+=[-1,len(q)]; 
        for a,b in q: coords+=[int(a),int(b)]
        xs_+=list(pts[:,0]); ys_+=list(pts[:,1])
    out['rn'].append(len(coords)//2-out['ro'][-1])
    out['bb'].append([round(min(xs_)),round(min(ys_)),round(max(xs_)),round(max(ys_))])
print('kept',len(out['apn']),'skipped',dict(skipped),'flags',Counter(out['fl']))
# ---- addresses
def tc(s):
    s=re.sub(r'\s+',' ',s.strip()).title()
    s=re.sub(r"\b(Mc)([a-z])",lambda m:m.group(1)+m.group(2).upper(),s)
    return s.replace("'S","'s")
def clean(lab,unit):
    lab=re.sub(r'\s+',' ',lab.strip())
    if unit and lab.upper().endswith(' '+str(unit).strip().upper()): lab=lab[:-len(str(unit).strip())-1].strip()
    lab=re.sub(r'\s+#\s*\S+$','',lab)
    lab=re.sub(r'^(\d+\S*\s+.*?\b(?:St|Ave|Blvd|Dr|Ct|Ln|Way|Rd|Pl|Cir|Hwy|Ter|Pky|Pkwy|Sq|Aly|Trl|Loop|Row|Run|Walk|Path)(?:\s+[NSEW])?)\s+\S+$',r'\1',lab,flags=re.I)
    m=re.match(r'^(\d+[A-Za-z]?(?:\s+1/2)?)\s+(.+)$',lab)
    if not m: return None
    st=tc(m.group(2)); st=re.sub(r'\b(\d+)(St|Nd|Rd|Th)\b',lambda q:q.group(1)+q.group(2).lower(),st)
    return m.group(1),st
streets=defaultdict(dict); have=set(); miss=0
for lab,unit,x,y in D['addresses']:
    if not lab or x is None: continue
    px,py=T((x,y)); xi,yi=int(round(px)),int(round(py))
    if not(0<=xi<W and 0<=yi<H): continue
    pid_=idr[yi,xi]
    if pid_==0:
        sub=idr[max(0,yi-2):yi+3,max(0,xi-2):xi+3]; v=sub[sub>0]
        if len(v)==0: miss+=1; continue
        pid_=np.bincount(v).argmax()
    if pid_ not in newidx: continue
    m=clean(lab,unit)
    if not m: continue
    streets[m[1]].setdefault(m[0],newidx[pid_]); have.add(newidx[pid_])
na=sum(len(v) for v in streets.values())
added=0
for i in range(1,n+1):
    if i in newidx and newidx[i] not in have and P[i-1][1]:
        m=clean(P[i-1][1],None)
        if m and m[0]!='0':
            streets[m[1]].setdefault(m[0],newidx[i]); have.add(newidx[i]); added+=1
print('address entries',na,'+ from parcel situs',added,'streets',len(streets),'parcels with an address',len(have),'of',len(out['apn']),'address points off-parcel',miss)
out['st']={k:[x for num,idx in sorted(v.items(),key=lambda t:(int(re.match(r"\d+",t[0]).group()),t[0])) for x in (num,idx)] for k,v in sorted(streets.items())}
out['c']=base64.b64encode(np.array(coords,np.int16).tobytes()).decode()
s=json.dumps(out,separators=(',',':'))
open('parcels.json','w').write(s)
import gzip; print('bundle KB',len(s)//1024,'gzipped KB',len(gzip.compress(s.encode()))//1024)
print('sample',out['apn'][:3],list(out['st'].items())[100][0],list(out['st'].items())[100][1][:8])
