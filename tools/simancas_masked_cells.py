"""Image-only classifier on the period f.1r. Grade labels never enter held features."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json,random
import cv2
import numpy as np
from PIL import Image

ROOT=Path('cache/dec04-source')
# Horizontal centers and vertical band centers on a 1445-wide derivative
# of the cipher-only portion of f.1r. Guides are physical, not reader input.
GROUPS=[
 ([63,128,195,260,336],131),([456,529,611,691,777],127),([944,1000,1076,1170,1270],115),
 ([94,169,238,317,395],268),([515,610,685,756,847],260),([974,1046,1129,1225,1333],260),
 ([65,139,214,286,378],452),([540,650,734,800,870],444),([980,1048,1137,1211,1331],437),
 ([86,176,263,358,442],624),([570,652,728,811,869],617),([991,1074,1148,1235,1340],613),
 ([62,165,263,355,455],802),([581,671,748,830,902],812),([1006,1090,1161,1231,1324],811),
 ([50,139,238,333,454],980),([590,670,746,843,930],982),([1026,1105,1188,1266,1343],985),
 ([82,176,265,351,451],1124)]
BASES='B C D F G H J L M N P QU R S T V X Y Z'.split()
VOWELS='aeiou'

def tight(mask):
    y,x=np.where(mask)
    return mask[y.min():y.max()+1,x.min():x.max()+1] if len(y) else np.zeros((1,1),np.uint8)

def thumb(mask):
    a=tight(mask);h,w=a.shape;k=28/max(h,w)
    b=cv2.resize(a.astype(np.float32),(max(1,round(w*k)),max(1,round(h*k))),interpolation=cv2.INTER_AREA)
    frame=np.zeros((32,32),np.float32);y=(32-len(b))//2;x=(32-b.shape[1])//2
    frame[y:y+len(b),x:x+b.shape[1]]=b
    return frame

def encode(bitmap):
    n,l,stats,cent=cv2.connectedComponentsWithStats(bitmap.astype(np.uint8),8)
    components=sorted(range(1,n),key=lambda i:stats[i,4],reverse=True)
    if not components:return None
    base=components[0];bx,by,bw,bh,area=stats[base]
    if area<12 or area>470 or bw>53 or bh>44:return None
    marks=[]
    for i in components[1:]:
        x,y,w,h,pixels=stats[i]
        if pixels<4 or pixels>area*.9:continue
        dx,dy=cent[i]-cent[base]
        if abs(dx)>bw/2+17 or abs(dy)>bh/2+15:continue
        if dy>=bh*.30 and w>=2*h:marks.append('o')
        elif dx<0 and x+w<=bx+2 and abs(dy)<=bh*.65:marks.append('u')
        elif dy<0 and y+h<=by+2:marks.append('i')
        elif dy>0 and y>=by+bh-2:marks.append('a')
        else:marks.append('?')
    vowel='e' if not marks else marks[0] if len(marks)==1 and marks[0]!='?' else None
    return thumb(l==base),vowel,thumb(bitmap)

def nearest(im,training,index,part):
    distances=[(float(np.mean((im-vector[index])**2)),name[part] if part is not None else name)
               for name,vector in training if vector is not None]
    best=min(a for a,_ in distances)
    names={name for a,name in distances if abs(a-best)<1e-10}
    return names.pop() if len(names)==1 else None

def main(*,original=False):
    # The coordinates were measured on the 1470-pixel derivative. Keep the
    # first, misregistered rendering reproducible for the audit.
    size=(1445,1231) if original else (1470,1252)
    pad=24 if original else 30
    page=Image.open(next(ROOT.glob('*f1r.jpg'))).convert('L').crop((375,1800,2700,3780)).resize(size)
    train=[];held=[];grades={}
    for row,(cols,y) in enumerate(GROUPS):
        j=int.from_bytes(sha256(('simancas-20261204/'+str(row)).encode()).digest()[:8],'big')%5
        for i,x in enumerate(cols):
            gray=np.asarray(page.crop((x-31,y-pad,x+31,y+pad+1)))
            med=float(np.median(gray)); bitmap=tight(gray<min(137,med-56))
            key=(BASES[row],VOWELS[i])
            if i==j:
                h=sha256(bitmap.tobytes()+str(bitmap.shape).encode()).hexdigest()
                held.append((h,bitmap));grades[h]=key
            else:train.append((key,encode(bitmap)))
    random.Random(1547).shuffle(held)
    checks=[]
    for handle,ink in held:
        v=encode(ink)
        c=nearest(v[0],train,0,0) if v else None
        vowel=v[1] if v else None
        atomic=nearest(v[2],train,2,None) if v else None
        checks.append((handle,c,vowel,atomic))
    rows=[]
    for h,c,v,atomic in checks:
        gold=grades[h]
        rows.append(dict(gold=gold,base=c,vowel=v,atomic=atomic,
                         proposed=(c,v) if c and v else None))
    def outcome(call,gold):return 'abstain' if call is None else 'correct' if call==gold else 'wrong'
    counts={k:Counter() for k in ('base','vowel','combined','atomic','wrong_shift')}
    for r in rows:
        c,v=r['gold'];est=r['vowel']
        for k,call,g in [('base',r['base'],c),('vowel',est,v),('combined',r['proposed'],(c,v)),('atomic',r['atomic'],(c,v)),
                         ('wrong_shift',(r['base'],VOWELS[(VOWELS.index(est)+1)%5]) if r['proposed'] else None,(c,v))]:
            counts[k][outcome(call,g)]+=1
    name='simancas_cells' if original else 'simancas_cells_geometry_corrected'
    Path('results/preparation/'+name+'.json').write_text(json.dumps(dict(counts=counts,rows=rows),indent=2)+'\n')
    print(counts)


if __name__=='__main__':main()
