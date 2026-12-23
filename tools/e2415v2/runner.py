"""Shared one-attempt program. Inputs and authority are supplied by the installed binding only."""
from pathlib import Path
import os,sys,json,subprocess
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from environ02 import flags,require,sha,runtime
flags()
import binding
require(Path(binding.__file__).resolve()==HERE/'binding.py')
import header
import blue_channels as c
from report02 import report
VIEWS=('IT','ZL')
FIELDS=('leaf','sheet','quire','hand','variety','split')

def validate(order,roster):
    require(len(order)==len(set(order))==len(roster)==56 and set(order)==set(roster))
    require(len({r['digest'] for r in roster.values()})==56)
    sheets={}
    last=0
    for r,v in zip(order[::2],order[1::2],strict=True):
        a,b=roster[r],roster[v]
        n=a['leaf']
        require(type(n)==int and n>last and r=='f'+str(n)+'r' and v=='f'+str(n)+'v')
        require(all(a[k]==b[k] for k in FIELDS) and all(type(a[k])==str for k in FIELDS[1:]))
        require(sheets.setdefault(a['sheet'],a['quire'])==a['quire'])
        for t in (a,b):
            require(all(type(t[w])==int and t[w]>=10 for w in VIEWS))
        last=n
    require(len(sheets)==19 and len(set(sheets.values()))==7)

def measure(blob,pin,height):
    layer=header.identity(blob,pin,height)
    require(layer==((1,2,2,0),(2,1,1,1),(3,1,1,1)))
    return c.m.image_only([(blob,height)])[0]

def child(order,roster):
    result=[]
    for p in order:
        a=roster[p]
        blob=binding.bytes_for(p)
        nums=measure(blob,a['digest'],a['height'])
        result.append([p,sha(blob),nums])
    return result

def align(response,order,roster):
    nums=[]
    for (p,h,pair),key in zip(response,order,strict=True):
        require(p==key and h==roster[key]['digest'])
        a,b=pair
        require(type(a)==type(b)==int and 0<=a<=b==360*roster[key]['height'])
        nums.append(pair)
    return nums

def texts(order,roster):
    masks,records=binding.tokens(order)
    require(set(masks)==set(order))
    meta=[{k:roster[p][k] for k in FIELDS} for p in order[::2]]
    views=c.document(VIEWS,order,meta,masks,records)
    for w,x in views.items():
        require(len(x)==len(meta) and [len(v) for r in x for v in r['sides']]==[roster[p][w] for p in order])
        for row,expected in zip(x,meta,strict=True):
            require(all(row[k]==v for k,v in expected.items()))
    binding.check_coverage({w:c.coverage(x) for w,x in views.items()})
    return views

def dump(x):return json.dumps(x,allow_nan=False,sort_keys=True).encode()
def invoke():
    flags()
    phase,=sys.argv[1:]
    require(phase in ('child','once'))
    proof=binding.credentials()
    require(proof['runtime']==runtime())
    out=binding.DEST
    if phase=='once':
        out.mkdir()
        (out/'started').touch(exist_ok=False)
        (out/'runtime.json').write_bytes(dump(proof))
    else:
        require((out/'started').is_file() and (out/'runtime.json').read_bytes()==dump(proof))
        (out/'child').touch(exist_ok=False)
    order,roster=binding.index()
    validate(order,roster)
    if phase=='child':
        sys.stdout.buffer.write(dump(child(order,roster)))
        return
    ret=subprocess.run([sys.executable,'-I','-B',str(HERE/'runner.py'),'child'],
                       capture_output=True,check=True,timeout=600)
    require(not ret.stderr and (out/'child').is_file())
    reply=json.loads(ret.stdout)
    counts=align(reply,order,roster)
    views=texts(order,roster)
    # Association only after verified channel outputs.
    result=c.evaluate(counts,views)
    require(result['images']==counts)
    (out/'alignment.json').write_bytes(dump(reply))
    (out/'tables.json').write_bytes(dump(report(result,order,roster)))
    tmp=out/'pending'
    tmp.write_bytes(dump(result))
    tmp.rename(out/'complete.json')

if __name__=='__main__':
    try:invoke()
    except BaseException:sys.exit('HOLD')
