"""Released side geometry and admitted ordinals only. No images or spellings."""
from collections import Counter,defaultdict
from hashlib import sha256
from pathlib import Path
import json,math,sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from sheet_pair_layouts import scope,ROOT,need,read,PIN,OUT

BASE=ROOT/'results/preparation/phase1'


def checked(name,digest):
    raw=(BASE/name).read_bytes()
    need(sha256(raw).hexdigest()==digest)
    return json.loads(raw)


def summarize(pages,widths):
    sheets=defaultdict(lambda:defaultdict(list))
    for side,r in pages.items():
        n=widths[side]
        if n>=44:
            z=r['records'][0]
            sheets[tuple(r['sheet'])][r['leaf']].append((r['side'],r['split'],z[1],z[2],n//44))
    classes=Counter(tuple(sorted(tuple(sorted(s)) for s in leaves.values())) for leaves in sheets.values())
    return dict(sides=sum(n>=44 for n in widths.values()),sheets=len(sheets),
                exchangeable=sum(i for i in classes.values() if i>1),
                disjoint=sum(i//2 for i in classes.values()),orders=math.prod(math.factorial(i) for i in classes.values()))


def main():
    _,d=scope()
    geo=checked('herbal_geometry.json','fa679a9803eb8eeb23de9208a671cb54038564ff86a8c559d26ac870f959852b')
    old=checked('herbal_word_support/counts.json','6ffb857617a680ffa1a089654dbf939363821b6f12ff835fc1ca5fd6a758796a')['by_side']
    pages={}
    sheets={}
    per=defaultdict(Counter)
    for r in geo['pages']:
        side=r['page']
        need(side in d and d[side][:2]==('f'+str(r['leaf']),r['split']))
        if r['individual_canvas'] and r['shared_metadata']:
            need(side not in pages)
            pages[side]=r
            h=d[side][2]
            need(sheets.setdefault(h,tuple(r['sheet']))==tuple(r['sheet']))
    need(set(old)==set(pages) and len(old)==80 and len(sheets)==len(set(sheets.values()))==25)
    exp=read('exposure',read('coverage',PIN)['exposure'])
    for x in exp:
        p=x['side']
        if p in pages:
            need(d[p][:3]==(x['group'],x['split'],x['sheet']))
            per[p]['local'+x['w']]+=len(x['usable'])
            if x['rule']=='strict':
                per[p]['strict'+x['w']]+=len(x['usable'])
    out={}
    for a in ('old','strict','local'):
        widths={w:{p:(old[p][w] if a=='old' else per[p][a+w]) for p in pages} for w in ('IT','ZL')}
        widths['both']={p:min(widths[w][p] for w in ('IT','ZL')) for p in pages}
        for w,t in widths.items():
            before={p for p,r in old.items() if r[w]>=44}
            after={p for p,n in t.items() if n>=44}
            v=summarize(pages,t)
            v.update(gained=len(after-before),lost=len(before-after),
                     by_sheet=dict(Counter(d[p][2] for p in sorted(after))))
            out[a+'_'+w]=v
            print(a,w,{k:n for k,n in v.items() if k!='by_sheet'})
    need([out['old_both'][k] for k in ('sides','sheets','exchangeable','disjoint','orders')]==[28,16,9,4,48])
    need(out['old_IT']['sides']==36 and out['old_ZL']['sides']==28)
    raw=(json.dumps(out,sort_keys=True,indent=1)+'\n').encode()
    path=OUT/'plant_support.json'
    if path.exists():
        need(raw==path.read_bytes())
    else:
        with path.open('xb') as f:
            f.write(raw)


if __name__=='__main__':
    main()
