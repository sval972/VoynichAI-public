"""Recorded geometry and JPEG headers only. No decoding or alternative files."""
from pathlib import Path
import sys,hashlib,io,json
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
from PIL import Image
import blue_identity as src
from blue_scope import need,LEDGER,PIN,pinned
from PIL.JpegImagePlugin import zigzag_index

def tables(b):
    # Read DQT records before first scan and compare in natural order with Pillow.
    j=2
    q={}
    while True:
        need(b[j]==255)
        tag=b[j+1]
        n=int.from_bytes(b[j+2:j+4],'big')
        data=b[j+4:j+n+2]
        if tag==218:break
        if tag==219:
            while data:
                width=(data[0]>>4)+1
                k=data[0]&15
                need(width in (1,2) and len(data)>=1+64*width and k not in q)
                seq=[int.from_bytes(data[a:a+width],'big') for a in range(1,1+64*width,width)]
                q[k]=[seq[i] for i in zigzag_index]
                data=data[1+64*width:]
        j+=2+n
    with Image.open(io.BytesIO(b),formats=['JPEG']) as im:
        need(q==im.quantization and set(q)=={0,1})
    return hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def run():
    t,_,_,named,faces=src.source()
    data=[]
    for a in pinned(LEDGER,PIN):
        p=a['page']
        r=t['roster'][p]
        height=r['height']
        blob,layer=src.get(p,named,height)
        need(layer==((1,2,2,0),(2,1,1,1),(3,1,1,1)))
        key=tables(blob)
        w,h=map(int,a['url'].split('/')[-4].split(',')[2:])
        lo,rem=divmod(360*h,w)
        hi=lo+int(rem>0)
        status='exact' if lo==height==hi else 'floor' if height==lo else 'ceil' if height==hi else 'outside'
        need((p in src.OLD)==(abs(height*w-360*h)>w))
        need((status=='outside')==((p in src.OLD) or (rem==0 and abs(height-lo)==1)))
        data.append((key,status,p in faces,r['sheet'],p[-1],height-lo))
    for v in [data,[x for x in data if x[2]]]:
        print(len(v),Counter(x[1] for x in v),Counter(x[-1] for x in v))
        bad={t['roster'][p]['sheet'] for p in src.OLD if len(v)==79 or p in faces}
        print('bad sheets',len(bad),'strata',Counter((x[3] in bad,x[4],x[1]) for x in v))
        for key in sorted({x[0] for x in v}):
            d=[x for x in v if x[0]==key]
            print(key,len(d),'sheets',len({x[3] for x in d}),Counter((x[3] in bad,x[4]) for x in d))
if __name__=='__main__':run()
