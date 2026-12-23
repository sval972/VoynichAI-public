"""Only E2412 structural metadata and counts. No spelling or score access."""
from pathlib import Path
import sys,json
from collections import Counter,defaultdict
from itertools import groupby
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_layouts as lay

def run():
    lay.scope()
    saved=lay.read('coverage',lay.PIN)
    flags=lay.read('exposure',saved['exposure'])
    inventory=json.loads((lay.ROOT/'reports/remote_word/inventory.json').read_bytes())
    for w in ('IT','ZL'):
        labels=defaultdict(Counter)
        events=defaultdict(Counter)
        assessed=defaultdict(Counter)
        groups=defaultdict(set)
        sides=defaultdict(set)
        byfold=defaultdict(Counter)
        for _,g in groupby(sorted([v for v in flags if v['w']==w],key=lambda v:(v['side'],v['source_lines'])),key=lambda v:v['side']):
            ready=[]
            for v in g:
                z,h=v['split'],v['sheet']
                labels[z]['ordinary']+=1
                ids=v['usable'] if v['rule']=='strict' else []
                n=sum(b-a==1 for a,b in zip(ids,ids[1:]))
                labels[z]['tokens']+=len(ids)
                if n:
                    labels[z]['lines']+=1
                    groups[z].add(v['group'])
                    sides[z].add(v['side'])
                    events[z][h]+=n
                    byfold[z][v['fold']]+=n
                    if any(ready[:-1]):
                        assessed[z][h]+=n
                ready.append(bool(ids))
        for z,t in labels.items():
            a=saved['strict'][w][z]
            t.update(pairs=events[z].total(),sheets=len(events[z]),sides=len(sides[z]),groups=len(groups[z]))
            assert all(t[k]==a[k] for k in t)
            assert [assessed[z].total(),len(assessed[z])]==inventory[w][z][1]
            print(w,z,dict(t),[byfold[z][i] for i in range(5)],
                  *(round(x,5) for x in (t['lines']/t['ordinary'],t['pairs']/t['ordinary'],
                  t['pairs']/t['lines'],assessed[z].total()/t['pairs'],max(events[z].values())/t['pairs'],
                  t['pairs']**2/sum(k*k for k in events[z].values()))))
        for v in (events,assessed):
            a,b=v['train'],v['validation']
            union=set(a)|set(b)
            print('shared',len(set(a)&set(b)),'VAL fractions tokens, equal sheets',
                  b.total()/(a.total()+b.total()),sum(b[k]/(a[k]+b[k]) for k in union)/len(union))
if __name__=='__main__':
    assert __debug__
    run()
