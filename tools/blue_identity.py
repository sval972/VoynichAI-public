"""Archived derivative amendment. Header verification alone. No load/convert."""
from pathlib import Path
import sys,io,struct,hashlib,math
from collections import Counter
from PIL import Image
sys.path.insert(0,str(Path(__file__).resolve().parent))
import blue_scope as b
from blue_scope import need,ROOT
CENSUS='2a8b1a7ac69bfdd29636382f2b1a5662d0f2b008571b26a76448d244e9e1ff53'
OLD=set('f13v f14v f15r f15v f16v f18v f23v f2v f47v f49v f4v f51r f52v f53v f5r'.split())

def identity(blob,pin,height):
    need(hashlib.sha256(blob).hexdigest()==pin and blob[-2:]==b'\xff\xd9')
    f=io.BytesIO(blob)
    need(f.read(2)==b'\xff\xd8')
    layer=[]
    while True:
        x,k,n=struct.unpack('>BBH',f.read(4))
        need(x==255 and n>=2)
        body=f.read(n-2)
        need(len(body)==n-2)
        if k==218:
            need(layer and len(body)==4+2*body[0] and 1<=body[0]<=3)
            need(set(body[1:-3:2])<=set([1,2,3]) and len(set(body[1:-3:2]))==body[0])
            break
        if k in (192,194):
            need(not layer and n==17 and struct.unpack('>BHHB',body[:6])==(8,height,360,3))
            for a,c,t in struct.iter_unpack('BBB',body[6:]):
                need(a==1+len(layer) and 1<=c//16<=4 and 1<=c%16<=4 and t<=3)
                layer.append((a,c//16,c%16,t))
        else:need(k in (196,219,221,254) or 224<=k<=239)
    with Image.open(io.BytesIO(blob),formats=['JPEG']) as im:
        need(im.format=='JPEG' and im.mode=='RGB' and im.size==(360,height))
        need(im.bits==8 and im.layers==3 and im.layer==layer and all(x[-1] in im.quantization for x in layer))
    return tuple(layer)

def source():
    t=b.pinned('reports/blue/denominators.json',CENSUS)
    grants,design,roster,named=b.manifest()
    rows=t['roster']
    need(t['image_admission']=='STOP' and set(rows)==set(roster) and set(t['masks'])==set(named))
    need(all(all(rows[p][k]==v for k,v in rec.items()) for p,rec in roster.items()))
    need(t['decisions']==b.pairing(rows))
    pairs=sorted([int(n) for n,v in t['decisions'].items() if v=='pair'])
    faces=[f'f{n}{f}' for n in pairs for f in 'rv']
    need(len(pairs)==28 and set(faces)<=set(named) and len({rows[p]['sheet'] for p in faces})==19 and len({rows[p]['quire'] for p in faces})==7)
    for p in named:
        for w in ('IT','ZL'):
            need(rows[p][w]==sum(len(v[3]) for v in t['masks'][p][w]))
    return t,grants,design,named,faces

def get(p,named,height):
    need(p in named and b.re.fullmatch('f[1-9][0-9]?[rv]',p))
    path=ROOT/'data/images/flower_palette_feasibility'/(p+'.jpg')
    for v in (path,*path.parents):need(not v.lstat().st_file_attributes & 1024)
    need(path.is_file() and path.stat().st_nlink==1 and path.resolve()==path)
    blob=path.read_bytes()
    return blob,identity(blob,named[p][0],height)

def verify():
    t,_,_,named,faces=source()
    records=b.pinned(b.LEDGER,b.PIN)
    rows=t['roster']
    failures=set()
    structures=Counter()
    errors=[]
    for a in records:
        p=a['page']
        h=rows[p]['height']
        u,v=map(int,a['url'].split('/')[-4].split(',')[2:])
        residual=h*u-360*v
        need(math.isclose(residual/u,rows[p]['residual'],abs_tol=1e-10))
        if abs(residual)>u:failures.add(p)
        errors.append(abs(residual)/(360*v))
        structures[get(p,named,h)[1]]+=1
    need(failures==OLD and sum(p.endswith('v') for p in failures)==12)
    hit=set(faces)&failures
    need(len(hit)==len({p[:-1] for p in hit})==11 and sum(p.endswith('v') for p in hit)==9 and len({rows[p]['sheet'] for p in hit})==8)
    print('headers',structures,'max relative error',max(errors),'original failures',len(failures),'admitted',len(faces))

def test():
    f=io.BytesIO()
    Image.new('RGB',(360,557)).save(f,format='JPEG')
    blob=f.getvalue()
    pin=hashlib.sha256(blob).hexdigest()
    identity(blob,pin,557)
    j=blob.index(b'\xff\xc0')
    for v,h,k in [(blob,558,pin),(blob,557,'0'*64),(blob[:-2],557,None),
                  *[(blob[:j+i]+bytes([byte])+blob[j+i+1:],557,None) for i,byte in [(7,2),(4,12),(9,1),(10,4),(11,0),(12,8),(13,1)]]]:
        try:identity(v,k or hashlib.sha256(v).hexdigest(),h)
        except (ValueError,struct.error):continue
        raise AssertionError
    for p in ('../x','f1v'):
        try:get(p,{},557)
        except ValueError:continue
        raise AssertionError
    print('PASS')
if __name__=='__main__':
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode and ROOT==Path.cwd().resolve())
    op,=sys.argv[1:]
    {'test':test,'headers':verify}[op]()
