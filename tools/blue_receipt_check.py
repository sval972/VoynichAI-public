"""Verify original synthetic bytes and every aggregate without model fitting."""
import gzip,hashlib,json,sys,subprocess,math
from pathlib import Path
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import blue_sim as s
from blue_linear_check import decisions

def receipts():
    leaves=s.read()
    paths=['reports/blue/'+a for a in s.ARMS]
    lines=subprocess.check_output(['git','--no-replace-objects','ls-tree','-r','661b92c24a','--',*paths]).decode().splitlines()
    assert len(lines)==160
    pins={line.split('\t')[1]:line.split()[2] for line in lines}
    for arm in s.ARMS:
        counts=Counter()
        for n in range(40):
            name=f'reports/blue/{arm}/{n:02}.json.gz'
            blob=Path(name).read_bytes()
            assert hashlib.sha1(b'blob '+str(len(blob)).encode()+b'\0'+blob).hexdigest()==pins[name]
            v=json.loads(gzip.decompress(blob))
            assert (v['arm'],v['case'])==(arm,n) and set(v['predictions'])=={'IT','ZL'}
            y=s.np.array(v['y'])
            assert len(y)==28 and s.np.isfinite(y).all()
            for w,z in v['predictions'].items():
                decisions(leaves,y,z)
                for skip,a in [(None,z['main']),(None,z['quire']),*z['omit'].items()]:
                    actual=[b for b,r in zip(y,leaves,strict=True) if r['sheet']!=skip]
                    for j in range(2):
                        ties=hit=0
                        for b,p in zip(actual,a['pred'],strict=True):
                            if abs(p[j])<=1e-12 or b==0:ties+=1
                            elif b*p[j]>0:hit+=1
                        assert (ties,hit)==(a['ties'][j],a['correct'][j])
                counts[w]+=z['hit']
            counts['joint']+=all(x['hit'] for x in v['predictions'].values())
        print(arm,counts)
    print('PASS',len(pins))
if __name__=='__main__':
    assert __debug__ and sys.flags.isolated and sys.dont_write_bytecode
    receipts()
