"""Test the high-rate optional-width prediction after singleton probes."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1731 as scaffold, E1729 as tails

fixed = scaffold.fixed
base,page,edits,aligned,encode = scaffold.base,scaffold.page,scaffold.edits,scaffold.aligned,scaffold.encode
SOURCE = scaffold.SOURCE
OUT = 'results/E1732'
REG = 'data/metadata/E1732_registration.json'
PROTOCOL = 'experiments/E1732_SINGLETON_PROBE_WIDTH_RATE_PROTOCOL.md'
CODE = 'tools/E1732.py'
CAP = Fraction(2,5)
CUTOFF = Fraction(1,100)


def partition(records,loci):
    pages = defaultdict(list)
    for l in loci:
        r = records[l]
        pages[r['page']].append((r['role']['source_line_start'],l))
    order,early = {},set()
    for p,rs in pages.items():
        rs.sort()
        for j,(_,l) in enumerate(rs):
            order[l] = p,j
            if j<(len(rs)+1)//2:
                early.add(l)
    return order,early


def select(rows,order,early,audit):
    def key(r):
        return r['cell'][0],r['line_order'],r['index'],r['start']
    probes = {}
    if audit:
        by_cell = defaultdict(list)
        for r in rows:
            by_cell[r['cell']].append(r)
        queries = []
        for c,rs in by_cell.items():
            p = min((r for r in rs if r['locus'] in early),key=key,default=None)
            if p:
                probes[c] = p
                if p['width']==1:
                    queries.extend(r for r in rs if r['locus'] not in early)
        queries.sort(key=key)
    else:
        queries = []
        for r in sorted(rows,key=key):
            c = r['cell']
            if r['locus'] in early:
                probes.setdefault(c,r)
            elif c in probes and probes[c]['width']==1:
                queries.append(r)
    first = {}
    for r in queries:
        p = probes[r['cell']]
        assert p['locus'] in early and r['locus'] not in early
        assert order[p['locus']][0]==order[r['locus']][0] and p['line_order']<r['line_order']
        first.setdefault(r['locus'],r)
    return probes,queries,list(first.values())


def check(rows,audit):
    widths = Counter(r['width'] for r in rows)
    group,cell = defaultdict(Counter),defaultdict(Counter)
    for r in rows:
        group[r['group']][r['width']!=2] += 1
        cell[r['cell']][r['width']!=2] += 1
    n,k = len(rows),len(rows)-widths[2]
    p = tails.tail(n,k,CAP,audit)
    removed = {g:tails.tail(n-h.total(),k-h[True],CAP,audit) for g,h in group.items()}
    group_worst = max(removed.values(),default=Fraction(1))
    cell_worst = max((tails.tail(n-h.total(),k-h[True],CAP,audit) for h in cell.values()),default=Fraction(1))
    flips = next(x for x in range(k+1) if tails.tail(n,k-x,CAP,audit)>CUTOFF)
    supported = n>=25 and len(group)>=8
    return dict(units=n,groups=len(group),cells=len(cell),supported=supported,exact_widths={str(m):q for m,q in sorted(widths.items())},
                full_bound=str(p),full_bound_float=float(p),worst_group_bound=str(group_worst),
                worst_group_bound_float=float(group_worst),worst_probe_cell_bound=str(cell_worst),
                worst_probe_cell_bound_float=float(cell_worst),flips_to_exceed=flips,
                too_few=supported and max(p,group_worst)<=CUTOFF,
                group_counts={g:{'units':h.total(),'failures':h[True]} for g,h in sorted(group.items())},
                most_influential_groups=sorted(g for g,q in removed.items() if q==group_worst))


def measure(records,obs,cohort,anchors,audit):
    order,early = partition(records,cohort)
    rows = [dict(locus=r[0],index=r[1],group=r[2],width=r[7],start=r[6],line_order=order[r[0]][1],
                 cell=(records[r[0]]['page'],fixed.key_row(r,records))) for r in obs
            if r[0] in order and (anchors is None or r[:2] in anchors)]
    probes,words,lines = select(rows,order,early,audit)
    assert len({(r['locus'],r['index'],r['start']) for r in words})==len(words)
    return dict(retained_lines=len(order),probe_lines=len(early),run_occurrences=len(rows),probe_cells=len(probes),
                singleton_probe_cells=sum(r['width']==1 for r in probes.values()),
                tests={'WORD':check(words,audit),'LINE':check(lines,audit)},
                probes=[r for _,r in sorted(probes.items())],word_queries=words,line_queries=lines)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision={},views={},source_policy_counts=policy)
    left,right = edits.VIEWS
    anchors = {v:set() for v in edits.VIEWS}
    common = set(entries[left]) & set(entries[right])
    for line in lineage['receipts']:
        l = line['locus']
        for i,j,x,y,_,_ in line['matched']:
            if x==y:
                assert entries[left][l]['tokens'][i]==entries[right][l]['tokens'][j]
                anchors[left].add((l,i))
                anchors[right].add((l,j))
    assert len(anchors[left])==len(anchors[right]) and (owned or len(anchors[left])==4665)
    views = {}
    for v,recs in entries.items():
        obs = [r for r in fixed.flank.run_records(recs,audit,budget) if r[5]=='i']
        views[v] = dict(ANCHOR=measure(recs,obs,common,anchors[v],audit),FULL=measure(recs,obs,set(recs),None,audit))
        checkpoint(dict(view=v,anchor={k:q['units'] for k,q in views[v]['ANCHOR']['tests'].items()}))
    rejected = [m for m in ('WORD','LINE') if all(z['ANCHOR']['tests'][m]['too_few'] for z in views.values())]
    unsupported = [m for m in ('WORD','LINE') if any(not z['ANCHOR']['tests'][m]['supported'] for z in views.values())]
    status = 'HIGH_RATE_CONTRADICTED' if rejected else 'UNASSESSABLE' if len(unsupported)==2 else 'UNRESOLVED'
    return dict(outcome=status,decision=dict(rejected=rejected,unassessable=unsupported),views=views,
                anchors=len(anchors[left]),common_loci=len(common),source_policy_counts=policy)


def qualify():
    rows = [dict(locus=l,line_order=n,index=i,start=1,width=w,group='G',cell=('P',s)) for l,n,i,w,s in
            (('a',0,1,1,'A'),('b',1,1,1,'A'),('c',2,1,3,'A'),('c',2,2,2,'A'),('c',2,3,1,'B'),('b',1,2,2,'B'))]
    order = {l:('P',i) for i,l in enumerate('abc')}
    early = {'a','b'}
    for audit in (False,True):
        p,w,l = select(rows,order,early,audit)
        assert [r['width'] for r in w]==[3,2] and [r['width'] for r in l]==[3]
        assert p['P','A']['locus']=='a' and p['P','B']['width']==2
        altered = [r | {'width':7} if r['locus']=='c' else r for r in rows]
        _,ww,ll = select(altered,order,early,audit)
        assert [r['index'] for r in ww]==[r['index'] for r in w]
        assert [r['index'] for r in ll]==[r['index'] for r in l]
        assert check(w,audit)['full_bound']=='16/25'
        assert check(l,audit)['full_bound']=='2/5'


def fixture():
    codes = '123456789abcdefghijklmnopq'
    alphabet = aligned.edit.ALPHABET
    for r,split,folds in fixed.fixture():
        words = list(r['tokens'])
        words[1:3] = ['dain','tolir']
        units = [['A'+codes[alphabet.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield r | dict(tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<120
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for r,split,folds in fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['decision']['rejected']==['WORD','LINE']
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['probe and query independence of later widths','distinct query lines','exact conditional tail',
                       'full invented alignment and audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
