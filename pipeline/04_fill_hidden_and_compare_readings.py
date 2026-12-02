import numpy as np, json
from scipy import ndimage as ndi
from collections import Counter
ZONES=json.load(open('zones_order.json')); NZ=len(ZONES)+1
pid=np.load('pid.npy'); pgp=np.load('pgp.npy'); pz=np.load('pz.npy'); city=np.load('city.npy'); cls=np.load('cls_px.npy'); cpsp=np.load('cpsp.npy')
n=len(pgp)-1
oyp,oxp,ok=np.load('oldmap_idx.npy'); ok=ok.astype(bool)
oldc=np.load('/home/claude/work/cls_full.npy')
old=np.zeros(pid.shape,np.uint8); old[ok]=oldc[oyp[ok],oxp[ok]]
old[old==37]=ZONES.index('P-FW')+1   # first-reading CS-FW
oldraw=np.zeros(pid.shape,np.uint8); oldraw[ok]=oldc[oyp[ok],oxp[ok]]
np.save('old_in_new.npy',old)
cnt=np.bincount((pid.astype(np.int64)*NZ+old).ravel(),minlength=(n+1)*NZ).reshape(n+1,NZ)
otot=cnt[:,1:].sum(1); omaj=cnt[:,1:].argmax(1)+1; oshare=np.where(otot>0,cnt[:,1:].max(1)/np.maximum(otot,1),0)
area=np.bincount(pid.ravel(),minlength=n+1)
incity=np.bincount(pid[city].ravel(),minlength=n+1)>0.5*np.maximum(area,1)
zone=np.load('zone_full.npy')
# nearest-neighbour guess per parcel from the step-2 fill
c2=np.bincount((pid.astype(np.int64)*NZ+zone).ravel(),minlength=(n+1)*NZ).reshape(n+1,NZ)
nmaj=c2[:,1:].argmax(1)+1; ntot=c2[:,1:].sum(1)
meta=json.load(open('/home/claude/work/gis/gpmeta.json'))
imp=np.zeros(NZ,np.uint8)
alias={'T4-NC':'MU-NC','T6-UC':'MU-UC','CS-PK':'P-PK','CS-PSP':'P-PSP'}
for zi,c in enumerate(ZONES):
    if c=='T5-TC': imp[zi+1]=29; continue
    c2n=alias.get(c,c)
    if c2n in meta['usual']: imp[zi+1]=meta['usual'].index(c2n)+1
hidden=np.where((pz==0)&incity)[0]; hidden=hidden[hidden>0]
vis=np.bincount((pid.astype(np.int64)*2+(cls>0)).ravel(),minlength=(n+1)*2).reshape(n+1,2)[:,1]
hid=[i for i in hidden if vis[i]<3]
src=Counter(); pz2=pz.copy()
for i in hid:
    o=omaj[i] if (otot[i]>=3 and oshare[i]>=0.6) else 0
    nn=nmaj[i] if ntot[i]>0 else 0
    if o and (o==nn or nn==0): pz2[i]=o; src['both agree' if nn else 'first reading only']+=1
    elif o and nn:
        if imp[o]==pgp[i] or ZONES[o-1] in('PUD','PCD'): pz2[i]=o; src['differ: kept first reading']+=1
        else: pz2[i]=nn; src['differ: took neighbour']+=1
    elif nn: pz2[i]=nn; src['neighbour only']+=1
print('label-hidden parcels',len(hid),dict(src))
zone2=zone.copy(); m=np.isin(pid,np.array(hid)); zone2[m]=pz2[pid[m]]
zone2[~city]=0
np.save('zone_final.npy',zone2); np.save('pz2.npy',pz2)
json.dump(dict(hidden=len(hid),src=dict(src)),open('hidden.json','w'))
stats={z:int((zone2==i+1).sum()) for i,z in enumerate(ZONES)}; json.dump(stats,open('stats.json','w'))
# ---------- differences between readings ----------
chg=[]
for i in range(1,n+1):
    if pz[i] and otot[i]>=6 and oshare[i]>=0.8 and omaj[i]!=pz[i] and incity[i] and vis[i]>=6:
        chg.append(i)
print('parcels whose zone differs between readings',len(chg))
c=Counter((ZONES[omaj[i]-1],ZONES[pz[i]-1]) for i in chg)
for k,v in c.most_common(30): print('  ',k,v,'parcels', int(sum(area[i] for i in chg if (ZONES[omaj[i]-1],ZONES[pz[i]-1])==k)*13.856**2/43560*10)/10,'acres')
json.dump([[int(i),ZONES[omaj[i]-1],ZONES[pz[i]-1],int(area[i])] for i in chg],open('changed.json','w'))
# non-parcel pixel diffs (e.g. river)
np_=(pid==0)&city&(zone2>0)&(old>0)&(zone2!=old)
print('non-parcel differing px',int(np_.sum()), Counter(zip(old[np_].tolist(),zone2[np_].tolist())).most_common(5))
fw=ZONES.index('P-FW')+1
print('first-reading CS-FW px now:',Counter(ZONES[z-1] if z else 'none' for z in zone2[(oldraw==37)].tolist()).most_common(4))
print('CS-PK px',int((zone2==ZONES.index("CS-PK")+1).sum()))
