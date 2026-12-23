"""Generate synthetic assignments only on the fixed offer matrix, no editorial answers."""
import sys,json,hashlib,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import attach_fit as a
from attach_fit import need,np
import line_attachment as c

def load():
    for name in ('selection','simulation'):
        for f,s in json.loads((c.OUT/(name+'.json')).read_bytes()).items():
            need(hashlib.sha256((ROOT/f).read_bytes()).hexdigest()==s)
    summary,addresses,held=c.collect()
    for name,t in [('support',summary),('eligibility',addresses)]:
        need(c.encode(t)+b'\n'==(c.OUT/(name+'.json')).read_bytes())
    need(all(x['qualified'] for x in summary.values()))
    return held

def generate(data,w,arm):
    names,groups,folds,inputs=zip(*data)
    z,support,oracle=a.law(inputs,arm)
    h,f=np.array(groups),np.array(folds)
    p=a.sigmoid(z)
    y=np.stack([np.random.default_rng([20261221,8191,w,arm,i]).random(len(h))<p for i in range(20)],1).astype(float)
    result=a.run(inputs,f,h,y)
    result.update(dict(sheets=groups,folds=folds,arm=arm,witness=w,active=support.tolist(),common=a.most(inputs),
        expected_vs_layout=oracle.tolist(),assignment_prob=p.tolist()))
    return result
def main():
    for w,view in enumerate(('IT','ZL')):
        for arm,key in enumerate(('coin','layout','signal')):
            yield w,view,arm,key
if __name__=='__main__':
    need(__debug__ and sys.flags.isolated and sys.dont_write_bytecode and sys.argv[1:]==['simulate'])
    start=time.monotonic()
    dest=c.OUT/'controls'
    dest.mkdir()
    data=load()
    for w,view,arm,key in main():
        result=generate(data[view],w,arm)
        print(view,key,c.save(dest/(view+'_'+key+'.json'),result),round(time.monotonic()-start,1),flush=True)
