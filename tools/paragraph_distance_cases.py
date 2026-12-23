"""E2414 fixed runners. Never persist a token or an address with a lexical score."""
import hashlib,json,sys,time,random
from pathlib import Path
from dataclasses import replace
from collections import defaultdict,Counter
sys.path.insert(0,str(Path(__file__).resolve().parent))
import paragraph_distance as p, paragraph_distance_score as s, paragraph_distance_audit as a
import sheet_pair_recipes as t

ARMS=('geometry','drift','copy','reset')
VIEWS=('IT','ZL')
PIN=p.OUT/'binding.json'

def fetch(k):
    return json.loads((p.OUT/(k+'.json')).read_bytes())

def pins():
    paths=[Path(__file__).parent/(k+'.py') for k in (
        'paragraph_distance','paragraph_distance_score','paragraph_distance_scope','paragraph_distance_cases',
        'paragraph_distance_audit','check_paragraph_distance','check_paragraph_distance_score',
        'sheet_pair_recipes','sheet_pair_input','sheet_pair_layouts','sheet_pair_coverage','check_development_groups_20261220')]
    paths+=[p.OUT/(k+'.json') for k in ('geometry','inventory','discordant_joins')]
    paths+=[p.src.ROOT/'experiments'/k for k in ('E2414_PARAGRAPH_DISTANCE.md','E2414_CONTROL_LOCK.md','PARAGRAPH_DISTANCE_OPPORTUNITY.md')]
    return {q.name:hashlib.sha256(q.read_bytes()).hexdigest() for q in paths}

def projection():
    geo=fetch('geometry')
    views={w:[p.Row(**(r|dict(zone=tuple(r['zone']),ids=tuple(r['ids'])))) for r in geo[w]] for w in VIEWS}
    replay([r for group in views.values() for r in group])
    return views

def replay(rows):
    for key,artifact in zip(('inventory','geometry','discordant_joins'),p.inventory(rows)):
        assert json.loads(json.dumps(artifact))==fetch(key)

def generate(arm,i,layout):
    bank={}
    last=[]
    seg=None
    old=None
    for r in layout:
        rng=random.Random(f'E2414/{arm}/{i}/{r.page}/{r.number}')
        if old is None or old.page!=r.page or r.serial!=old.serial+1 or r.number!=old.number+1:
            last=[]
            seg=None
        if r.opening or seg is None or old.end:
            seg=r.number
        full=[]
        for pos in range(r.n):
            u,v,b=rng.random(),rng.random(),rng.randrange(64)
            if arm=='geometry':
                # Only width, role and position. No page or paragraph lexicon.
                tag=(r.n//4,int(r.opening),int(r.end),3*pos//r.n)
                x=('class',tag,b%8) if u<.65 else ('common',b)
            elif arm=='drift':
                x=('moving',int(2*r.number+128*u))
            elif arm=='copy':
                x=last[int(len(last)*v)] if last and u<.45 else ('ordinary',b)
            elif arm=='reset':
                x=('p',r.page,seg,b) if u<.60 else ('ordinary',b)
            else:
                raise ValueError
            full.append(x)
        bank[r.view,r.key]=tuple(full[j] for j in r.ids)
        last=full
        old=r
    return bank

def analyze(layout,bank,subset=None,short=False):
    wins=p.scan(layout)[0]
    test=a.eligible(layout)
    assert {z[2].key:p.orient(z)[0] for z in wins}=={k:v[1] for k,v in test.items()}
    if subset is not None:
        wins=[t for t in wins if t[2].key in subset]
        assert len(wins)==len(subset)
    table={}
    for near in ([False] if short else [False,True]):
        out=s.score(wins,bank,near,detail=not short,boot=not short and not near)
        a.verify(layout,bank,out,near,subset)
        table['unequal_one' if near else 'exact']=out
    return table

def cases(arm):
    layouts=projection()
    output=[]
    for i in range(20):
        item={w:analyze(g,generate(arm,i,g),short=True)['exact'] for w,g in layouts.items()}
        item['both']=all(item[v]['call'] for v in VIEWS)
        output.append(item)
        if (i+1)%5==0:
            print(arm,i+1,'audited',flush=True)
    p.save(arm,output)
    print(arm,[sum(row[k]['call'] for row in output) for k in VIEWS],sum(row['both'] for row in output))

def directions():
    raw=t.raw('65061-h.htm','dbe92043d7888caf7da1be54bde0ab577bf5db8dcaa6d5c907421f59fb1626ff').decode('utf8')
    body=raw[raw.index('<body'):raw.index('</body>')+7]
    assert not any(z in body.lower() for z in ('<!entity','<!doctype','<script'))
    root=t.ET.fromstring(body.replace('&nbsp;',' ').replace('&bull;','*'))
    names={}
    for j,h in enumerate(root):
        if h.tag=='div':
            for title in h.iter('h2'):
                v=' '.join(''.join(title.itertext()).split())
                if v.startswith('CHAPTER '):
                    names[j]=v.split()[1]
    assert len(names)==38 and list(names.values())[2]=='III' and list(names.values())[36]=='XXXVII'
    index={h:[] for h in list(names.values())[2:36]}
    for j,words in t.recipes(root):
        assert words
        index[names[max(k for k in names if k<j)]].append(words)
    assert sum(map(len,index.values()))==688 and sum(len(v) for g in index.values() for v in g)==32536
    return index

def cook(index,shift):
    bank={}
    layout=[]
    for h,recipes in index.items():
        rows=[]
        ends=[]
        for rec in recipes:
            rows.extend(rec[i:i+8] for i in range(0,len(rec),8))
            ends.append(len(rows))
        cuts={i for i in ends[:-1]}
        if shift:
            cuts={i%(len(rows)-1)+1 for i in cuts}
        for i,words in enumerate(rows,1):
            n=len(words)
            r=p.Row('R',h,h,'recipe',i,n,tuple(range(1,n-1)),i==1 or i-1 in cuts,
                    i==len(rows) or i in cuts,('R',),True,'+' if i>1 else '@',i,0)
            bank['R',r.key]=tuple(words[1:-1])
            layout.append(r)
    return layout,bank

def farmer():
    index=directions()
    out={}
    pairs=[]
    for k,flag in [('true',False),('shift',True)]:
        g,b=cook(index,flag)
        z=analyze(g,b)
        wins,losses,_,_=p.scan(g)
        pairs.append({r[2].key for r in wins})
        allkeys=keys(g)
        z.update(geometry=p.summary(wins),losses=losses,
                 chapter={h:[len(v),sum(r.page==h for r in g)] for h,v in index.items()},
                 widths=Counter(r.n for r in g if r.end and (r.page,r.number+1) in allkeys),
                 rows=len(g))
        out[k]=z
        print(k,len(wins),z['exact']['means'],z['exact']['call'])
    out['shared_centers']=len(set.intersection(*pairs))
    p.save('farmer',out)

def keys(g):
    return {x.key for x in g}

def development():
    for k in ARMS:
        assert len(fetch(k))==20
    assert fetch('farmer')['true']['rows']>0
    rows,bank=p.project(p.src.read(),True)
    replay(rows)
    v={w:[r for r in rows if r.view==w] for w in VIEWS}
    joined=set.intersection(*(set(a.eligible(g)) for g in v.values()))
    assert len(joined)==728==fetch('inventory')['comparison']['identical_mark']
    out={}
    for k,g in v.items():
        out[k]=dict(all=analyze(g,bank),common=analyze(g,bank,joined))
    p.save('development',out)
    for w in VIEWS:
        print(w,out[w]['all']['exact']['means'],out[w]['all']['exact']['call'])

if __name__=='__main__':
    if not (__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and sys.flags.no_site and len(sys.argv)==2):
        raise SystemExit(2)
    mode=sys.argv[1]
    if mode=='lock':
        p.save('binding',pins())
    else:
        assert mode in ARMS+('farmer','development') and pins()==fetch('binding')
        start=time.perf_counter()
        with (p.OUT/(mode+'.start')).open('xb') as f:
            f.write((hashlib.sha256(PIN.read_bytes()).hexdigest()+'\n').encode())
        if mode in ARMS:
            cases(mode)
        elif mode=='farmer':
            farmer()
        else:
            development()
        print(round(time.perf_counter()-start,2),'s')
