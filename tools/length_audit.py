"""Q. Independent row-order, equality, row-pair and certificate audits."""
from pathlib import Path
import json,sys,itertools,re,random
from collections import defaultdict,Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import length_stock as f
def projection(raw,w,d,R):
    # Walk complete stored order before filtering and independently tokenize the
    # punctuation-free stream into overlapping windows using rolling tuples.
    r=sorted((a for a,h,b in raw if a['source_id']==w),key=lambda a:a['_serial'])
    def structural(x):
        anno=x['inline_annotations']
        if x['invalid_locus'] or x['locator'] not in ('@','+','*'):return False
        if set(x['line_analysis_exclusions']).intersection(('truncated','linked_fragment','drawing_interruption','not_eva_witness')):return False
        return (all(re.fullmatch(r'%|\$|@[A-Z]=.',v) for v in anno)
            and anno.count('%')==int(x['raw_text'].startswith('<%>'))
            and anno.count('$')==int(x['raw_text'].endswith('<$>')))
    def zone(x):return [x['page'],x['locus_type'],x['transcriber']]+[x['effective_variables'].get(t) for t in 'IHL']
    hit=set();seen={};inv={}
    for left,x,right in zip(r,r[1:],r[2:]):
        if not x['line_analysis_eligible'] or x['flags'] or not x['strict_tokens'] or len(x['strict_tokens'])<3:continue
        if not all(structural(t) for t in (left,x,right)) or not zone(left)==zone(x)==zone(right):continue
        if x['locator']=='@' or right['locator']=='@':continue
        if left['paragraph_end'] or right['paragraph_start'] or x['paragraph_start'] or x['paragraph_end']:continue
        if any((x[k]-left[k],right[k]-x[k])!=(1,1) for k in ('_serial','locus_number')):continue
        b=d[x['page']][3];u,_,v=zone(x)[3:]
        if b not in tuple('12345') or not u or u in ('?','@') or v not in ['A','B']:continue
        t=x['text_without_comments'].replace('.','')
        if not re.fullmatch('[a-vxyz]{8,}',t):continue
        a=x['locus_id'];hit.add(a);z=R[a]
        assert z['m']==len(t) and z['stratum']==[b,u,v] and (z['split'],z['h'])==d[x['page']][1:3]
        for key,c in zip(zip(*(t[i:] for i in range(8))),z['classes'],strict=True):
            assert seen.setdefault(key,c)==c and inv.setdefault(c,key)==key
    assert hit==set(R) and set(inv)==set(range(len(inv)))
def enum(R):
    V=defaultdict(list);edges=set();flow=Counter()
    for a,r in R.items():V[tuple(r['stratum'])].append(a)
    for group in V.values():
        L=sorted(group,key=lambda a:R[a]['m'])
        for i,a in enumerate(L):
            pos=defaultdict(list)
            for c,z in enumerate(R[a]['classes'],4):pos[z].append(c)
            flow['same_sheet']+=sum(len(t)*(len(t)-1)//2 for t in pos.values())
            for b in L[i+1:]:
                for d,y in enumerate(R[b]['classes'],4):
                    for c in pos.get(y,()):
                        if R[a]['h']==R[b]['h']:flow['same_sheet']+=1
                        elif R[b]['m']-R[a]['m']<=7:flow['small_delta']+=1
                        else:edges.add(((a,c),(b,d)))
    if edges:flow['offered']=len(edges)
    return sorted(edges),flow
def verify(G,z):
    mat=[tuple(sorted(tuple(x) if isinstance(x,list) else x for x in pair)) for pair in z['matching']]
    rem={tuple(x) if isinstance(x,list) else x for x in z['removed']}
    V=set(itertools.chain.from_iterable(G))
    assert z['n']==len(V) and set(mat)<=set(G) and len(set(itertools.chain.from_iterable(mat)))==2*len(mat)
    assert rem<=V
    parent={k:k for k in V-rem}
    def root(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    for i,j in G:
        if i in parent and j in parent:parent[root(i)]=root(j)
    odd=sum(x%2 for x in Counter(root(u) for u in parent).values())
    assert z['odd']==odd and 2*z['size']==2*len(mat)==len(V)+len(rem)-odd
def audit(F,O):
    for w in f.W:
        R=F[w]['rows'];E,t=enum(R)
        assert (E,t)==f.offers(R) and t==O[w]['flow']
        for k in ('all','out20'):
            U={x:y for x,y in R.items() if k=='all' or y['h'].partition('-')[0]!='q20'}
            V,_=enum(U) if k!='all' else (E,t)
            z=O[w][k]
            assert len(V)==z['pairs'] and len(U)==z['admitted']
            assert Counter(U[a]['split']+'/'+U[b]['split'] for (a,c),(b,d) in V)==z['splits']
            for tag,p in z['cert'].items():
                def field(t):
                    a,c=t;h=U[a]['h']
                    return dict(site=t,row=a,sheet=h,gathering=h.partition('-')[0])[tag]
                G={tuple(sorted(map(field,e))) for e in V if field(e[0])!=field(e[1])}
                assert len(G)==p['edges']
                verify(G,p)
    assert json.loads(f.src.encode(f.report(F)))==O
def test():
    def make(page,a,i,j,start):
        t=[a[:i],a[i:j],a[j:]]
        return [dict(source_id='IT',locus_id=page+'.'+str(n),page=page,locus_number=n,locus_type='P0',transcriber='T',
            effective_variables={'I':'H','H':'1','L':'A'},folio_group=page,split='train',locator='+' if n>1 else '@',
            raw_text='.'.join(t),text_without_comments='.'.join(t),inline_annotations=[],paragraph_start=False,
            paragraph_end=False,_serial=start+n,segments=t,strict_tokens=t,boundaries=['certain']*2,flags=[],
            source_line_start=start+n,line_analysis_eligible=True,invalid_locus=False,line_analysis_exclusions=[]) for n in (1,2,3)]
    d={p:(p,'train','q'+str(j)+'-a','1') for j,p in enumerate(('a','b'),1)}
    def rows(L):
        raw=[(x,*d[x['page']][2:]) for x in L]
        z=f.mask(f.src.index(raw)['IT'],d)['rows']
        projection(raw,'IT',d,z)
        return z
    a='abcdefgh';p=make('a',a,2,4,0)
    z=rows(p+make('b',a*2,2,4,3))
    assert z==rows(make('a',a,3,5,0)+make('b',a*2,5,7,3))
    assert f.offers(z)==enum(z) and f.offers(z)[0]==[(('a.2',4),('b.2',4)),(('a.2',4),('b.2',12))]
    assert not f.offers(rows(p+make('b',a+a[:7],2,4,3)))[0]
    for i,patch in [(0,{'invalid_locus':True}),(2,{'_serial':4}),(2,{'locator':'@'}),(2,{'locus_type':'P1'}),
        (2,{'locus_number':4,'locus_id':'a.4'}),(1,{'flags':['x']}),(1,{'line_analysis_exclusions':['drawing_interruption']}),
        (0,{'raw_text':'ab.cd.efgh<$>','inline_annotations':['$'],'paragraph_end':True})]:
        m=[dict(x) for x in p];m[i].update(patch);assert rows(m)=={}
    assert rows(p[:1]+p[2:])=={}
    for field,val in [('h','q1-a'),('stratum',['1','S','A']),('stratum',['2','H','A']),('stratum',['1','H','B'])]:
        assert not f.offers(dict(z,**{'b.2':dict(z['b.2'],**{field:val})}))[0]
    g=random.Random(129151)
    for _ in range(80):
        R={str(j):dict(h=g.choice(['q1-a','q1-b','q2-a','q3-b']),m=n,classes=g.choices(range(9),k=n-7),stratum=[g.randrange(2)]) for j,n in enumerate(g.choices([8,9,16,17,25],k=6))}
        assert enum(R)==f.offers(R)
    for mask in range(1024):
        G=[e for i,e in enumerate(itertools.combinations(range(5),2)) if mask>>i&1]
        z=f.packing(G);verify(G,z)
        assert z['size']==max(len(m) for k in range(3) for m in itertools.combinations(G,k) if len(set(itertools.chain.from_iterable(m)))==2*k)
if __name__=='__main__':
    f.safe();test()
    if sys.argv[1:]==['verify']:
        assert f.bind()==f.read('pins')
        audit(f.read('frame'),f.read('counts'))
    else:assert sys.argv[1:]==['test']
    print('ok')
