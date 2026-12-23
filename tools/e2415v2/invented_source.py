"""Disposable binding only. No corpus, production release or production output."""
import sys,json,io,hashlib
from pathlib import Path
from PIL import Image,ImageDraw
from environ02 import require
HERE=Path(__file__).resolve().parent
require(HERE.name=='synthetic-only' and HERE==Path.cwd().resolve() and not (HERE/'blue_identity.py').exists())
DEST=HERE/'artifacts'
def credentials():
    return json.loads((HERE/'runtime.json').read_bytes())

def jpeg(k,width=360,sample=2):
    x=Image.new('RGB',(width,550+k%6),(239,224,180))
    ImageDraw.Draw(x).rectangle((8,14,20+k*3,20+7*k),fill=(19,42,162))
    buf=io.BytesIO()
    x.save(buf,format='JPEG',quality=75,subsampling=sample)
    return buf.getvalue()

def index():
    t=json.loads((HERE/'layout.json').read_bytes())
    return t['order'],t['roster']

def bytes_for(p):
    order,r=index()
    require(p in order)
    return jpeg(order.index(p))

def records():
    order,_=index()
    masks={}
    rec=[]
    for k,p in enumerate(order):
        masks[p]={}
        for w in ('IT','ZL'):
            n=12+(k+int(w=='ZL'))%5
            m=[1,'uncertain',n,[i for i in range(n) if i not in (1,2)],0]
            d=[2,'interruption',7,[],1]
            masks[p][w]=[m,d]
            rec.extend([(w,p,d,[]),(w,p,m,['a'+chr(97+(k+i)%12)+'x'*(2+i%4) for i in m[3]])])
    return masks,rec

def tokens(order):
    m,r=records()
    return m,r

def check_coverage(v):
    require(v==json.loads((HERE/'coverage.json').read_bytes()))

def write():
    roster={}
    for k in range(56):
        i=k//2
        n=i+5001
        s=i//2 if i<18 else i-9
        p='f'+str(n)+'rv'[k%2]
        roster[p]=dict(leaf=n,sheet='unit'+str(s),quire='batch'+str(s%7),split='validation' if s%2 else 'train',
                       hand=str(1+i%2),variety='AB'[i%2],height=550+k%6,digest=hashlib.sha256(jpeg(k)).hexdigest(),
                       flag=(s<3 or 9<=s<=13) and k%2==1,IT=10+k%5,ZL=10+(k+1)%5)
    (HERE/'layout.json').write_text(json.dumps(dict(order=list(roster),roster=roster)))
    import blue_channels as c
    order=list(roster)
    rec=records()
    data=c.document(('IT','ZL'),order,[{k:roster[p][k] for k in ('leaf','sheet','quire','split','hand','variety')} for p in order[::2]],*rec)
    (HERE/'coverage.json').write_text(json.dumps({w:c.coverage(x) for w,x in data.items()}))
