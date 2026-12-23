"""Custody. Actor subprocess is deterministic, accepts only numerical arrays on stdin."""
from pathlib import Path
import sys,subprocess,json,io,gzip,hashlib
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
import pen_judge as judge,pen_checks as audit,pen_world as world
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'reports/pen'
def enc(x):return json.dumps(x,sort_keys=True,allow_nan=False,separators=(',',':')).encode()
def zipb(x):return gzip.compress(enc(x),mtime=0)
def read(p):return json.loads(gzip.decompress(p.read_bytes()))
def sha(b):return hashlib.sha256(b).hexdigest()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb') as f:f.write(b)
    assert b==p.read_bytes()
def packet(a):
    f=io.BytesIO()
    np.savez_compressed(f,**dict(zip('XYAQ',a,strict=True)))
    return f.getvalue()
def reader(msg):
    z=subprocess.run([sys.executable,'-I','-B',str(ROOT/'tools/pen_actor.py')],input=msg,
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90,cwd=ROOT)
    if z.returncode or z.stderr:raise RuntimeError(z.stderr.decode()[:600])
    return z.stdout
def paths(group,i):
    k=group+str(i).zfill(2)
    return [R/u/(k+l) for u,l in zip(('blind','truth','answers','grade','done'),('.npz','.gz','.gz','.gz','.json'))]
def done(group,i):
    *P,d=paths(group,i)
    if not d.exists():return False
    assert json.loads(d.read_bytes())==[sha(p.read_bytes()) for p in P]
    return True
def deliver(group,i):
    if done(group,i):return
    p,t,y,z,d=paths(group,i)
    assert not any(v.exists() for v in (p,t,y,z,d))
    a,truth=world.generate((group,i))
    audit.truthcheck(a,truth)
    msg=packet(a);put(p,msg);put(t,zipb(truth))
    pred=reader(msg)
    if group=='tune' and i==0:
        # Reverse truth order then replace it entirely. No truth-derived inputs.
        orig=truth;truth=truth[::-1]
        assert pred==reader(packet(a))
        truth=[None]*len(orig)
        assert pred==reader(packet(a))
        truth=orig
        # Test permutation equivariance with no communication between pages.
        alt=json.loads(reader(packet((a[0],a[1],a[2][::-1],a[3][::-1]))))
        for v in alt.values():v['data'].reverse()
        assert enc(alt)==pred
        put(R/'isolation.json',enc(dict(digest=sha(pred),order=True,swap=True,replace=True)))
    put(y,gzip.compress(pred,mtime=0))
    v=judge.grade(a[2],a[3],truth,json.loads(pred));put(z,zipb(v))
    put(d,enc([sha(b.read_bytes()) for b in [p,t,y,z]]));assert done(group,i)
    print(group,i,flush=True)
def freeze():
    lock=json.loads((R/'lock.json').read_bytes())
    for k,h in lock.items():assert sha((ROOT/k).read_bytes())==h,k
def launch():
    assert sys.flags.isolated and sys.dont_write_bytecode and __debug__ and ROOT==Path.cwd().resolve()
    audit.dpcheck();audit.strips();judge.tests()
    group,n=sys.argv[1:];n=int(n)
    if group=='challenge':
        freeze();assert all(done('tune',i) for i in range(3));assert 0<n<=40
    else:assert group=='tune' and n==3
    for i in range(n):deliver(group,i)
if __name__=='__main__':launch()
