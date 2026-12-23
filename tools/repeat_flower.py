"""Two-face capacity only. Read two pinned metadata records under the positive scope."""
from pathlib import Path
from hashlib import sha256
from collections import defaultdict,Counter
from fractions import Fraction as F
from itertools import product,chain
import json,sys,math
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_input as src
from same_word_capacity import pins
from sheet_pair_input import need
P=src.ROOT/'reports/repeat_allocation'
def meta(path,digest):
    b=(src.ROOT/path).read_bytes()
    need(sha256(b).hexdigest()==digest)
    return json.loads(b)
def design():
    pins()
    grants,addr=src.scope()
    original=meta('results/preparation/phase1/herbal_geometry.json','fa679a9803eb8eeb23de9208a671cb54038564ff86a8c559d26ac870f959852b')
    earlier=meta('reports/blue/denominators.json','2a8b1a7ac69bfdd29636382f2b1a5662d0f2b008571b26a76448d244e9e1ff53')
    roster=earlier['roster']
    used=set()
    for page in original['pages']:
        if not (page['individual_canvas'] and page['shared_metadata']):continue
        k=page['page']
        g,split,h,_=addr[k]
        side=page['side']
        need(g=='f'+str(page['leaf']) and k==g+side and side in ('r','v') and page['leaf'] in page['sheet'])
        r=roster[k]
        need(page['split']==grants[g]==r['split']==split and h==r['sheet'] and h.split('-')[0]==r['quire'])
        need(r['leaf']==page['leaf'] and page['prior_palette']==r['listed'] and k not in used)
        used.add(k)
    need(set(roster)==used and len(used)==80 and len({r['sheet'] for r in roster.values()})==25)
    groups=defaultdict(Counter)
    dec=earlier['decisions']
    need(set(dec)=={str(r['leaf']) for r in roster.values()} and len(dec)==41)
    for n,label in dec.items():
        if label!='pair':continue
        x,y=[roster['f'+n+f] for f in 'rv']
        need(x['sheet']==y['sheet'] and x['split']==y['split'] and x['listed'] and y['listed'])
        need(min(z[w] for w in ('IT','ZL') for z in (x,y))>=10)
        groups[x['quire']][x['sheet']]+=1
    result={q:sorted(v.values()) for q,v in sorted(groups.items())}
    need(len(result)==7 and sum(map(len,result.values()))==19 and sum(map(sum,result.values()))==28)
    return result

def mass(m,p,v,mode):
    d=2*p*(1-p)
    if mode=='independent':return 1-(1-v*d)**m
    if mode=='shared_trait':return d*(1-(1-v)**m)
    need(mode=='shared_visible_discordance')
    return d*v
def law(groups,p,v,mode):
    joint={(0,0):F(1)}
    for sizes in groups:
        q=[F(1)]
        for m in sizes:
            z=mass(m,p,v,mode)
            q=[(1-z)*a+z*b for a,b in zip(q+[0],[0]+q)]
        new=defaultdict(F)
        for (n,r),u in joint.items():
            for j,a in enumerate(q):new[n+j,max(j,r)]+=u*a
        joint=new
    out=defaultdict(F)
    for (n,r),u in joint.items():out[n-r]+=u
    need(sum(out.values())==1)
    return {k:t for k,t in out.items() if t}
def test():
    # Independently enumerate both face outcomes and visibility.
    groups=[[2],[1]]
    for p,v,mode in product([F(1,10),F(1,2)],[F(7,10),F(1)],modes):
        brute=defaultdict(F)
        m=3 if mode=='independent' else 2
        n=2 if mode=='shared_visible_discordance' else 3
        for traits in product((0,1),repeat=2*m):
            d=[x!=y for x,y in zip(traits[::2],traits[1::2])]
            for seen in product((0,1),repeat=n):
                chance=p**sum(traits)*(1-p)**(2*m-sum(traits))*v**sum(seen)*(1-v)**(n-sum(seen))
                a=(d[0] and seen[0]) or (d[m-2] and seen[n-2])
                b=d[-1] and seen[-1]
                brute[min(int(a),int(b))]+=chance
        need(brute==law(groups,p,v,mode))
    # Nontrivial maximum over multiple unequal blocks
    for groups in ([[1,2],[2,2,1],[2]],[[1],[1],[2],[1,1]]):
        for mode in modes:
            p,v=F(1,4),F(7,10)
            z=[mass(j,p,v,mode) for j in chain.from_iterable(groups)]
            out=defaultdict(F)
            for mask in product((0,1),repeat=len(z)):
                it=iter(mask)
                fewest=min(sum(t for j,t in enumerate(rows) if j!=k) for rows in
                     [[sum(next(it) for _ in g) for g in groups]] for k in range(len(groups)))
                out[fewest]+=math.prod(q if i else 1-q for i,q in zip(mask,z))
            need(out==law(groups,p,v,mode))
    print('PASS independent face and visibility enumeration and all single gathering omissions')
modes=('independent','shared_trait','shared_visible_discordance')
def run():
    data=design()
    groups=list(data.values())
    caps=list(map(len,groups))
    ranges={}
    for counts in product(*(range(k+1) for k in caps)):
        n=sum(counts)
        x=n-max(counts)
        if n in ranges:ranges[n]=[min(x,ranges[n][0]),max(x,ranges[n][1])]
        else:ranges[n]=[x,x]
    for n in ranges:
        lo=max(0,n-max(caps))
        hi=n-next(k for k in range(max(caps)+1) if sum(min(k,c) for c in caps)>=n)
        need([lo,hi]==ranges[n])
    print(data,ranges)
    cases=[]
    for p,v,mode in product([F(1,10),F(1,4),F(1,2)],[F(1),F(7,10)],modes):
        dist=law(groups,p,v,mode)
        prob=sum(z for k,z in dist.items() if k>=6)
        print(p,v,mode,round(float(prob),6))
        cases.append(dict(p=str(p),joint_visibility=str(v),mode=mode,tail=str(prob),mass={k:str(z) for k,z in dist.items()}))
    b=json.dumps(dict(leaves_per_sheet=data,ranges=ranges,cases=cases),indent=1).encode()+b'\n'
    dest=P/'flower.json'
    if dest.exists():need(dest.read_bytes()==b)
    else:
        with dest.open('xb') as f:f.write(b)
if __name__=='__main__':
    need(sys.flags.isolated and sys.flags.no_site and __debug__ and sys.dont_write_bytecode)
    test()
    if sys.argv[1:]==['metadata']:run()
    else:need(sys.argv[1:]==['test'])
