"""Exact line hits against frozen original donors. Independent seed checkpoints."""
import json,sys,random,gzip,math,time,os
from collections import defaultdict,Counter
from pathlib import Path
from hashlib import sha256
sys.path.insert(0,str(Path(__file__).resolve().parent))
import passage_frame as frame
from passage_frame import W,need,L,encode,P,block
RUN=P/'run'
V=RUN/'private'
N=199
ARMS=('tri','word')
def graph(t):
    lists=defaultdict(list)
    for j in range(len(t)-2):lists[t[j:j+2]].append(t[j+1:j+3])
    return t[:2],t[-2:],dict(lists)
def spell(n,start,root,orders):
    out=[start]
    u=start
    for _ in range(n-2):
        u=orders[u].pop()
        out.append(u[1])
    need(u==root)
    return ''.join(out)
def tree(root,lists,rng):
    fixed={root}
    tip={}
    steps=0
    for a in lists:
        u=a
        while u not in fixed:
            steps+=1
            need(steps<=100000)
            choices=lists[u]
            tip[u]=rng.randrange(len(choices)) if len(choices)>1 else 0
            u=choices[tip[u]]
        u=a
        while u not in fixed:
            fixed.add(u)
            u=lists[u][tip[u]]
    return tip
def orders(root,lists,last,rng):
    stacks={}
    for v,choices in lists.items():
        bag=choices.copy()
        if v!=root:
            e=bag.pop(last[v])
            if len(bag)>1:rng.shuffle(bag)
            bag.insert(0,e)
        elif len(bag)>1:rng.shuffle(bag)
        stacks[v]=bag
    return stacks
def tri(t,g,rng):
    start,root,lists=g
    s=spell(len(t),start,root,orders(root,lists,tree(root,lists,rng),rng))
    need(s[:2]==start and s[-2:]==root)
    if t!=s:need(sorted(zip(t,t[1:],t[2:]))==sorted(zip(s,s[1:],s[2:])))
    return s
def blocks(bank,pages):
    bins=defaultdict(list)
    for i,row in enumerate(bank):
        for j in range(1,len(row)-1):
            bins[block(pages[i],row[j])].append((i,j))
    return [slots for slots in bins.values() if len({bank[i][j] for i,j in slots})>1]
def words(bank,bins,rng):
    result=[list(t) for t in bank]
    for slots in bins:
        bag=[bank[i][j] for i,j in slots]
        rng.shuffle(bag)
        for (i,j),new in zip(slots,bag):
            old=bank[i][j]
            need((len(old),old[0],old[-1])==(len(new),new[0],new[-1]))
            result[i][j]=new
    return list(map(''.join,result))
def index(lines,qs):
    db=defaultdict(int)
    for s,q in zip(lines,qs,strict=True):
        for i in range(len(s)-L+1):db[s[i:i+L]]|=1<<q
    return dict(db)
def hits(lines,qs,db):
    masks=[]
    for s,q in zip(lines,qs,strict=True):
        v=0
        for j in range(len(s)-L+1):v|=db.get(s[j:j+L],0)
        masks.append(v&~(1<<q))
    return masks
def rates(qs,masks,n):
    sizes=Counter(qs)
    yes=Counter()
    lost=Counter()
    for q,m in zip(qs,masks,strict=True):
        need(m>=0 and m<1<<n and not m&(1<<q))
        if m:
            yes[q]+=1
            if m&(m-1)==0:lost[q,m.bit_length()-1]+=1
    scale=math.lcm(*sizes.values())
    result=[]
    need(set(sizes)==set(range(n)) and n>1)
    for drop in [-1]+list(range(n)):
        numerator=sum((yes[q]-lost[q,drop])*(scale//sizes[q]) for q in sizes if q!=drop)
        result.append([numerator,scale*(n-int(drop>=0))])
    return result
def seed(w,k,i):
    return int.from_bytes(sha256(f'passage15-{w}-{k}-{i}'.encode()).digest(),'big')
def store(path,d):
    need(not path.exists())
    tmp=path.with_suffix('.part')
    b=gzip.compress(encode(d),compresslevel=2,mtime=0)
    with tmp.open('wb') as f:f.write(b)
    need(tmp.read_bytes()==b)
    tmp.rename(path)
def read(p):return json.loads(gzip.decompress(p.read_bytes()))
def evidence(lines,qs,db,n,original):
    m=hits(lines,qs,db)
    return dict(masks=m,rates=rates(qs,m,n),changed=sum(x!=y for x,y in zip(original,lines,strict=True)))
def batch(folder,w,k,bank,pages,qs,n,indices):
    original=list(map(''.join,bank))
    db=index(original,qs)
    plans=list(map(graph,original)) if k=='tri' else blocks(bank,pages)
    for i in indices:
        p=folder/f'{w}.{k}.{i}.gz'
        sd=seed(w,k,i)
        if p.exists():
            need(read(p)['seed']==sd)
            continue
        rng=random.Random(sd)
        sample=words(bank,plans,rng) if k=='word' else [
            tri(t,g,rng) for t,g in zip(original,plans,strict=True)]
        store(p,dict(seed=sd,lines=sample,**evidence(sample,qs,db,n,original)))
        if i%25==24 or i==N-1:print(w,k,i+1,round(time.monotonic()-started,1),flush=True)
def prepare():
    meta,banks=frame.load()
    need(encode(meta)==(P/'support.json').read_bytes() and all(meta[w]['support'] for w in W))
    V.mkdir(parents=True)
    payload={}
    for w in W:
        keys=sorted(banks[w])
        rows=[meta[w]['rows'][k] for k in keys]
        gathers=sorted({r['q'] for r in rows})
        bank=[banks[w][k] for k in keys]
        qs=[gathers.index(r['q']) for r in rows]
        pages=[r['page'] for r in rows]
        payload[w]=[keys,bank,pages,qs,gathers]
    store(V/'input.gz',payload)
    frame.write('run/input.json',dict(sha=sha256((V/'input.gz').read_bytes()).hexdigest()))
def run():
    need(json.loads((RUN/'input.json').read_bytes())['sha']==sha256((V/'input.gz').read_bytes()).hexdigest())
    data=read(V/'input.gz')
    for w in W:
        keys,bank,pages,qs,gathers=data[w]
        path=V/f'{w}.original.gz'
        if not path.exists():
            lines=list(map(''.join,bank))
            store(path,evidence(lines,qs,index(lines,qs),len(gathers),lines))
        for k in ARMS:batch(V,w,k,bank,pages,qs,len(gathers),range(N))
    need(sum(p.stat().st_size for p in V.iterdir())<150*1024**2)
    frame.write('run/hashes.json',{p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(V.glob('*.gz'))})
if __name__=='__main__':
    need(__debug__ and sys.flags.isolated and sys.flags.no_site)
    started=time.monotonic()
    frame.pin('freeze.json')
    need(not (RUN/'hashes.json').exists())
    if sys.argv[1:]==['once']:prepare()
    else:need(sys.argv[1:]==['resume'])
    run()
