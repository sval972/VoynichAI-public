"""Post-stop independent checks on counts and anonymous inventions only."""
import json,sys,hashlib
from pathlib import Path
from collections import Counter,defaultdict
D=Path(__file__).resolve().parents[1]/'reports/blue/denominators.json'
def coverage(layout,labels):
    # Every eligible slot repeats the one invented witness-word on that sheet.
    def shape(word):return word[0],word[-1],min(len(word),8)
    total=Counter()
    for h,(q,n) in layout.items():
        other={labels[t] for t in layout if t!=h}
        far={labels[t] for t in layout if layout[t][0]!=q}
        for k,f in [('word',str),('shape',shape)]:
            u=f(labels[h])
            if u in set(map(f,other)):total[k]+=n
            if u in set(map(f,other))-set(map(f,far)):total[k+'-local']+=n
    return total

def main():
    data=D.read_bytes()
    assert hashlib.sha256(data).hexdigest()=='2a8b1a7ac69bfdd29636382f2b1a5662d0f2b008571b26a76448d244e9e1ff53'
    t=json.loads(data)
    r=t['roster']
    m=t['masks']
    sides=defaultdict(list)
    for p,view in m.items():
        assert set(view)=={'IT','ZL'}
        for w,lines in view.items():
            ids={(j,i) for j,reason,n,use,d in lines for i in use if 0<=i<n and not d and reason in ('strict','uncertain')}
            assert len(ids)==sum(len(line[3]) for line in lines)==r[p][w]
        if min(r[p]['IT'],r[p]['ZL'])>=10:sides[p[:-1]].append(p)
    pairs=[sorted(v) for v in sides.values() if len(v)==2]
    assert {str(r[x]['leaf']) for x,y in pairs}=={n for n,reason in t['decisions'].items() if reason=='pair'}
    for x,y in pairs:
        assert x[:-1]==y[:-1] and x[-1]+y[-1]=='rv'
        assert all(r[x][a]==r[y][a] for a in ('sheet','split','hand','variety','davis','quire'))
    for clean in (False,True):
        kept=[(x,y) for x,y in pairs if not clean or max(abs(r[z]['residual']) for z in (x,y))<=1]
        c=Counter(r[x]['sheet'] for x,y in kept)
        q=Counter(h.split('-')[0] for h in c)
        print(len(kept),len(c),q,Counter((r[x]['hand'],r[x]['variety']) for x,y in kept))
        for w in ['IT','ZL']:
            layout={h:(h.split('-')[0],sum(r[z][w] for a in kept for z in a if r[z]['sheet']==h)) for h in c}
            total=sum(n for _,n in layout.values())
            cap=sum(n for g,n in layout.values() if q[g]>1)
            print(w,total,cap,'max sheet tokens',max(n for _,n in layout.values()))
            abc='abcdefghijklmnopqrstuvxyz'
            all_=coverage(layout,{h:'aaa' for h in c})
            apart=coverage(layout,{h:s*3 for h,s in zip(c,abc)})
            same=coverage(layout,{h:'a'+s+'a' for h,s in zip(c,abc)})
            local=coverage(layout,{h:abc[int(g[1:])]*3 for h,(g,n) in layout.items()})
            assert not apart and same=={'shape':total}
            assert all_=={'word':total,'shape':total}
            assert local=={k:cap for k in ('word','shape','word-local','shape-local')}
    print('PASS')
if __name__=='__main__':main()
