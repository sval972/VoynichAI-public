"""Exposure census separate from failed image admission. Never returns pixels or words."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import blue_scope as m
from blue_scope import need,OUT,ROOT
from collections import Counter
from hashlib import sha256

def census():
    grants,design,roster,named=m.manifest()
    # Independent SOF extraction only. The original header gate is unchanged.
    for p,(digest,e,_) in named.items():
        path=ROOT/'data/images/flower_palette_feasibility'/(p+'.jpg')
        for f in (path,*path.parents):need(not f.lstat().st_file_attributes & 1024)
        need(path.stat().st_nlink==1)
        b=path.read_bytes()
        need(sha256(b).hexdigest()==digest and b[:2]==b'\xff\xd8' and b[-2:]==b'\xff\xd9')
        j=2
        while b[j+1] not in (192,194):
            need(b[j]==255 and b[j+1] not in (218,217))
            j+=2+int.from_bytes(b[j+2:j+4],'big')
        h=int.from_bytes(b[j+5:j+7],'big')
        need(b[j+7:j+10]==bytes([1,104,3]) and b[j+4]==8)
        try:need(m.header(b,digest,e)==h)
        except ValueError:need(abs(h-e)>1)
        roster[p].update(height=h,residual=h-e)
    masks={p:{w:[] for w in m.s.VERSIONS} for p in named}
    def consume(r):
        p=r['page']
        masks[p][r['source_id']].append(m.layout(r,roster[p]))
    m.rows(grants,design,consume)
    for p in named:
        for w,x in masks[p].items():
            need(x)
            roster[p][w]=sum(len(k[3]) for k in x)
    decisions=m.pairing(roster)
    t=dict(image_admission='STOP',roster=roster,masks=masks,decisions=decisions)
    summarize(t)
    OUT.mkdir(exist_ok=True)
    with (OUT/'denominators.json').open('x',encoding='ascii',newline='\n') as f:
        json.dump(t,f,sort_keys=True,separators=(',',':'))
        f.write('\n')

def summarize(t):
    d=t['decisions']
    r=t['roster']
    bad={p for p,v in r.items() if abs(v.get('residual',0))>1}
    pairs={n for n,v in d.items() if v=='pair'}
    good={n for n in pairs if not any(p[1:-1]==n for p in bad)}
    print(Counter(d.values()),len(bad),[(p,v['sheet'],v['hand'],v['split']) for p,v in r.items() if not v['listed']])
    for k in ('hand','quire','split','sheet'):
        print(k,'80/listed/header exceptions/text pairs/unflagged pairs')
        for x in sorted({v[k] for v in r.values()},key=str):
            z=[p for p,v in r.items() if v[k]==x]
            print(x,len(z),sum(r[p]['listed'] for p in z),len(set(z)&bad),
                  *(sum('f'+n+'r' in z for n in ns) for ns in (pairs,good)))
    for ns in [pairs,good]:
        print(len(ns),Counter(Counter(r['f'+n+'r']['sheet'] for n in ns).values()),len({r['f'+n+'r']['quire'] for n in ns}))
    for w in ('IT','ZL'):
        x=[v[w] for v in r.values() if v['listed']]
        print(w,len(x),min(x),sum(x),sum(i<10 for i in x))
    print('loss',[(n,v) for n,v in d.items() if v!='pair'])
    
if __name__=='__main__':
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and Path.cwd().resolve()==ROOT)
    if sys.argv[1:]==['count']:census()
    else:summarize(json.loads((OUT/'denominators.json').read_bytes()))
