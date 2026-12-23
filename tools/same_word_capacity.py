"""Even-center opportunity only. No flank measurements, grades or key exports."""
import ctypes as ct
from ctypes import wintypes as wt
from collections import Counter,defaultdict,deque
from itertools import combinations,product
from hashlib import sha256
import json,sqlite3,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import sheet_pair_input as src
import sheet_pair_layouts as geom
from same_word_plan import best,minimum
need=src.need
PINS={
    'sheet_pair_input.py':'f6702ced50c545b9c67894575b4d23659cd671f6421662b6b7846216092068b4',
    'sheet_pair_layouts.py':'4f287a8654247f94bdbc70dd7f53313181b8449956ad8fd2a626cc70c1527ce3',
    'local_pairs/pair_roster.py':'9cca9ed004d5a90ac2d6ef426e46ebbb9915f25a6e6ae1543f67e7a55426585f',
    'check_development_groups_20261220.py':'f9cbd658f807c7ff2fb837cfd2fddb659ea3e72b6a05ea9e450f4613fe24df37'}
EXPECTED={('IT','train'):[1861,1575,14251,12676],('IT','validation'):[1117,937,7763,6826],
          ('ZL','train'):[1862,679,5656,4977],('ZL','validation'):[1117,414,3077,2663]}

def pins():
    for p,h in PINS.items():
        need(sha256((ROOT/'tools'/p).read_bytes()).hexdigest()==h)

def centers(a,ids):
    u=set(ids)
    n=len(a)
    need(len(u)==len(ids) and all(type(i)==int and 0<=i<n for i in u))
    out=[]
    for i in range(2,n,2):
        if {i-2,i-1,i}<=u:
            x=a[i-1]
            need(type(x)==str and src.PLAIN.fullmatch(x))
            out.append((x,i==2,i==n-1,2*i<=n))
    return out

def project(r,h,hand,x,pinned_hand):
    need((r['page'],r['folio_group'],r['split'],h,hand,r['locus_type'],r['locus_id'],
          r['source_line_start'],r['source_line_end'],len(r['segments']))==
          (x['side'],x['group'],x['split'],x['sheet'],pinned_hand,x['kind'],x['address'],
           *x['source_lines'],x['slots']))
    need(r['source_id']==x['w'] and x['kind'] in ('P0','P1'))
    # The unchanged admission reader alone validates intact eligibility.
    rule,ids=src.admission(r)
    need((rule,ids)==(x['rule'],x['usable']))
    if rule!='strict':return None
    need(ids==list(range(x['slots'])) and len(ids)>=3)
    return centers(r['segments'],ids)

def edges(lines):
    keys=defaultdict(list)
    for i,row in enumerate(lines):
        for k in set(row):keys[k].append(i)
    return {e for vs in keys.values() for e in combinations(vs,2)}

def matching(n,E):
    # Augmenting forest with odd cycle contraction in a general undirected graph.
    G=[[] for _ in range(n)]
    for a,b in sorted(E):
        need(0<=a<b<n)
        G[a].append(b)
        G[b].append(a)
    seen=set()
    cap=0
    for i in range(n):
        if i in seen:continue
        comp={i}
        stack=[i]
        while stack:
            for v in G[stack.pop()]:
                if v not in comp:comp.add(v);stack.append(v)
        seen.update(comp)
        cap+=len(comp)//2
    mate=[-1]*n
    def augment(root):
        base=list(range(n))
        prev=[-1]*n
        outer={root}
        q=deque([root])
        def path(v):
            while True:
                v=base[v]
                yield v
                if mate[v]<0:return
                v=prev[mate[v]]
                need(v>=0)
        def arm(v,w,top,B):
            while base[v]!=top:
                B.update((base[v],base[mate[v]]))
                prev[v]=w
                w=mate[v]
                v=prev[w]
                need(v>=0)
        while q:
            v=q.popleft()
            for u in G[v]:
                if base[u]==base[v] or mate[v]==u:continue
                if u in outer:
                    ancestors=set(path(v))
                    top=next(t for t in path(u) if t in ancestors)
                    B=set()
                    arm(v,u,top,B)
                    arm(u,v,top,B)
                    for i in range(n):
                        if base[i] in B:
                            base[i]=top
                            if i not in outer:outer.add(i);q.append(i)
                elif prev[u]==-1:
                    prev[u]=v
                    if mate[u]<0:
                        while u>=0:
                            a=prev[u]
                            need(a>=0)
                            nxt=mate[a]
                            mate[a],mate[u]=u,a
                            u=nxt
                        return
                    outer.add(mate[u])
                    q.append(mate[u])
    for v in range(n):
        if mate[v]<0:augment(v)
    chosen={(a,b) for a,b in enumerate(mate) if b>a}
    need(chosen<=E and len(chosen)<=cap and all(b<0 or mate[b]==a for a,b in enumerate(mate)))
    return cap,len(chosen)

def test():
    x=dict(side='face',group='group',split='train',sheet='sheet',w='IT',kind='P0',
           address='face.1',source_lines=[42,42],slots=5,rule='strict',usable=list(range(5)))
    r=dict(page='face',folio_group='group',split='train',source_id='IT',locus_type='P0',
           locus_id='face.1',source_line_start=42,source_line_end=42,invalid_locus=False,
           locator='@',line_analysis_exclusions=[],inline_annotations=[],flags=[],
           line_analysis_eligible=True,boundaries=['certain']*4)
    def mask(s,meta=x):
        return project(dict(r,segments=list(s),strict_tokens=list(s)),'sheet',1,meta,1)
    need(mask('abcde')==mask(['llllllll','b','xx','d','i']))
    for key,value in [('kind','P1'),('w','ZL'),('side','other'),('source_lines',[1,1]),
                      ('split','validation'),('sheet','different'),('slots',6),('usable',[0,1,3,4])]:
        try: mask('abcde',dict(x,**{key:value}))
        except Exception:pass
        else:raise ValueError
    r['line_analysis_exclusions']=['drawing_interruption']
    need(mask('abcde',dict(x,rule='interruption',usable=[])) is None)
    class Guard:
        def __init__(self,s):self.s=s
        def __len__(self):return len(self.s)
        def __getitem__(self,i):
            need(i%2==1 and i+1<len(self.s))
            return self.s[i]
    for n in range(1,10):
        for mask in product([False,True],repeat=n):
            ids=[i for i,v in enumerate(mask) if v]
            out=centers(Guard('a'*n),ids)
            need(out==[('a',i==1,i==n-2,i+1<=n/2) for i in ids if i%2 and i-1 in ids and i+1 in ids])
    a=centers('abcde',range(5))
    need(a==centers('xbxdx',range(5)) and not edges([a,centers('axcye',range(5))]))
    need(edges([a,a])=={(0,1)})
    for j in range(1,4):
        k=list(a[0]);k[j]=not k[j]
        need(not edges([[a[0]],[tuple(k)]]))
    def brute(v,e):
        if not v:return 0
        a=min(v);left=v-{a}
        return max([brute(left,e)]+[1+brute(left-{i},e) for i in left if (a,i) in e])
    for n in range(1,7):
        pairs=list(combinations(range(n),2))
        for bits in product([0,1],repeat=len(pairs)):
            e={p for p,t in zip(pairs,bits) if t}
            c,m=matching(n,e)
            need(m==brute(set(range(n)),e)<=c)
    need(matching(4,{(0,1),(0,2),(0,3)})==(2,1))
    print('all graphs through six lines and all masks through nine positions verified')

def inventory():
    grants,design=src.scope()
    index={}
    total=defaultdict(lambda:[0,0,0,0])
    for w in src.VERSIONS:
        for x,hand in geom.layout(w):
            k=w,x['address']
            need(k not in index)
            index[k]=x,hand
    # Stream existing E2412 select into the projection instead of retaining original rows.
    src.identity()
    kernel=ct.WinDLL('kernel32',use_last_error=True)
    create=kernel.CreateFileW
    create.argtypes=[wt.LPCWSTR,wt.DWORD,wt.DWORD,ct.c_void_p,wt.DWORD,wt.DWORD,wt.HANDLE]
    create.restype=wt.HANDLE
    close=kernel.CloseHandle
    close.argtypes=[wt.HANDLE]
    h=create(str(src.DB),0x80000000,1,None,3,0x80,None)
    need(h not in (None,wt.HANDLE(-1).value))
    bank=defaultdict(list)
    try:
        src.identity()
        db=sqlite3.connect(src.DB.as_uri()+'?mode=ro&immutable=1',uri=True,cached_statements=0)
        try:
            db.execute('PRAGMA trusted_schema=OFF')
            db.execute('PRAGMA temp_store=MEMORY')
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            for r,sheet,hand in src.select(db,grants,design):
                w=r['source_id']
                x,ph=index.pop((w,r['locus_id']))
                a=project(r,sheet,hand,x,ph)
                del r
                counts=total[w,x['split']]
                counts[0]+=1
                if a is not None:
                    counts[1]+=1
                    counts[2]+=x['slots']
                    counts[3]+=x['slots']-1
                    bank[w,x['split'],sheet,x['side']].append((x['source_lines'][0],a))
            need(db.in_transaction and db.execute('PRAGMA database_list').fetchall()==[(0,'main',str(src.DB))])
        finally:db.close()
        src.identity()
    finally:need(close(h))
    need(total==EXPECTED and not index)
    tab=[]
    for (w,s,h,p),rows in bank.items():
        need(len(set(i for i,v in rows))==len(rows))
        lines=[v for i,v in sorted(rows)]
        e=edges(lines)
        c,m=matching(len(lines),e)
        tab.append((w,s,h,sum(map(len,lines)),len(e),len({i for pair in e for i in pair}),c,m))
    return tab

def summary(t):
    count=Counter()
    for _,_,h,_,_,_,_,m in t:
        if m:count[h]+=m
    n=sum(count.values())
    top=max(count.values(),default=0)
    c=sum(x[-2] for x in t)
    return dict(centers=sum(x[3] for x in t),edges=sum(x[4] for x in t),incident_lines=sum(x[5] for x in t),
        faces=sum(x[4]>0 for x in t),sheets=len(count),bound=c,matched=n,largest=top,after_loss=n-top,
        by_sheet_descending=sorted(count.values(),reverse=True),
        power={name:[u,float(best(u)[2])] for name,u in [('upper',c),('half',c//2),('matched',n),('half_matched',n//2)]})

if __name__=='__main__':
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode)
    pins()
    if sys.argv[1:]==['check']:test()
    elif sys.argv[1:]==['count']:
        dest=ROOT/'reports/same_word_capacity.json'
        try:
            need(minimum()==153 and not dest.exists())
            tab=inventory()
            out={w:{s:summary([x for x in tab if x[0]==w and s in ('all',x[1])]) for s in ('train','validation','all')} for w in src.VERSIONS}
            with dest.open('x') as f:json.dump(out,f,indent=2)
            print('complete')
        except BaseException:raise SystemExit('held')
    else:raise SystemExit('unknown')
