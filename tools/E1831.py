"""Test copy-adjusted variant continuity across recorded paragraph marks."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import product
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1610 as edges, E1824 as earlier

base,encode = edges.base,edges.encode
SOURCE = edges.SOURCES
MODES = earlier.MODES
CATEGORIES = edges.CATEGORIES
OUT = 'results/E1831'
REG = 'data/metadata/E1831_registration.json'
PROTOCOL = 'experiments/E1831_MARKED_BREAK_EDIT_RESET_PROTOCOL.md'
CODE = 'tools/E1831.py'


def relation_counts(left,right,links,audit,distinct=False):
    n = left.total()*right.total()-(left.total() if distinct else 0)
    if audit:
        exact=edit=0
        for (a,x),(b,y) in product(left.items(),right.items()):
            if a==b:
                exact += x*(y-int(distinct))
            elif b in links.get(a,()):
                edit += x*y
    else:
        exact = sum(left[a]*(right[a]-int(distinct)) for a in left.keys()&right.keys())
        edit = sum(x*right[b] for a,x in left.items() for b in links.get(a,()))
    assert 0<=exact+edit<=n
    return n,exact,edit


def reference(a,b,links,audit,same):
    n,x,e = relation_counts(a,b,links,audit,distinct=same)
    assert n>0
    return F(x,n),F(e,n),F(e,n-x) if e else F(0)


def measured(page,words,audit,budget):
    graph = earlier.edits.model.edges({w:w for w in set(words)},audit,budget)
    links = earlier.units.prior.neighbors(graph)
    cells = {k:Counter(words[i] for i in v) for k,v in page['cells'].items()}
    local = {}
    for l,z in page['lines'].items():
        counts = defaultdict(Counter)
        for i,k in z:
            counts[k][words[i]] += 1
        local[l] = counts
    refs = {}
    out = []
    for a,b,category in page['edges']:
        totals = [0,0,0,0]
        exact=edit=score=F(0)
        for (u,left),(v,right) in product(local[a].items(),local[b].items()):
            k = tuple(sorted((u,v)))
            if k not in refs:
                refs[k] = reference(cells[k[0]],cells[k[1]],links,audit,u==v)
            s,r,alpha = refs[k]
            n,x,e = relation_counts(left,right,links,audit)
            assert n>0
            totals[0] += n
            totals[1] += x
            totals[2] += e
            totals[3] += n*int(0<alpha<1)
            exact += n*s
            edit += n*r
            score += e+alpha*(x-n)
        assert totals[0]==len(page['lines'][a])*len(page['lines'][b])
        out.append(dict(left=a,right=b,category=category,totals=totals,
                        expected=[str(exact),str(edit)],score=str(score)))
    return out


def page_words(records,pages):
    grouped = defaultdict(list)
    for l,r in sorted(records.items()):
        p = r['page']
        start = len(grouped[p])
        assert [i for i,_ in pages[p]['lines'][l]]==list(range(start,start+len(r['tokens'])-1))
        grouped[p].extend(tuple(z) for z in r['units'][1:])
    assert grouped.keys()==pages.keys()
    return grouped


def measure_groups(pages,word_groups,mode,audit,budget):
    all_edges,groups = [],defaultdict(list)
    for p,page in sorted(pages.items()):
        budget()
        if not page['edges']:
            continue
        words = page['words'] if mode=='EVA' else word_groups[p]
        assert len(words)==len(page['words'])
        paired = {r[2] for r in page['edges']}==set(CATEGORIES)
        z = [r|dict(page=p,group=page['group'],matched_page=paired) for r in measured(page,words,audit,budget)]
        all_edges.extend(z)
        if paired:
            groups[page['group']].extend(z)
    return groups,all_edges


def summarize(groups,ledger,seed,audit):
    eligible = {}
    for g,z in sorted(groups.items()):
        cells = [[r for r in z if r['category']==c] for c in CATEGORIES]
        totals = [[sum(r['totals'][j] for r in q) for j in range(4)] for q in cells]
        if all(q[3] for q in totals):
            eligible[g] = totals,[sum(F(r['score']) for r in q) for q in cells],list(map(len,cells))
    n = len(eligible)
    support = {c:dict(links=sum(q[2][i] for q in eligible.values()),
        totals=[sum(q[0][i][j] for q in eligible.values()) for j in range(4)]) for i,c in enumerate(CATEGORIES)}
    qualifies = n>=8 and all(q['links']>=12 and q['totals'][0]>=1500 and q['totals'][2]>=30 for q in support.values())
    out = dict(groups=n,matched_groups=len(groups),counts=support,support=qualifies,status='UNASSESSABLE',ledger=ledger)
    if not qualifies:
        return out
    rates = {g:[s/q[0] for q,s in zip(totals,x,strict=True)] for g,(totals,x,_) in eligible.items()}
    boot = base.reference_bootstrap if audit else base.bootstrap
    comparisons = {}
    for j,(name,margin) in enumerate(zip((*CATEGORIES,'DIFFERENCE'),(F(1,1000),F(1,1000),F(1,400)),strict=True)):
        d = {g:z[j] if j<2 else z[0]-z[1] for g,z in rates.items()}
        t = sum(d.values())
        mean = t/n
        leave = [(t-x)/(n-1) for x in d.values()]
        b = boot([dict(group=g,glyphs=1,gain_bits=float(x)) for g,x in d.items()],seed+j)['summary']
        comparisons[name] = dict(mean=float(mean),deletion=[float(min(leave)),float(max(leave))],range=[b['low'],b['high']],
                                more=min(mean,*leave)>margin and b['low']>0,
                                fewer=max(mean,*leave)<-margin and b['high']<0)
    status = 'OPEN'
    if comparisons['DIFFERENCE']['more'] and comparisons['ORDINARY']['more']:
        status = 'EDIT_RESET_SIGNATURE'
    elif comparisons['DIFFERENCE']['fewer'] and comparisons['MARKED']['more']:
        status = 'EDIT_MARKED_ENHANCEMENT'
    return out|dict(status=status,comparisons=comparisons)


def evaluate(raw,zl,it,split,folds,audit,budget,checkpoint,owned):
    rows,policy = edges.convert.parse_records(raw,split,folds,audit,budget,owned)
    views,dispositions = {},{}
    for i,(v,z) in enumerate(zip(edges.convert.VIEWS,(zl,it),strict=True)):
        assert owned or sum(r['eligible'] for r in z)==edges.links.EDGE_COUNTS[v]
        pages,identity,table = edges.prepare(rows[v],z,split,budget)
        units = page_words(rows[v],pages)
        dispositions[v] = dict(lines=len(identity),edge_dispositions=dict(Counter(r['disposition'] for r in table.values())),
                               identity_sha=sha256(encode(identity)).hexdigest(),edge_sha=sha256(encode(table)).hexdigest())
        views[v] = {m:summarize(*measure_groups(pages,units,m,audit,budget),1831000+6*i+3*j,audit)
                    for j,m in enumerate(MODES)}
        checkpoint(dict(view=v,support={m:q['support'] for m,q in views[v].items()}))
    statuses = {q['status'] for z in views.values() for q in z.values()}
    out = 'UNRESOLVED_MARKED_BREAK_EDIT_RESET'
    if 'UNASSESSABLE' in statuses:
        out = 'UNASSESSABLE_MARKED_BREAK_EDIT_RESET'
    elif statuses in ({'EDIT_RESET_SIGNATURE'},{'EDIT_MARKED_ENHANCEMENT'}):
        out = next(iter(statuses))
    return dict(outcome=out,decision=dict(status=out),views=views,dispositions=dispositions,source_policy_counts=policy)


def qualify():
    a = Counter(aa=2,ab=1,zz=1)
    links = {'aa':{'ab'},'ab':{'aa'}}
    for audit in (False,True):
        assert relation_counts(a,a,links,audit,distinct=True)==(12,2,4)
        s,r,alpha = reference(a,a,links,audit,True)
        assert (s,r,alpha)==(F(1,6),F(1,3),F(2,5))
        for c in (F(0),F(1,3),F(1)):
            assert (1-c)*r+alpha*((1-c)*s+c-1)==0
        for positive,status in ((True,'EDIT_RESET_SIGNATURE'),(False,'EDIT_MARKED_ENHANCEMENT')):
            rows = [dict(category=c,totals=[150,10,20,100],score='12' if i==int(not positive) else '0')
                    for i,c in enumerate(CATEGORIES) for _ in range(2)]
            groups = {f'G{i:02}':rows for i in range(8)}
            assert summarize(groups,[],1831000,audit)['status']==status


def fixture():
    raw,groups,split,folds = edges.fixture()
    rows = []
    for line in raw.splitlines():
        r = json.loads(line)
        if r['locus_id'].endswith('.2'):
            words = ['bbc' if w=='bbb' else w for w in r['tokens']]
            units = [[f'A{"abcd".index(c)+1}' for c in w] for w in words]
            spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
            r |= dict(tokens=words,units=units,spans=spans)
        rows.append(r)
    return (b''.join(map(encode,rows)),*(encode(groups[v]) for v in edges.convert.VIEWS)),split,folds


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,edges.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for j,(path,h) in enumerate(sources.items()):
                budget()
                journal.write(encode(dict(path=path,sha256=h,role='DERIVED_TRAIN')))
                journal.flush()
                consumed.append(path)
                inputs.append(edges.links.read_archive(path,h,j==0))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            result = evaluate(*inputs,split,folds,audit,budget,checkpoint,owned)
        budget()
        return edges.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    inputs,split,folds = fixture()
    sources = {}
    for j,raw in enumerate(inputs):
        path = f'{out}/invented_{j}.json.gz'
        with (ROOT/path).open('xb') as f:
            f.write(gzip.compress(raw,mtime=0))
        sources[path] = base.sha(path)
    for audit in (False,True):
        receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(p['groups']>0 and all(q['totals'][3]>0 for q in p['counts'].values()) for z in r['views'].values() for p in z.values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact finite-stock reference and copy invariance','known opposing group effects',
                'verified edge scopes and unit arrays','both full invented phases and audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    role = edges.frame.prior.previous
    print(json.dumps(run_once(SOURCE,base.load(role.SPLIT),base.load(role.FOLDS)['folds'],OUT,audit,freeze)))


if __name__=='__main__':
    main()
