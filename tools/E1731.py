"""Compute exact additive and singleton-gated width coverage floors."""
from collections import Counter, defaultdict
from fractions import Fraction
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
from tools import E1703 as fixed

base,page,edits,aligned,encode = fixed.base,fixed.page,fixed.edits,fixed.aligned,fixed.encode
SOURCE = fixed.SOURCE
OUT = 'results/E1731'
REG = 'data/metadata/E1731_registration.json'
PROTOCOL = 'experiments/E1731_ADDITIVE_VS_GATED_WIDTH_PROTOCOL.md'
CODE = 'tools/E1731.py'
NEXT = 'experiments/20261107_POST_E1730_TRAIN_PRESELECTION.md'
LAWS = ('FIXED','ADD','GATED')
SCOPES = {'CORPUS':None,'GROUP':2,'PAGE':11,'LINE':0}


def payments(h,audit):
    n = h.total()
    if audit:
        allowed = [[{r},{r,r+1},{1,2} if r==1 else {r}] for r in range(1,max(h)+1)]
        scores = [min(sum(v for k,v in h.items() if k not in row[j]) for row in allowed) for j in range(3)]
    else:
        f = max(h.values())
        a = max(v+h.get(k+1,0) for k,v in h.items())
        g = max(h.get(1,0)+h.get(2,0),max((v for k,v in h.items() if k>=3),default=0))
        scores = [n-f,n-a,n-g]
    assert 0<=scores[1]<=scores[2]<=scores[0]<=n
    return dict(zip(LAWS,scores,strict=True))


def floors(rows,audit):
    previous = fixed.oracle(rows,audit)
    out = {}
    for name,index in SCOPES.items():
        hist,locations = defaultdict(Counter),defaultdict(set)
        for row,key,_ in rows:
            cell = key,None if index is None else row[index]
            hist[cell][row[7]] += 1
            locations[cell].add(row[2])
        repeated = 0
        support_groups = set()
        scores = Counter({m:0 for m in LAWS})
        affected = {m:set() for m in (*LAWS,'EXTRA_GATED')}
        paid_by_group = defaultdict(Counter)
        ledger = []
        for key,h in sorted(hist.items()):
            if h.total()<2:
                continue
            repeated += h.total()
            gs = locations[key]
            support_groups.update(gs)
            paid = payments(h,audit)
            scores.update(paid)
            metrics = paid | {'EXTRA_GATED':paid['GATED']-paid['ADD']}
            for m,v in metrics.items():
                if v:
                    affected[m].update(gs)
            if name!='CORPUS':
                assert len(gs)==1
                paid_by_group[next(iter(gs))].update(metrics)
            ledger.append(dict(cell=key,groups=sorted(gs),hist={str(k):h[k] for k in sorted(h)},paid=paid))
        assert scores['FIXED']==previous[name]['paid'] and repeated==previous[name]['repeat_cell_events']
        totals = dict(scores) | {'EXTRA_GATED':scores['GATED']-scores['ADD']}
        deletions = {m:min(totals[m]-h[m] for h in paid_by_group.values()) if paid_by_group else None for m in totals}
        out[name] = dict(repeated_occurrences=repeated,repeated_groups=len(support_groups),cells=len(ledger),
                         paid=totals,fractions={m:str(Fraction(q,repeated)) if repeated else None for m,q in totals.items()},
                         affected_groups={m:len(gs) for m,gs in affected.items()},
                         per_group={g:dict(x) for g,x in sorted(paid_by_group.items())},
                         worst_one_group_deletion=deletions,repeated_ledger=ledger)
    return out


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision={},views={},source_policy_counts=policy)
    anchors = {v:set() for v in edits.VIEWS}
    left,right = edits.VIEWS
    for line in lineage['receipts']:
        l = line['locus']
        for i,j,x,y,_,_ in line['matched']:
            if x==y:
                assert entries[left][l]['tokens'][i]==entries[right][l]['tokens'][j]
                anchors[left].add((l,i))
                anchors[right].add((l,j))
    assert len(anchors[left])==len(anchors[right]) and (owned or len(anchors[left])==4665)
    views = {}
    for v in edits.VIEWS:
        records = entries[v]
        obs = fixed.flank.run_records(records,audit,budget)
        rows = [(r+(records[r[0]]['page'],),fixed.key_row(r,records),r[:2] in anchors[v]) for r in obs if r[5]=='i']
        results = {'FULL':floors(rows,audit),'ANCHOR':floors([r for r in rows if r[2]],audit)}
        views[v] = dict(floors=results,runs=len(rows),anchor_runs=sum(r[2] for r in rows),
                        identity_sha=sha256(encode(rows)).hexdigest())
        checkpoint(dict(view=v,runs=len(rows),anchor_runs=views[v]['anchor_runs']))
    p = [z['floors']['ANCHOR']['PAGE'] for z in views.values()]
    supported = all(q['repeated_occurrences']>=100 and q['repeated_groups']>=8 for q in p)
    def material(m):
        return supported and all(q['paid'][m]>=10 and q['affected_groups'][m]>=5 for q in p)
    gap,remaining = material('EXTRA_GATED'),material('ADD')
    status = ('UNASSESSABLE_PAGE_SUPPORT' if not supported else 'BOTH_MATERIAL' if gap and remaining
              else 'GATED_DISADVANTAGE' if gap else 'ADDITIVE_RESIDUAL' if remaining else 'BELOW_BOTH_MARGINS')
    return dict(outcome=status,decision=dict(support=supported,gated_disadvantage=gap,additive_residual=remaining),
                views=views,anchors=len(anchors[left]),alignment_lines=lineage['lines'],source_policy_counts=policy)


def qualify():
    for widths in product(range(1,6),repeat=5):
        h = Counter(widths)
        assert payments(h,False)==payments(h,True)
    assert payments(Counter((2,3)),False)=={'FIXED':1,'ADD':0,'GATED':1}
    assert payments(Counter((1,3)),False)=={'FIXED':1,'ADD':1,'GATED':1}
    assert payments(Counter((1,2)),False)=={'FIXED':1,'ADD':0,'GATED':0}
    assert len(aligned.edit.coverage.setup.layout_metadata())==2


def fixture():
    codes = '123456789abcdefghijklmnopq'
    alphabet = aligned.edit.ALPHABET
    index = Counter()
    for r,split,folds in fixed.fixture():
        key = r['view'],r['locus_id'].rsplit('.',1)[0]
        index[key] += 1
        words = list(r['tokens'])
        if index[key]%2:
            words[1:3] = ['daiin','toir']
        else:
            words[1:3] = ['daiiin','toiiir']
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
    assert r['outcome']=='BOTH_MATERIAL'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['exact exhaustive oracle','two/three versus one/three decoys','original FIXED check',
                       'full invented two-view alignment and audit']))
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
    for path in (REG,PROTOCOL,CODE,NEXT):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
