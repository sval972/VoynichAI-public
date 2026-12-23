"""Restricted E2412 snapshot, herbal P0 layout and an independent ordinary-only projection."""
import sys,re,json,sqlite3
from pathlib import Path
from dataclasses import dataclass,asdict
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).resolve().parent))
import sheet_pair_input as src
from sheet_pair_input import need,ct,wt,DB
import sheet_pair_layouts as base
OUT=src.ROOT/'reports/run_position'

@dataclass(frozen=True)
class Row:
    page:str
    num:int
    sheet:str
    hand:str
    split:str
    n:int
    cut:int
    use:tuple
    @property
    def key(self):
        return self.page,self.num

class Narrow:
    def __init__(self,db,ordinary):
        self.db=db
        self.statement=src.SQL.replace("IN ('P0','P1')","='P0'")
        if ordinary:
            self.statement+=" AND instr(record_json,'<->')=0 AND instr(record_json,'<~>')=0"
    def execute(self,stmt,args=()):
        if stmt.endswith(src.SQL):
            need(stmt in (src.SQL,'EXPLAIN QUERY PLAN '+src.SQL))
            stmt=stmt.replace(src.SQL,self.statement)
        else:
            need(stmt=="SELECT sql FROM main.sqlite_schema WHERE type='table' AND name='loci'")
        return self.db.execute(stmt,args)

def tagshape(r):
    raw=r['raw_text']
    tags=re.findall(r'<([^<>]*)>',raw)
    need(tags==r['inline_annotations'] and r['paragraph_start']==('%' in tags) and r['paragraph_end']==('$' in tags))
    if '~' in tags:return 'misaligned'
    if tags.count('-')>1:return 'multiple'
    return 'drawing' if '-' in tags else 'ordinary'

def assess(r,sheet,hand,kind):
    # Verify separators against the original field. Never apply a spelling/length criterion to edges.
    if r['effective_variables'].get('I')!='H':return 'section'
    if r['invalid_locus'] or r['locator'] not in ('+','@','*') or r['transcriber']:return 'placement'
    flags=set(r['line_analysis_exclusions'])|set(r['flags'])
    if 'linked_fragment' in flags or 'truncated' in flags:return 'link/truncate'
    if kind in ('misaligned','multiple'):return kind
    raw=r['raw_text']
    tags=r['inline_annotations']
    if (any(t not in ('-','%','$') and not re.fullmatch(r'@[A-Z]=.',t) for t in tags)
        or tags.count('%')>1 or tags.count('$')>1 or raw.startswith('<%>')!=r['paragraph_start']
        or raw.endswith('<$>')!=r['paragraph_end']):return 'annotation'
    if kind=='ordinary' and (r['paragraph_start'] or r['paragraph_end']):return 'paragraph'
    if 'uncertain' in r['boundaries'] or ',' in raw:return 'uncertain'
    clean=re.sub(r'\s+','',re.sub(r'<([^<>]*)>',lambda m:'|' if m[1]=='-' else '',raw))
    need(clean.replace('|','.')==r['text_without_comments'] and ('drawing_interruption' in flags)==(kind=='drawing'))
    if clean.count('|')!=int(kind=='drawing') or any(v in clean for v in '<>'):return 'segmentation'
    # Require one string slot for every period-delimited segment. Refuse empty or ambiguous divisions.
    if any(not x or any(v in x for v in '.,|') for x in r['segments']):return 'segmentation'
    if any(x.count('[')!=x.count(']') or x.count('{')!=x.count('}') for x in r['segments']):return 'segmentation'
    spans=clean.split('|')
    ns=[v.count('.')+1 for v in spans]
    n=sum(ns)
    need(n==len(r['segments']))
    if min(ns)<3:return 'short'
    cut=ns[0] if len(ns)==2 else 0
    mask={0,n-1}
    if cut:mask.update([cut-1,cut])
    use=tuple(i for i in range(n) if i not in mask and src.PLAIN.fullmatch(r['segments'][i]))
    if not use or (cut and not (use[0]<cut<=use[-1])):return 'incomplete'
    return Row(r['page'],r['locus_number'],sheet,hand,r['split'],n,cut,use)

def ingest(db,grants,design,ordinary=False):
    counts=defaultdict(Counter)
    good=defaultdict(list)
    table={}
    exposure=[]
    for r,sheet,hand in src.select(Narrow(db,ordinary),grants,design):
        kind=tagshape(r)
        need(r['locus_type']=='P0' and (not ordinary or kind=='ordinary'))
        w=r['source_id']
        result=assess(r,sheet,hand,kind)
        label=result if isinstance(result,str) else 'kept'
        counts[w+'/'+kind][label]+=1
        exposure.append([w,r['page'],r['locus_number'],r['split'],sheet,hand,kind,label])
        if label!='kept':continue
        good[w].append(result)
        if ordinary:
            need(not result.cut and kind=='ordinary')
            table[w,result.key]={i:feature(r['segments'][i]) for i in result.use}
    return dict(counts=dict(counts),roster={w:[asdict(t) for t in v] for w,v in good.items()},exposure=exposure),table

def feature(x):
    return x[0],x[-1],min(8,len(x))

def intake(ordinary=False):
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and sys.flags.no_site and Path.cwd().resolve()==src.ROOT)
    grants,pages=src.scope()
    sections=base.sections()
    design={p:v for p,v in pages.items() if sections[p]=='H'}
    need(len(design)==92)
    src.identity()
    kernel=ct.WinDLL('kernel32',use_last_error=True)
    create=kernel.CreateFileW
    create.argtypes=[wt.LPCWSTR,wt.DWORD,wt.DWORD,ct.c_void_p,wt.DWORD,wt.DWORD,wt.HANDLE]
    create.restype=wt.HANDLE
    close=kernel.CloseHandle
    close.argtypes=[wt.HANDLE]
    h=create(str(DB),0x80000000,1,None,3,0x80,None)
    need(h not in (None,wt.HANDLE(-1).value))
    try:
        src.identity()
        db=sqlite3.connect(DB.as_uri()+'?mode=ro&immutable=1',uri=True,cached_statements=0)
        try:
            db.execute('PRAGMA trusted_schema=OFF')
            db.execute('PRAGMA temp_store=MEMORY')
            db.execute('PRAGMA query_only=ON')
            db.execute('BEGIN')
            result=ingest(db,grants,design,ordinary)
            need(db.in_transaction and db.execute('PRAGMA database_list').fetchall()==[(0,'main',str(DB))])
        finally:
            db.close()
        src.identity()
    finally:
        need(close(h))
    return result

def load(record,w):
    return [Row(**(v|dict(use=tuple(v['use'])))) for v in record['roster'][w]]

def choices(t,rows):
    pool=[r for r in rows if not r.cut and r.hand and r.hand==t.hand and r.sheet==t.sheet]
    def options(start,stop):
        mask={i-start for i in t.use if start<=i<stop}
        return [r for r in pool if r.n==stop-start and mask.issubset(r.use)]
    full=options(0,t.n)
    left=options(0,t.cut)
    right=options(t.cut,t.n)
    return full,left,right,[(x,y) for x in left for y in right if x.key!=y.key]

def support(rows):
    for t in rows:
        if t.cut:
            full,l,r,pairs=choices(t,rows)
            if full and pairs:yield t,full,l,r,pairs

def describe(rows):
    targets=[x for x in rows if x.cut]
    census=Counter()
    ordinary=[x for x in rows if not x.cut]
    census.update(controls=len(ordinary),ordinary_sheets=len({x.sheet for x in ordinary}))
    opportunities={}
    for t in targets:
        full,l,r,pairs=choices(t,rows)
        census.update(drawings=1,known_hand=int(bool(t.hand)),full=int(bool(full)),left=int(bool(l)),right=int(bool(r)),
                      separate=int(bool(pairs)),full_only=int(bool(full and not pairs)),separate_only=int(bool(pairs and not full)))
        opportunities[f'{t.page}.{t.num}']=[len(v) for v in (full,l,r,pairs)]
    for k,tt in [('drawings',targets),('supported',[x[0] for x in support(rows)])]:
        by=Counter(x.sheet for x in tt)
        census.update({k+'_total':len(tt),k+'_pages':len({t.page for t in tt}),k+'_sheets':len(by),
                       k+'_train':sum(t.split=='train' for t in tt),k+'_val':sum(t.split=='validation' for t in tt),
                       k+'_max':max(by.values(),default=0)})
    return dict(census=census,pools=opportunities)

def inventory(record):
    out={}
    joint=defaultdict(list)
    for w in src.VERSIONS:
        g=load(record,w)
        out[w]=describe(g)
        for label,tt in [('drawing',[t for t in g if t.cut]),('supported',[x[0] for x in support(g)])]:
            joint[label].append({t.key:t for t in tt})
    for label,(a,b) in joint.items():
        common=a.keys()&b.keys()
        same=[k for k in common if (a[k].cut,a[k].n)==(b[k].cut,b[k].n)]
        out[label]=[len(common),len(same),len({a[k].sheet for k in same})]
    return out

def save(name,value):
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/(name+'.json')).open('xb') as f:
        f.write((json.dumps(value,indent=1,sort_keys=True,allow_nan=False)+'\n').encode())

def fetch(name):
    return json.loads((OUT/(name+'.json')).read_bytes())

if __name__=='__main__':
    if sys.argv[1:]!=['count'] or not __debug__:raise SystemExit(2)
    receipt,empty=intake()
    need(not empty)
    tab=inventory(receipt)
    save('layout',receipt)
    save('opportunities',tab)
    for w in src.VERSIONS:print(w,receipt['counts'][w+'/drawing'],tab[w]['census'])
    print(tab['drawing'],tab['supported'])
