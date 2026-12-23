import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from ink_stock import *
"""E2427 metadata only. No service fetch, no coordinates or file-system cache inspection."""
from ink_packs import graph,solve,verify
from blind_frame import CPIN,photo
def run():
    z=get('ledger');assert z==build()
    p=s.ROOT/'data/metadata/yale_canvases.json';assert p.resolve()==p
    b=p.read_bytes()
    if hashlib.sha256(b).hexdigest()!=CPIN or CPIN!='502adcf4c277b8269c779166290a34baf1376866f57e15165c08377aa3c518f5':raise RuntimeError
    C=json.loads(b,object_pairs_hook=s.roster.unique)['canvases']
    cc=Counter(c['canvas_id'] for c in C)
    ss=Counter(u.get('@id') for c in C for i in c.get('images',[]) for u in i.get('service',[]))
    R,S,P=z['lines'],z['sites'],z['pairs']
    pages=sorted({t['page'] for t in R.values()})
    refs={p:photo(p,C,cc,ss) for p in pages}
    ok='single_reference'
    eligible={a:refs[R[v['line']]['page']] for a,v in S.items()}
    ids={p:next(k for k,c in enumerate(C) if c['label'].get('none')==[p[1:]]) for p,t in refs.items() if t==ok}
    assert len(ids)==len(set(ids.values()))
    E={p:e for p,e in graph(z,'sheet').items() if all(eligible[a]==ok for a in P[p])}
    H=[solve(E,x) for x in (False,True)]
    for j,t in enumerate(H):verify(E,t,j)
    roster={x:'reference_only' if t==ok else t for x,t in eligible.items()}
    summary=dict(faces=Counter(refs.values()),lines=Counter(refs[v['page']] for v in R.values()),
       sites=Counter(eligible.values()),pairs=Counter(sum(eligible[a]==ok for a in e) for e in P.values()),
       unique_endpoints=len(set(a for k in E for a in P[k])),maxima=[len(t[0]) for t in H])
    return dict(pin=CPIN,sites=roster,proof=H,summary=summary)
if __name__=='__main__':
    safe();v=run();print(v['summary'])
    if sys.argv[1:]==['write']:save('catalogue',v)
    else:assert sys.argv[1:]==['check']
    assert get('catalogue')==json.loads(encode(v))
