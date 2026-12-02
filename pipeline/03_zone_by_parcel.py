import numpy as np, json
from PIL import Image, ImageDraw, ImageChops
from scipy import ndimage as ndi
ZONES=['R-VLR','R-RLD','R-RDIV','R-RMD','R-RHD','R-MH','MU-MC','MU-NC','MU-SD','MU-DT','MU-UC','CI-NC','CI-CC','CI-BP','CI-MKR','CI-IND','CI-AG','P-PSP','P-ED','P-PK','P-OS','P-US','P-FW','PUD','PCD','T4-NC','T5-TC','T6-UC','T6-CORE','T6-ST','D1-AGS','D2-RAIL','D3-RDI','D4-TD','CS-PK','CS-PSP']
json.dump(ZONES,open('zones_order.json','w'))
G=json.load(open('georef.json')); S,ox,oy=G['S'],G['ox'],G['oy']
X0,Y0=6365751.8,1865556.9; W,H=3300,2550
D=json.load(open('/home/claude/work/gisdata/petaluma_gis.json'))
T=lambda p:(ox+(p[0]-X0)/S,oy+(Y0-p[1])/S)
def poly(img,rings,val):
    if not rings: return
    if len(rings)==1: ImageDraw.Draw(img).polygon([T(p) for p in rings[0]],fill=val); return
    m=Image.new('1',img.size,0)
    for r in rings:
        t=Image.new('1',img.size,0); ImageDraw.Draw(t).polygon([T(p) for p in r],fill=1); m=ImageChops.logical_xor(m,t)
    img.paste(val,mask=m)
# city mask
ci=Image.new('L',(W,H),0)
for f in D['city']: poly(ci,f['g'],1)
city=ndi.binary_dilation(np.array(ci)>0,np.ones((5,5),bool))
np.save('city.npy',city)
# parcels
pid=Image.new('I',(W,H),0); pgp=[0]; n=0
for k in sorted(D['gp'],key=lambda k:-len(D['gp'][k])):
    if int(k)==55: continue
    for rings in D['gp'][k]:
        n+=1; poly(pid,rings,n); pgp.append(int(k)-31)
pid=np.array(pid).astype(np.int32); pgp=np.array(pgp,np.uint8)
print('parcels',n,'covered px share of city',(pid[city]>0).mean())
# CPSP mask warped from first-reading frame (S=11.65, origin 458,62)
old=np.load('/home/claude/work/cpsp.npy')
yy,xx=np.mgrid[0:H,0:W]
Xf=X0+(xx-ox)*S; Yf=Y0-(yy-oy)*S
oxp=np.round(458+(Xf-X0)/11.65).astype(int); oyp=np.round(62+(Y0-Yf)/11.65).astype(int)
ok=(oxp>=0)&(oxp<3300)&(oyp>=0)&(oyp<2550)
cpsp=np.zeros((H,W),bool); cpsp[ok]=old[oyp[ok],oxp[ok]]
np.save('cpsp.npy',cpsp); np.save('oldmap_idx.npy',np.stack([oyp,oxp,ok.astype(int)]))
cls=np.load('cls_px.npy').copy()
SM=[ZONES.index(z)+1 for z in ('T4-NC','T5-TC','T6-UC','T6-CORE','T6-ST','D1-AGS','D2-RAIL','D3-RDI','D4-TD','CS-PSP')]
cpd=ndi.binary_dilation(cpsp,np.ones((13,13),bool))
cls[np.isin(cls,SM)&~cpd]=0
cls[~city]=0
pk=ZONES.index('P-PK')+1; cls[(cls==pk)&cpsp]=ZONES.index('CS-PK')+1
# votes
NZ=len(ZONES)+1
key=pid.astype(np.int64)*NZ+cls
cnt=np.bincount(key.ravel(),minlength=(n+1)*NZ).reshape(n+1,NZ)
tot=cnt[:,1:].sum(1); maj=cnt[:,1:].argmax(1)+1; share=np.where(tot>0,cnt[:,1:].max(1)/np.maximum(tot,1),0)
area=cnt.sum(1)
pure=(tot>=3)&(share>=0.8); pure[0]=False
inc=np.bincount(pid[city].ravel(),minlength=n+1)>0; print('parcels in city',inc[1:].sum(),'of which no colour',(inc&(tot<3))[1:].sum()); print('parcels pure',pure.sum(),'mixed',((tot>=3)&~pure)[1:].sum(),'no visible colour',(tot<3)[1:].sum())
pz=np.where(pure,maj,0).astype(np.uint8)
zone=pz[pid]
rest=zone==0
zone[rest]=cls[rest]
# fill small gaps (label text, antialiasing) inside non-pure parcels from nearest classified pixel
need=(zone==0)&(pid>0)&city
d,(iy,ix)=ndi.distance_transform_edt(zone==0,return_indices=True)
f=need&(d<=14); zone[f]=zone[iy[f],ix[f]]
# outside parcels: close hairline gaps only
d,(iy,ix)=ndi.distance_transform_edt(zone==0,return_indices=True)
im=np.array(Image.open('t-2.png').convert('RGB')); white=im.min(2)>=236
f=(zone==0)&city&(pid==0)&(d<=1.5)&~white; zone[f]=zone[iy[f],ix[f]]
np.save('zone_full.npy',zone); np.save('pid.npy',pid); np.save('pgp.npy',pgp); np.save('pz.npy',pz)
json.dump(dict(mixed=[int(i) for i in np.where((tot>=3)&~pure)[0]],nocol=[int(i) for i in np.where(tot<3)[0] if i]),open('parcel_flags.json','w'))
stats={z:int((zone==i+1).sum()) for i,z in enumerate(ZONES)}; json.dump(stats,open('stats.json','w'))
t=sum(stats.values()); print({z:round(100*v/t,2) for z,v in stats.items()})
# QA vs General Plan
meta=json.load(open('/home/claude/work/gis/gpmeta.json'))
imp=np.zeros(NZ,np.uint8)
alias={'T4-NC':'MU-NC','T6-UC':'MU-UC','CS-PK':'P-PK','CS-PSP':'P-PSP'}
for zi,c in enumerate(ZONES):
    if c=='T5-TC': imp[zi+1]=29; continue
    c2=alias.get(c,c)
    if c2 in meta['usual']: imp[zi+1]=meta['usual'].index(c2)+1
okp=pure&(imp[pz]>0)
agree=(imp[pz[okp]]==pgp[okp])
print('pure non-PD parcels',okp.sum(),'zone matches General Plan: %.2f%%'%(100*agree.mean()), 'by area %.2f%%'%(100*(area[okp]*agree).sum()/area[okp].sum()))
dis=np.where(okp)[0][~agree]
from collections import Counter
print(Counter((ZONES[pz[i]-1],meta['names'][pgp[i]-1]) for i in dis).most_common(15))
json.dump([int(i) for i in dis],open('gp_disagree.json','w'))
