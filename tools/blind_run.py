"""One sealed challenge. Anonymous fields only go to the standalone process."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
import json,subprocess as sp,sys,random
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'reports/blind_location'
sys.path.insert(0,str(ROOT/'tools'))
import blind_draw as draw
import blind_grade as grade

ARMS=['clean','ordinary','repeated','contact','damage','distractor']
def encode(v):return json.dumps(v,separators=(',',':'),sort_keys=True,allow_nan=False).encode()
def export(p,v):
    raw=encode(v)
    with p.open('xb') as f:f.write(raw)
    assert p.read_bytes()==raw
    return sha256(raw).hexdigest()

def blinded(case):
    picture,truth=case
    assert set(picture)=={'row','order','flat','shape','templates'}
    return encode(picture)
def submit(cases):
    # Do not pass filenames, pairing, conditions, generation order, keys, or expectations.
    rng=random.Random(9412067)
    order=list(range(len(cases)))
    rng.shuffle(order)
    original=[blinded(c) for c in cases]
    flipped=[blinded((p,dict(t,marks=[not b for b in t['marks']]))) for p,t in cases]
    assert original==flipped
    results=[]
    with TemporaryDirectory(dir=ROOT/'tmp') as where:
        name=Path(where)/'x.dat'
        name.write_bytes(b'\n'.join(original))
        for i in (0,1):
            if i:
                name=name.rename(Path(where)/'new.dat')
                order.reverse()
            data=name.read_bytes().splitlines()
            assert data==(flipped if i else original)
            raw=b'\n'.join(data[j] for j in order)+b'\n'
            done=sp.run([sys.executable,'-I','-B',str(ROOT/'tools/blind_place.py')],
                input=raw,capture_output=True,timeout=100,cwd=where)
            assert not done.stderr and not done.returncode
            back=done.stdout.splitlines()
            assert len(back)==len(cases)
            results.append([b for j,b in sorted(zip(order,back))])
    assert results[0]==results[1]
    return [json.loads(v) for v in results[0]],sha256(b'\n'.join(original)).hexdigest(),sha256(b'\n'.join(results[0])).hexdigest()

def evaluate(name):
    idx=ARMS.index(name)
    batches=[list(draw.draw(name,202612210000+idx*1000+i)) for i in range(100)]
    cases=[v for pair in batches for v in pair]
    for (a,m),(b,n) in batches:
        assert m['j']==n['j'] and a['order']==b['order']
        assert n['marks'][n['j']] and not m['marks'][m['j']]
        assert all(x==y for i,(x,y) in enumerate(zip(m['bodies'],n['bodies'])) if i!=m['j']+1 or name=='distractor')
    out,public,answer=submit(cases)
    result={}
    for method in ['shape','linear']:
        rows=[grade.score([m,n],out[2*i:2*i+2],method) for i,((a,m),(b,n)) in enumerate(batches)]
        result[method]=grade.aggregate(rows,72201+idx)
    path=OUT/'challenge'/(name+'.json')
    digest=export(path,dict(summary=result,placements=out,public=public,answers=answer))
    print(name,digest,flush=True)
    return result

def main():
    dest=OUT/'challenge'
    for k,h in json.loads((OUT/'lock.json').read_bytes()).items():
        assert sha256((ROOT/k).read_bytes()).hexdigest()==h
    dest.mkdir()
    scores={}
    for name in ARMS:scores[name]=evaluate(name)
    examples=draw.ambiguous()
    assert examples[0][0]==examples[1][0]
    assert examples[1][1]['bodies'][2]['origin'][0]-examples[0][1]['bodies'][2]['origin'][0]>4
    # Same observation, two answers differing on the middle body.
    ans,inp,h=submit(examples)
    assert ans[0]==ans[1]
    honest=ans[0]['row'] is not None and ans[0]['shape'][1:3]==[None,None]
    decisions=grade.gates(scores,honest,True)
    print(export(dest/'result.json',dict(gates=decisions,ambiguous=ans,public=inp,answers=h,
            python=sys.version,numpy=draw.np.__version__,passed=all(decisions.values()))),decisions)

if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode and Path.cwd()==ROOT
    if sys.argv[1:]==['test']:
        cases=[next(draw.draw('clean',i)) for i in range(10)]
        out,*_=submit(cases)
        assert all(r['shape']==grade.endpoints(t) for r,(p,t) in zip(out,cases))
        print('PASS clean engineering and replay through anonymous pipe')
    else:
        assert sys.argv[1:]==['challenge']
        main()
