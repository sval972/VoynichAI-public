"""Run ONLY from the isolated synthetic-only directory with the invented binding as binding.py."""
import sys,json,subprocess,hashlib,copy
from pathlib import Path
D=Path(__file__).resolve().parent
if D.name!='synthetic-only' or D!=Path.cwd().resolve() or not __debug__:raise RuntimeError
sys.path.insert(0,str(D))
import binding as b
import runner as r
import tables_check
from environ02 import sha,require

def main():
    b.write()
    order,roster=b.index()
    r.validate(order,roster)
    failures=[]
    def reject(label,f):
        try:f()
        except (ValueError,AssertionError,KeyError):failures.append(label);return
        raise RuntimeError(label)
    good=b.jpeg(0)
    pin=sha(good)
    require(r.measure(good,pin,550)[1]==360*550)
    reject('digest',lambda:r.measure(good,'0'*64,550))
    reject('height',lambda:r.measure(good,pin,551))
    for label,image in [('width',b.jpeg(0,width=359)),('sampling',b.jpeg(0,sample=0))]:
        if label=='sampling':
            require(r.header.identity(image,sha(image),550)[0][1:3]==(1,1))
        reject(label,lambda:r.measure(image,sha(image),550))
    reject('face-order',lambda:r.validate(order[1::-1]+order[2:],roster))
    reject('leaf-order',lambda:r.validate(order[2:]+order[:2],roster))
    reject('duplicate',lambda:r.validate(order[:-1]+order[:1],roster))
    masks,rec=b.records()
    bad=copy.deepcopy(rec)
    bad[1][2][3][0]=1
    meta=[{k:roster[p][k] for k in r.FIELDS} for p in order[::2]]
    reject('mask',lambda:r.c.document(r.VIEWS,order,meta,masks,bad))
    reject('row-missing',lambda:r.c.document(r.VIEWS,order,meta,masks,rec[1:]))
    reject('row-duplicate',lambda:r.c.document(r.VIEWS,order,meta,masks,rec+rec[:1]))
    def cmd(*args):
        return subprocess.run([sys.executable,'-I','-B',*args],capture_output=True,timeout=240)
    for op in ('once','child'):
        require(cmd('-O','runner.py',op).returncode!=0 and not b.DEST.exists())
        failures.append('optimized-'+op)
    run=cmd('runner.py','once')
    require(run.returncode==0 and not run.stdout and not run.stderr)
    names=['complete.json','alignment.json','runtime.json','tables.json','started','child']
    def state():return {n:sha((b.DEST/n).read_bytes()) for n in names}
    saved=state()
    require(len({x['digest'] for x in roster.values()})==56)
    reply=json.loads((b.DEST/'alignment.json').read_bytes())
    require(all(h==sha(b.jpeg(i)) for i,(p,h,counts) in enumerate(reply)))
    reject('response-swapped',lambda:r.align(reply[1::-1]+reply[2:],order,roster))
    reject('response-shift',lambda:r.align(reply[2:]+reply[:2],order,roster))
    wrong=copy.deepcopy(reply)
    wrong[1][1]=wrong[0][1]
    reject('response-hash',lambda:r.align(wrong,order,roster))
    tables_check.check(b.DEST,order,roster)
    require((b.DEST/'runtime.json').read_bytes()==r.dump(b.credentials()))
    require(cmd('runner.py','once').returncode!=0 and state()==saved)
    failures.append('duplicate-attempt')
    evidence=dict(pass_complete=True,files=saved,negative_checks=failures,verified_predictions=True,
        leaves=28,files_checked=56,sheets=19,gatherings=7,
        code={p.name:sha(p.read_bytes()) for p in sorted(D.glob('*.py'))})
    print(json.dumps(evidence,indent=2))
if __name__=='__main__':main()
