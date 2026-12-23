"""Development-only bound on gathering-matched comparisons from layout and site counts."""
import sys,json,csv,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from herb_frame import src,pins,verify,ROOT,OUT,need,quire,classify,VIEWS,ARMS

def exact(a,b):
    if not a or not b:return 0
    h=min(a)
    return max([exact(a-{h},b)]+[1+exact(a-{h,t},b-{h,t}) for t in b-{h}])
def bound(a,b):
    # Roles can overlap. Each physical sheet can be spent just once.
    return min(len(a),len(b),len(a|b)//2)
def check():
    for bits in itertools.product(range(4),repeat=5):
        a,b=({i for i,k in enumerate(bits) if k&j} for j in (1,2))
        need(exact(a,b)==bound(a,b))
def summarize():
    pins()
    verify('freeze.json')
    grants,design=src.scope()
    fn='results/feasibility/hand_section_crossing.json'
    raw=(ROOT/fn).read_bytes()
    need(src.roster.oid(raw)==src.roster.META[fn])
    pages=json.loads(raw)['pages']
    doc=json.loads((OUT/'opportunity.json').read_bytes())
    ro,Q=classify(pages,design,grants)
    need(len(ro)==169 and ro==doc['roster'])
    # Independently decode the source tags rather than the normalized labels.
    from ast import literal_eval
    groups={}
    for p in pages:
        key=None
        if len(p['source_HLI'])==1:
            key={('1','A','H'):'H1',('1','A','P'):'P1',('2','B','H'):'H2',('2','B','B'):'B2'}.get(literal_eval(p['source_HLI'][0]))
        r=ro[p['page']]
        if r['why']=='unresolved':continue
        need(key==r['cell'])
        if key:groups[p['page']]=key
    need(len(groups)==108)
    out=[]
    for label,x,y in [('first','H1','P1'),('second','H2','B2'),('excluded','H1','H2')]:
        pool={p for p,c in groups.items() if c in (x,y) and
              (quire(ro[p]['sheet']) in Q if label=='excluded' else ro[p]['why']=='candidate')}
        qs=Q if label=='excluded' else set(quire(ro[p]['sheet']) for p in pool)
        for w,m in [('metadata','only')]+list(itertools.product(VIEWS,ARMS)):
            data=doc['counts'][w][m]['sites'] if w!='metadata' else None
            totals=[]
            for q in sorted(qs,key=lambda s:int(s[1:])):
                r=dict(pair=label,view=w,mask=m,q=q)
                ab=[]
                for l,c in zip(('A','B'),(x,y)):
                    ps=[p for p in pool if groups[p]==c and quire(ro[p]['sheet'])==q and
                        (not data or data[p]['tokens'])]
                    a={ro[p]['sheet'] for p in ps}
                    ab.append(a)
                    r[l]=c
                    r[l+'_sheets']=len(a)
                    for split in ('train','validation'):
                        pp=[p for p in ps if ro[p]['split']==split]
                        r[l+split+'_sides']=len(pp)
                        r[l+split+'_sheets']=len(set(ro[p]['sheet'] for p in pp))
                        r[l+split+'_sites']=sum(data[p]['tokens'] for p in pp) if data else ''
                a,b=ab
                need(bound(a,b)==exact(a,b))
                r.update(shared=len(a&b),choices=len(a)*len(b)-len(a&b),disjoint=bound(a,b),
                         exclude_shared=min(len(a-b),len(b-a)))
                totals.append(r)
            n=sum(t['disjoint'] for t in totals)
            for r in totals:r['others']=n-r['disjoint']
            print(label,w,m,n,min(r['others'] for r in totals))
            out.extend(totals)
    with (OUT/'scope.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)
if __name__=='__main__':
    check()
    summarize()
