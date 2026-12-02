import numpy as np, json
from PIL import Image
ZONES=json.load(open('zones_order.json'))
cols=json.load(open('/home/claude/work/cols.json'))
im=np.array(Image.open('t-2.png').convert('RGB')).astype(np.int16)
H,W,_=im.shape
best=np.zeros((H,W),np.uint8); bd=np.full((H,W),999,np.int16)
for i,z in enumerate(ZONES):
    if z=='CS-PK': continue
    d=np.abs(im-np.array(cols[z])).max(2)
    m=d<bd; bd[m]=d[m]; best[m]=i+1
thr=np.full((H,W),12); thr[best==ZONES.index('D4-TD')+1]=3; thr[best==ZONES.index('CI-IND')+1]=6; thr[best==ZONES.index('D2-RAIL')+1]=6
cls=np.where(bd<=thr,best,0).astype(np.uint8)
np.save('cls_px.npy',cls); print('classified px',(cls>0).sum())
