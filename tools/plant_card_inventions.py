"""In-memory packaging and leakage tests only. No file reader, endpoint or grading key."""
from dataclasses import dataclass,replace
from io import BytesIO
from random import Random
import sys,struct,zlib
from PIL import Image,ImageDraw,PngImagePlugin

SIZE=384
WHITE=(255,255,255)
STATES=('several','visible contrary','uncertain','obscured','no plant')

@dataclass(frozen=True)
class Panel:
    block:int
    panel:int
    page:object
    roi:tuple
    forbidden:tuple
    certified:bool
    fold:int

def require(ok):
    if not ok:
        raise ValueError('unqualified panel')

def chunks(data):
    assert data[:8]==b'\x89PNG\r\n\x1a\n'
    pos=8
    types=[]
    while pos<len(data):
        n,tag=struct.unpack('>I4s',data[pos:pos+8])
        end=pos+8+n
        assert zlib.crc32(data[pos+4:end])==int.from_bytes(data[end:end+4],'big')
        types.append(tag)
        pos=end+4
    assert pos==len(data) and types[0]==b'IHDR' and types[-1]==b'IEND'
    assert types[1:-1] and set(types[1:-1])=={b'IDAT'}
    return types

def raster(p):
    x,y,right,bottom=p.roi
    require(p.certified is True and p.page.mode=='RGB' and p.page.getexif().get(274,1)==1)
    require(0<=x<right<=p.page.width and 0<=y<bottom<=p.page.height)
    for a,b,c,d in p.forbidden:
        require(0<=a<c<=p.page.width and 0<=b<d<=p.page.height)
        require(right<=a or x>=c or bottom<=b or y>=d)
    # Restrict pixels BEFORE resampling. No filename, palette, ancillary chunks or source metadata.
    part=p.page.crop(p.roi)
    w,h=part.size
    for edge in ((0,0,w,2),(0,h-2,w,h),(0,0,2,h),(w-2,0,w,h)):
        require(part.crop(edge).getextrema()==((255,255),)*3)
    scale=(SIZE-16)/max(w,h)
    u,v=round(w*scale),round(h*scale)
    require(min(u,v)>=32 and abs(u*h-w*v)<=(w+h)/2)
    out=Image.new('RGB',(SIZE,SIZE),WHITE)
    out.paste(part.resize((u,v),Image.Resampling.LANCZOS),((SIZE-u)//2,(SIZE-v)//2))
    buf=BytesIO()
    out.save(buf,format='PNG')
    data=buf.getvalue()
    chunks(data)
    return data

def pack(panels,rng):
    # Deterministic randomization only for an invented reproducibility fixture.
    cases=list(panels)
    rng.shuffle(cases)
    bridge={}
    observer={}
    blocks={}
    used=set()
    for p in cases:
        require(blocks.setdefault(p.block,p.fold)==p.fold)
        key=p.block,p.panel
        require(key not in used)
        used.add(key)
        filename='%032x.png'%rng.getrandbits(128)
        require(filename not in bridge)
        observer[filename]=raster(p)
        bridge[filename]=key
    return observer,bridge

def invented(canary):
    raw=Image.new('RGB',(340,280),WHITE)
    g=ImageDraw.Draw(raw)
    g.rectangle((0,230,339,279),fill='gray')
    g.text((12,236),canary,fill='red')
    g.ellipse((24,35,138,149),outline='black',width=3)
    g.rectangle((75,154,82,202),fill='lime')
    g.rectangle((187,36,288,133),outline='green',width=5)
    # Central missing strip, no ground-truth inference inside packer.
    g.rectangle((172,68,310,90),fill='gray')
    aux=PngImagePlugin.PngInfo()
    aux.add_text('Comment',canary)
    stream=BytesIO()
    raw.save(stream,'PNG',pnginfo=aux)
    im=Image.open(BytesIO(stream.getvalue()))
    im.load()
    assert im.info['Comment']==canary
    box=[(10,15,155,225),(170,15,320,225)]
    panels=[Panel(1,j,im,box[j],((0,230,340,280),box[1-j]),True,1) for j in (0,1)]
    for n in (2,3,4):
        page=Image.new('RGB',(240,120),WHITE)
        d=ImageDraw.Draw(page)
        d.rectangle((40,40,140,80),outline='black',width=n)
        panels.append(Panel(n,0,page,(0,0,240,120),(),True,n%2))
    return panels

def check():
    orig=invented('SECRET_111')
    changed=invented('SECRET_222')
    assert orig[0].page.tobytes()!=changed[0].page.tobytes()
    a,k=pack(orig,Random(72))
    assert (a,k)==pack(changed,Random(72))
    b,j=pack(orig,Random(73))
    assert set(a).isdisjoint(b) and list(k.values())!=list(j.values())
    assert sorted(a.values())==sorted(b.values()) # image linkage still possible
    assert len(a)==5 and len(set(x[0] for x in k.values()))==4
    for fn,data in a.items():
        assert len(fn)==36 and b'SECRET' not in data and b'Comment' not in data
        im=Image.open(BytesIO(data))
        assert not im.info and im.size==(SIZE,SIZE)
        if k[fn]==(1,0):
            # Width and height of an invented circle agree within pixel rounding.
            pts=[(x,y) for x in range(SIZE) for y in range(SIZE) if max(im.getpixel((x,y)))<64]
            xs,ys=zip(*pts)
            assert abs(max(xs)-min(xs)-max(ys)+min(ys))<=2
        if k[fn]==(1,1):
            assert im.getpixel((SIZE//2,119))==(128,128,128)
    other=orig[0].page.copy()
    ImageDraw.Draw(other).rectangle((178,50,260,75),fill='blue')
    assert raster(orig[0])==raster(replace(orig[0],page=other))
    for bad in [[orig[0],orig[0]],[orig[0],replace(orig[1],fold=0)],
                [replace(orig[0],certified=False)],[replace(orig[0],roi=(0,0,155,261))],
                [replace(orig[0],roi=(24,15,155,225))],[replace(orig[0],roi=(0,0,321,225))]]:
        try:
            pack(bad,Random(1))
        except ValueError:
            continue
        raise AssertionError
    assert len(set(STATES))==5 and not set(('uncertain','obscured','no plant'))&set(STATES[:2])
    print('inventions only, 5 cards, 4 blocks, 2 orders, 6 refusals, canaries and geometry passed')

if __name__=='__main__':
    if not __debug__ or sys.argv[1:]:
        raise SystemExit(2)
    check()
