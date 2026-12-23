"""Pixel-only child, anonymous stream. Separate private invented references for verification."""
import json,sys,hashlib,subprocess,time
from pathlib import Path
from random import Random
sys.path.insert(0,str(Path(__file__).resolve().parent))
import whole_render as render,whole_grade as grade
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/whole_row'
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(name,d):
    b=(json.dumps(d,separators=(',',':'),sort_keys=True,allow_nan=False)+'\n').encode()
    with (OUT/name).open('xb') as f:f.write(b)
    assert sha((OUT/name).read_bytes())==sha(b)
    return sha(b)
def test():
    import whole_finder as F
    import numpy as np
    assert grade.sixth([5]*5)==0 and grade.sixth([6,3,7,4,12,8,6])==4
    g=np.full((384,768),140,np.uint8)
    assert F.find(g)==[0,[]]
    for i in [60,160]:
        x=108
        for k in [1,3,5,7,8,10,2]:
            g[i-4:i+5,x:x+7]=139
            x+=7+k
        g[i-4:i+5,x:x+7]=139
    pred=F.find(g)
    assert len(pred[1])==2 and [v[1] for v in pred[1][0][-1]]==[1,3,5,7,8,10,2]
    k=dict(tracks=[60,160],slope=0,lost=None,hi=0,lo=1,latent=[[2]*6]*2,oracle=[[2]*6]*2)
    result=grade.grade(grade.stage(g.tobytes(),k,pred))
    assert result['valid'] and result['auto']==[2,2]
    assert not grade.grade(grade.stage(g.tobytes(),k|dict(lost=0),pred))['valid']
    assert grade.grade(grade.stage(g.tobytes(),k|dict(tracks=[60,182]),pred))['wrong_pair']
    a=grade.grade(grade.stage(g.tobytes(),k,[0,[]]))
    assert a['auto']==None and a['uncalled']
    print('PASS exact blank masks, threshold, margins, ties, loss, same-count misplacement',flush=True)

def run(develop):
    seq=[('clean',j) for j in range(8)] if develop else [(k,j) for k in render.KINDS for j in range(100)]
    phase='develop' if develop else 'challenge'
    Random('anonymous/whole/'+phase).shuffle(seq)
    if not develop:
        raw=(OUT/'challenge_pins.json').read_bytes()
        assert all(sha((ROOT/path).read_bytes())==v for path,v in json.loads(raw).items())
        dump('challenge.start',sha(raw))
    t=time.monotonic()
    child=subprocess.Popen([sys.executable,'-I','-B',str(ROOT/'tools/whole_finder.py')],
        stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    committed=[]
    shard=[]
    try:
        for i,(kind,j) in enumerate(seq):
            b,k=render.page(kind,j,phase)
            assert len(b)==384*768
            child.stdin.write(b)
            child.stdin.flush()
            response=child.stdout.readline(100000)
            if not response:raise RuntimeError(child.stderr.read(500))
            pred=json.loads(response)
            entry=grade.stage(b,k,pred)
            stats=grade.grade(entry)
            if develop:
                print(i,stats['valid'],stats['rows'],stats['detected'],stats['auto'],stats['latent'])
                # Hidden response is a grader input only. Same pixels have identical output.
                child.stdin.write(b)
                child.stdin.flush()
                assert child.stdout.readline()==response
                flip=grade.grade(dict(pred=pred,key=entry['key']|dict(hi=k['lo'],lo=k['hi'])))
                if stats['valid']:assert flip['auto']==stats['auto'][::-1]
            else:
                shard.append(dict(kind=kind,j=j,sha=sha(b),record=entry,stats=stats))
                if len(shard)==50:
                    name='pulse_%02d.json'%(i//50)
                    committed.append([name,dump(name,shard)])
                    print('sealed',i+1,round(time.monotonic()-t,2),flush=True)
                    shard=[]
            assert time.monotonic()-t<240
        child.stdin.close()
        assert child.wait(timeout=10)==0 and not child.stderr.read() and not child.stdout.read()
    finally:
        if child.poll() is None:child.kill()
    if not develop:
        dump('sealed.json',committed)
        summarize(True)

def summarize(write=False):
    bins={k:[] for k in render.KINDS}
    seen=set()
    manifest=json.loads((OUT/'sealed.json').read_bytes())
    assert len(manifest)==12
    for i,(name,h) in enumerate(manifest):
        assert name=='pulse_%02d.json'%i
        b=(OUT/name).read_bytes()
        assert sha(b)==h
        for r in json.loads(b):
            cat=r['kind']
            key=cat,r['j']
            assert key not in seen and 0<=key[1]<100
            seen.add(key)
            info=r['record']
            assert grade.grade(info)==r['stats']
            bins[cat].append(r['stats'])
            if cat=='damage':bins.setdefault('damage_'+info['key']['stress'],[]).append(r['stats'])
    assert len(seen)==600
    table={k:grade.summary(rows,k) for k,rows in bins.items()}
    for k,d in table.items():
        print(k,d['valid'],d['auto'],d['latent']['low'],d['resample'])
    if write:dump('challenge.json',table)
    assert table==json.loads((OUT/'challenge.json').read_bytes())
if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    op,=sys.argv[1:]
    if op=='dev':test();run(True)
    elif op=='once':run(False)
    elif op=='verify':summarize()
    else:raise ValueError
