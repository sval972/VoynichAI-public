"""Bounded E1170 source/view/count driver; no legacy worker/verifier execution."""
from pathlib import Path
import sys,json,gzip,hashlib,time,urllib.request,urllib.error
from datetime import datetime,timezone
from PIL import Image
import numpy as np
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from src.statistics import illustration_capacity as u

OUT='results/E1170'
REG='data/metadata/E1170_preregistration.json'
SOURCES={
'ZL_EVA':('results/E1155/v1/ZL_EVA/length_frame.json.gz','7a9ba663f3a1878c47ea1d3cc66a1c4a255b382992871a8ab36138b68b801635'),
'IT_EVA':('results/E1155/v1/IT_EVA/length_frame.json.gz','a7d88ad850623b5fe98f4e27ef373147498b8caec6fcd2152a553f68995b1a69')}
def load(p):return json.loads((R/p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256((R/p).read_bytes()).hexdigest()
def write(p,d):
    dest=R/p;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('x',encoding='utf8') as f:json.dump(d,f,indent=2);f.write('\n')
def gzwrite(p,d):
    dest=R/p;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as f:f.write(gzip.compress(json.dumps(d,sort_keys=True).encode(),mtime=0))
def bindings_check(d):
    for p,h in d.items():assert sha(p)==h,p
def authorize():
    reg=load(REG);bindings_check(reg['bindings']);assert reg['count_sources']=={v:list(s) for v,s in SOURCES.items()}
    return reg
def budget():assert sum(p.stat().st_size for p in (R/OUT).rglob('*') if p.is_file())<=128*1024**2

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl):raise urllib.error.HTTPError(req.full_url,code,'Unfollowedredirect',headers,fp)
def acquire(page,n):
    reg=authorize();assert page in u.PAGES and n in (1,2);assert not (R/f'{OUT}/{page}/source.json').exists()
    if n==2:assert load(f'{OUT}/{page}/attempt1_result.json')['retry_eligible'] is True
    entry=reg['images'][page];stem=f'{OUT}/{page}/attempt{n}'
    write(stem+'_started.json',dict(url=entry['url'],utc=datetime.now(timezone.utc).isoformat(),attempt=n))
    body=bytearray();headers={};start=time.monotonic();ok=False;retry=False;err=None
    try:
        req=urllib.request.Request(entry['url'],headers={'User-Agent':'VoynichAI local CPU research source preservation'})
        with urllib.request.build_opener(NoRedirect).open(req,timeout=30) as response:
            assert response.geturl()==entry['url'];headers=dict(response.headers.items());declared=response.headers.get('Content-Length');declared=int(declared) if declared else None
            assert declared is None or declared<8*1024**2
            while True:
                assert time.monotonic()-start<30 and len(body)<8*1024**2
                chunk=response.read(min(65536,8*1024**2-len(body)))
                if not chunk:break
                body.extend(chunk)
            assert declared is None or declared==len(body)
        assert body[:2]==b'\xff\xd8';p=f'data/images/E1170_{page}_original.jpg';dest=R/p;dest.parent.mkdir(parents=True,exist_ok=True)
        with dest.open('xb') as f:f.write(body)
        with Image.open(dest) as im:assert im.format=='JPEG' and list(im.size)==entry['dimensions']
        write(f'{OUT}/{page}/source.json',dict(path=p,sha256=hashlib.sha256(body).hexdigest(),bytes=len(body),url=entry['url'],headers=headers,attempt=n,pixels_not_read=True));ok=True
    except BaseException as e:
        err=dict(type=type(e).__name__,message=str(e));retry=not body and isinstance(e,(urllib.error.URLError,TimeoutError,ConnectionError)) and not isinstance(e,urllib.error.HTTPError)
        if body:
            with (R/(stem+'_original_partial.bin')).open('xb') as f:f.write(body)
    write(stem+'_result.json',dict(success=ok,retry_eligible=retry,error=err,bytes=len(body),sha256=hashlib.sha256(body).hexdigest(),headers=headers,seconds=time.monotonic()-start));print(page,n,ok,len(body),err,flush=True)
    if not ok:raise SystemExit(2)

def boxes(W,H):
    x=W//2;y=H//2
    return [(0,0,x+40,y+40),(x-40,0,W,y+40),(0,y-40,x+40,H),(x-40,y-40,W,H)]
def pixels(page,audit=False):
    authorize();source=load(f'{OUT}/{page}/source.json');assert load(f'{OUT}/{page}/history_review.json')['physical_access_ready'] is True
    assert sha(source['path'])==source['sha256'];stem=f'{OUT}/{page}/physical';phase='auditor' if audit else 'producer'
    write(f'{stem}/{phase}_started.json',dict(source_sha256=source['sha256'],one_source_decode=True))
    with Image.open(R/source['path']) as im:
        im=im.convert('RGB');W,H=im.size
        nav=im.resize((1000,round(H*1000/W)),Image.Resampling.LANCZOS)
        arrays=[('navigation',nav,None)]+[(f'quadrant{i+1}',im.crop(b),list(b)) for i,b in enumerate(boxes(W,H))]
        receipt=[]
        for name,crop,box in arrays:
            p=f'{stem}/{name}.png'
            if audit:
                with Image.open(R/p) as actual:
                    expected=np.asarray(nav) if box is None else np.asarray(im)[box[1]:box[3],box[0]:box[2]]
                    assert np.array_equal(np.asarray(actual),expected)
            else:crop.save(R/p)
            receipt.append(dict(path=p,box=box,size=list(crop.size),sha256=sha(p),pixel_sha256=hashlib.sha256(crop.tobytes()).hexdigest()))
    if audit:assert receipt==load(f'{stem}/producer_receipt.json')['artifacts']
    write(f'{stem}/{phase}_receipt.json',dict(artifacts=receipt,source_sha256=source['sha256'],shared_PIL_decoder=True));budget();print(page,phase,'pixel PASS',flush=True)

def count_source(phase,v):
    path,h=SOURCES[v];write(f'{OUT}/v1/{phase}_{v}_source_started.json',dict(source=path,sha256=h,new_study='E1170',old_scopes_unchanged=True))
    b=(R/path).read_bytes();assert len(b)<=16*1024**2 and hashlib.sha256(b).hexdigest()==h
    raw=gzip.decompress(b);assert len(raw)<=64*1024**2
    return json.loads(raw)
def analyse(audit=False):
    reg=authorize();phase='auditor' if audit else 'producer';start=time.monotonic()
    g=load(f'{OUT}/geometry_lock.json');assert u.lock_valid(g);assert sha(f'{OUT}/geometry_lock.json')==load(f'{OUT}/geometry_freeze.json')['sha256']
    for page in u.PAGES:assert load(f'{OUT}/{page}/physical/auditor_receipt.json')
    if audit:bindings_check(load(f'{OUT}/production_freeze.json')['bindings'])
    frames={};split=load('data/metadata/folio_split.json')
    for v in SOURCES:frames[v]=u.project(count_source(phase,v),g,split)
    pages,alignment=u.align(frames,g);support={v:u.support(ps) for v,ps in pages.items()};results={}
    if audit:
        for ps in pages.values():
            for p in ps:assert p['matching3']==u.oracle_matching3(len(p['rows']),p['pairs'])
    if all(s['ready'] for s in support.values()):
        for vi,(v,ps) in enumerate(pages.items()):results[v]=u.reference(ps,1170000+vi,oracle=audit)
        outcome='ROBUST_POSITIVE_CAPACITY_ASSOCIATION' if all(r['passes'] for r in results.values()) else 'NO_ROBUST_CAPACITY_ASSOCIATION'
    else:outcome='UNASSESSABLE_SUPPORT'
    packet=dict(outcome=outcome,frames=frames,pages=pages,alignment=alignment,support=support,reference=results)
    if audit:
        old=json.loads(gzip.decompress((R/f'{OUT}/v1/analysis.json.gz').read_bytes()));assert json.loads(json.dumps(packet))==old
        write(f'{OUT}/audit.json',dict(audit='PASS',outcome=outcome,seconds=time.monotonic()-start,computational_not_independent_visual=True))
    else:
        gzwrite(f'{OUT}/v1/analysis.json.gz',packet)
        write(f'{OUT}/v1/summary.json',dict(outcome=outcome,alignment=alignment,support=support,configurations={v:{k:x for k,x in r.items() if k!='draws'} for v,r in results.items()}))
        write(f'{OUT}/v1/complete.json',dict(seconds=time.monotonic()-start,geometry_locked_before_count=True,new_count_passes=2))
        write(f'{OUT}/production_freeze.json',dict(bindings={p.relative_to(R).as_posix():sha(p.relative_to(R)) for p in (R/f'{OUT}/v1').rglob('*') if p.is_file()}))
    assert time.monotonic()-start<300;budget();print(phase,outcome,support,flush=True)

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='acquire':acquire(sys.argv[2],int(sys.argv[3]))
    elif mode=='pixels':pixels(sys.argv[2],audit='--audit' in sys.argv)
    elif mode=='analyse':analyse(audit='--audit' in sys.argv)
    else:raise ValueError('Frozen command')
