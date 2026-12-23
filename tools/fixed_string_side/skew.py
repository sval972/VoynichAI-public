"""External invented-only test harness. No live connector, roster, release or gate."""
import ctypes
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import sys
import threading
import time
import types
from collections import Counter

ROOT=Path(__file__).resolve().parents[2]
BIN='85b71d8c6ec1905935f74be0c9869aae198d00e98f39df699ec66f9c5a84cecd'
PIN='9d1239a2d722623630bdbf258910e7a6fbdffd41eac5961fe974c74c20f71252'
SIDE=ROOT/'tmp/fixed_invented_skew'
LOG=ROOT/'results/preparation/fixed_skew'
SHAPES={'IT':(163,1154,29,35,88,683,14),'ZL':(46,315,18,20,23,191,13),
        'IT-H':(97,502,17,21,41,210,12),'ZL-H':(29,149,10,12,10,58,11)}
ORD='abcdefghijklmnopqrstuvx'
T=time.monotonic()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def load():
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    assert Path.cwd()==ROOT and sys.version_info[:3]==(3,13,15) and sha(Path(sys.executable).read_bytes())==BIN
    manifest=(ROOT/'tools/fixed_string_run/PINS.json').read_bytes()
    assert sha(manifest)==PIN
    pins=json.loads(manifest)
    for name in ('producer','batch','checker','audit_batch'):
        assert name not in sys.modules
        f=name+'.py'
        data=(ROOT/'tools/fixed_string_bound'/f).read_bytes()
        assert sha(data)==pins[f]
        module=types.ModuleType(name)
        sys.modules[name]=module
        exec(compile(data,'<frozen '+f+'>','exec'),module.__dict__)


def make(shape,seed):
    lines,total,ns,ng,ntrain,nfit,maximum=shape
    rng=random.Random(seed)
    # Hapaxes include both opposed rare edge contexts. The two rare columns coincide.
    target=total*55//100
    unique=['yaz','zby']
    frequent=[c+ORD[(i+1)%len(ORD)] for i,c in enumerate(ORD)]
    used=set(frequent+unique)
    while len(unique)<target:
        w=''.join(rng.choices(ORD,k=rng.randint(4,10)))
        if w not in used:
            unique.append(w)
            used.add(w)
    tokens=unique+frequent*2
    tokens+=rng.choices(frequent,weights=[1/(i+1)**1.4 for i in range(len(frequent))],k=total-len(tokens))
    rng.shuffle(tokens)
    data=[]
    train_g=ng*ntrain//lines
    train_s=min(train_g,ns*ntrain//lines)
    assert 0<train_s<ns and ng-train_g>=ns-train_s
    it=iter(tokens)
    for split,L,W,G,S in [(0,ntrain,nfit,train_g,train_s),
                           (1,lines-ntrain,total-nfit,ng-train_g,ns-train_s)]:
        sizes=[maximum]+[(W-maximum)//(L-1)+int(i<(W-maximum)%(L-1)) for i in range(L-1)]
        assert min(sizes)>=3
        for i,size in enumerate(sizes):
            g=i%G
            data.append((split,(split,g),'art%d_%d'%(split,g%S),tuple(next(it) for _ in range(size))))
    assert (len(data),sum(len(r[3]) for r in data),len(set(r[2] for r in data)),len(set(r[1] for r in data)),
            sum(r[0]==0 for r in data),sum(len(r[3]) for r in data if not r[0]),max(len(r[3]) for r in data))==shape
    assert len(set((g,h) for _,g,h,_ in data))==ng
    assert Counter(tokens).most_common()[-target:]==[(t,1) for t,f in Counter(tokens).most_common() if f==1]
    return [(h,row) for _,_,h,row in data]


def expected(lines):
    words=[w for _,row in lines for w in row]
    counts=Counter(words)
    single={w for w in counts if counts[w]==1}
    sheets={h for h,row in lines}
    freq=Counter(''.join(words))
    assert set(freq)==set(ORD+'yz') and freq['y']==freq['z']==2
    assert {'yaz','zby'}<=single and sum(x>1 for x in counts.values())==len(ORD)
    return words,single,sheets,dict(types=len(counts),hapaxes=len(single),max_repeat=max(counts.values()),
        direct_records=1+len(single)+len(sheets),data=sha(pack(lines)))


def pack(x):
    return json.dumps(x,sort_keys=True,separators=(',',':')).encode()


def stream_check(lines,records):
    words,single,sheets,profile=expected(lines)
    got_words=set()
    got_sheets=set()
    first=last=False
    for tag,rec in records:
        assert not last
        if tag=='full':
            assert not first and rec['state']=='unresolved' and rec['n']==25
            first=True
        elif tag=='summary':
            assert first and rec['words']==len(words)
            last=True
        else:
            assert first and tag[0] in ('word','sheet')  # zero block tags
            group=got_words if tag[0]=='word' else got_sheets
            assert tag[1] not in group
            group.add(tag[1])
        yield tag,rec
    assert first and last and got_words==single and got_sheets==sheets


def typed(line):
    tag,obj=json.loads(line)
    if type(tag) is list:
        tag=tuple(tag)
    if tag!='summary':
        for v in obj['proof'].values():
            if v['packs'] is not None:
                v['packs']=tuple(tuple(map(tuple,p)) for p in v['packs'])
    return tag,obj


def emit(lines,out):
    import batch
    flat=tuple((h,w) for h,row in lines for w in row)
    for tag,obj in stream_check(lines,batch.compute(flat)):
        raw=pack([tag,obj])+b'\n'
        assert out.write(raw)==len(raw)
    assert tag=='summary'
    return obj


def replay(lines,stream):
    import audit_batch
    return audit_batch.audit(lines,stream_check(lines,map(typed,stream)))


class PM(ctypes.Structure):
    _fields_=[('cb',ctypes.c_uint32),('faults',ctypes.c_uint32),('peak',ctypes.c_size_t),('other',ctypes.c_size_t*7)]


def usage():
    pm=PM()
    pm.cb=ctypes.sizeof(pm)
    assert ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1),ctypes.byref(pm),pm.cb)
    cpu=time.process_time()
    wall=time.monotonic()-T
    assert cpu<CPU and wall<WALL and 0<pm.peak<256*2**20
    return dict(cpu=cpu,wall=round(wall,3),peak=pm.peak)


def monitor():
    while not stop.wait(.1):
        try:
            usage()
        except BaseException:
            os._exit(76)


def probe():
    import io,batch,checker
    # Exercise all tags through both genuine kernels on a deliberately small invented shape.
    small=make((20,120,8,10,10,60,9),123)
    buf=io.BytesIO()
    a=emit(small,buf)
    buf.seek(0)
    assert replay(small,buf)==a
    result=dict(integration=expected(small)[3],scopes={})
    # One full-sample inspection per geometry, NO omission pass at these sizes.
    for j,(name,shape) in enumerate(SHAPES.items()):
        lines=make(shape,161200+j)
        words,unique,sheets,desc=expected(lines)
        flat=tuple((h,w) for h,row in lines for w in row)
        t=time.process_time()
        gen=batch.compute(flat)
        tag,obj=next(gen)
        gen.close()
        assert tag=='full' and obj['state']=='unresolved'
        line=pack([tag,obj])
        mid=time.process_time()
        checker.verify(words,25,typed(line)[1])
        end=time.process_time()
        result['scopes'][name]=dict(**desc,shape=shape,first_bytes=len(line),producer=mid-t,audit=end-mid)
    return result


def filehash(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def full(mode):
    assert SIDE.resolve()==SIDE and not SIDE.is_symlink()
    assert shutil.disk_usage(ROOT).free>2**30
    if mode=='produce':
        SIDE.mkdir()
    if mode=='audit':
        prior=json.loads((LOG/'produce.json').read_bytes())
        assert prior['mode']=='produce' and prior['source']==sha(Path(__file__).read_bytes())
    result={}
    for j,(name,shape) in enumerate(SHAPES.items()):
        t=time.process_time()
        lines=make(shape,161200+j)
        desc=expected(lines)[3]
        dst=SIDE/(name+'.jsonl')
        if mode=='produce':
            with dst.open('xb') as f:
                answer=emit(lines,f)
        else:
            old=prior['scopes'][name]
            assert old['data']==desc['data'] and old['file']==filehash(dst)
            with dst.open('rb') as f:
                answer=replay(lines,f)
            assert old['summary']==sha(pack(answer))
        r=dict(**desc,file=filehash(dst),summary=sha(pack(answer)),size=dst.stat().st_size)
        assert sum(x['size'] for x in result.values())+r['size']<512*2**20
        if mode=='audit':
            assert old['file']==r['file']
        r['seconds']=time.process_time()-t
        r['usage']=usage()
        result[name]=r
        print(mode,name,r['seconds'],r['usage'],flush=True)
    return dict(scopes=result)


if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    mode,=sys.argv[1:]
    assert mode in ('probe','produce','audit')
    CPU,WALL=(45,90) if mode=='probe' else (900,3600)
    load()
    assert LOG.resolve()==LOG
    LOG.mkdir(exist_ok=True)
    with (LOG/(mode+'.start')).open('xb') as f:
        f.write(pack(usage()))
    stop=threading.Event()
    threading.Thread(target=monitor,daemon=True).start()
    answer=probe() if mode=='probe' else full(mode)
    answer.update(mode=mode,resources=usage(),source=sha(Path(__file__).read_bytes()))
    with (LOG/(mode+'.json')).open('xb') as f:
        f.write(pack(answer))
    print(answer['resources'])
    stop.set()
