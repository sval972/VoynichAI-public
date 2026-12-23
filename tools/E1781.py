"""Bound cross-line terminal edit shares at matched operation counts."""
from collections import Counter, defaultdict
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1777 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
matched,aligned_scope,bound = prior.matched,prior.aligned_scope,prior.bound
SOURCE = prior.SOURCE
OUT = 'results/E1781'
REG = 'data/metadata/E1781_registration.json'
PROTOCOL = 'experiments/E1781_CROSS_LINE_EDIT_POSITION_PROTOCOL.md'
CODE = 'tools/E1781.py'
OPS = ('SUBSTITUTION','LENGTH_CHANGE')
KINDS = ('EDGE','INNER','AMBIGUOUS')
MARGIN = F(1,20)
GUARD = F(1,10**9)


def classify(a,b,audit):
    assert a!=b
    if len(a)==len(b):
        op = OPS[0]
        positions = tuple(i for i,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y)
        assert len(positions)==1
        terminal = len(a)-1
    else:
        op = OPS[1]
        short,long = (a,b) if len(a)<len(b) else (b,a)
        assert len(long)==len(short)+1
        terminal = len(long)-1
        if audit:
            positions = tuple(i for i in range(len(long)) if long[:i]+long[i+1:]==short)
        else:
            prefix = next((i for i,(x,y) in enumerate(zip(short,long)) if x!=y),len(short))
            suffix = next((i for i,(x,y) in enumerate(zip(reversed(short),reversed(long))) if x!=y),len(short))
            positions = tuple(range(len(short)-suffix,prefix+1))
    assert positions
    at_edge = [i in (0,terminal) for i in positions]
    kind = KINDS[0] if all(at_edge) else KINDS[1] if not any(at_edge) else KINDS[2]
    return op,kind,positions,0 in positions,terminal in positions


def law_shares(law,tags):
    p,q = law['p'],law['q']
    iid,edit = Counter(),Counter()
    for (a,b),(op,kind,*_) in tags.items():
        if a in p and b in p:
            iid[op,kind] += 2*p[a]*p[b]
            edit[op,kind] += 2*q.get((a,b),0)
    out = {}
    for op in OPS:
        shares = []
        for x in (iid,edit):
            e,i = x[op,'EDGE'],x[op,'INNER']
            shares.append(e/(e+i) if e+i else None)
        out[op] = shares
    return out


def counts(rows,adjacency,tags,audit):
    result = Counter()
    if audit:
        total = sum(rows,Counter())
        for a,b in combinations(sorted(total),2):
            if edits.model.adjacent(a,b):
                count = total[a]*total[b]-sum(r[a]*r[b] for r in rows)
                if count:
                    op,kind,*_ = tags[a,b]
                    result[op,kind] += count
    else:
        seen = Counter()
        for r in rows:
            for a,n in r.items():
                for b in adjacency.get(a,()):
                    if seen[b]:
                        op,kind,*_ = tags[tuple(sorted((a,b)))]
                        result[op,kind] += n*seen[b]
            seen.update(r)
    return result


def project(rows,sites,stock,shares,adjacency,tags,audit,budget):
    pages,identity = defaultdict(dict),{}
    for r in rows:
        p,g,l,w = (r[k] for k in ('page','group','locus','word'))
        assert identity.setdefault(p,g)==g
        if (l,r['i']) in sites and w in stock:
            line = pages[p].setdefault(l,defaultdict(Counter))
            line[r['role'],int(bool(r['kind']))][w] += 1
    groups,ledger = defaultdict(lambda:defaultdict(list)),[]
    for p,lines in sorted(pages.items()):
        budget()
        for c in sorted(set().union(*(set(z) for z in lines.values()))):
            x = counts([z[c] for z in lines.values() if c in z],adjacency,tags,audit)
            for op in OPS:
                e,i,a = (x[op,k] for k in KINDS)
                if not e+i+a:
                    continue
                q = shares[c][op]
                assert q[0] is not None or not e+i
                allowed = [z for z in q if z is not None]
                lo,hi = (min(allowed),max(allowed)) if allowed else (F(0),F(0))
                r = (e,i,a,lo*(e+i),hi*(e+i))
                groups[identity[p]][op].append(r)
                ledger.append(dict(page=p,role=c[0],kind=c[1],operation=op,counts=[e,i,a],
                                   shares=[None if z is None else str(z) for z in q]))
    return dict(groups),ledger


def panel(groups):
    rates = [[F(e,e+i),lo/(e+i),hi/(e+i)] for e,i,_,lo,hi in groups if e+i]
    if not rates:
        return None
    observed,low,high = [sum(xs)/len(rates) for xs in zip(*rates,strict=True)]
    gap = max(observed-high,low-observed)
    def status(tolerance):
        if gap<=tolerance:
            return 'OPEN'
        return 'EDGE_EXCESS' if observed>high else 'INNER_EXCESS'
    return dict(status=status(MARGIN),stable=status(MARGIN-GUARD)==status(MARGIN+GUARD),
                groups=len(rates),observed=str(observed),bounds=list(map(str,(low,high))),gap=str(gap))


def summarize(groups):
    totals = {g:tuple(sum(r[j] for records in ops.values() for r in records) for j in range(5))
              for g,ops in sorted(groups.items())}
    e,i,a = [sum(r[j] for r in totals.values()) for j in range(3)]
    support = sum(r[0]+r[1]>0 for r in totals.values())>=20 and e+i>=200 and min(e,i)>=25
    panels = {}
    if support:
        for omit in (None,*totals):
            panels[omit or 'FULL'] = panel([r for g,r in totals.items() if g!=omit])
    diagnostic = {}
    for op in OPS:
        z = [tuple(sum(r[j] for r in ops[op]) for j in range(5)) for ops in groups.values() if op in ops]
        diagnostic[op] = dict(counts=[sum(r[j] for r in z) for j in range(3)],panel=panel(z))
    return dict(support=support,counts=[e,i,a],panels=panels,diagnostics=diagnostic,groups=len(totals))


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),
                    views={},alignment=lineage,source_policy_counts=policy)
    sites,identities = aligned_scope.match_slots(rows,lineage)
    fold_numbers = sorted({r['fold'] for rs in rows.values() for r in rs})
    result,ledgers,training = {v:{} for v in rows},{v:[] for v in rows},{}
    graph_identity = {}
    for k in fold_numbers:
        stock,adjacency,laws,receipt = prior.prepare(rows,{k},audit,budget)
        training[str(k)] = receipt
        edges = sorted((a,b) for a,bs in adjacency.items() for b in bs if a<b)
        tags = {edge:classify(*edge,audit) for edge in edges}
        identity = [[edits.word_hash(a),edits.word_hash(b),list(tag)] for (a,b),tag in tags.items()]
        graph_identity[str(k)] = dict(edges=len(tags),sha=sha256(encode(identity)).hexdigest(),
                                      classification=identity)
        for v,rs in rows.items():
            shares = {c:law_shares(q,tags) for c,q in laws[v].items()}
            groups,ledger = project([r for r in rs if r['fold']==k],sites[v],stock,shares,adjacency,tags,audit,budget)
            assert not result[v].keys()&groups.keys()
            result[v].update(groups)
            ledgers[v].extend(ledger)
        checkpoint(dict(fold=k,edit_edges=len(tags)))
    views = {v:summarize(r) | dict(ledger=ledgers[v]) for v,r in result.items()}
    a,b = views.values()
    assert a['counts']==b['counts'] and {k:v['counts'] for k,v in a['diagnostics'].items()}=={
        k:v['counts'] for k,v in b['diagnostics'].items()}
    outcome = 'UNASSESSABLE'
    if all(v['support'] for v in views.values()):
        panels = [q for v in views.values() for q in v['panels'].values()]
        kinds = {r['status'] for r in panels}
        outcome = 'UNRESOLVED'
        if len(kinds)==1 and all(q['stable'] for q in panels):
            outcome = {'OPEN':'OPERATION_MIX_OPEN','EDGE_EXCESS':'ROBUST_TERMINAL_EDIT_EXCESS',
                       'INNER_EXCESS':'ROBUST_INTERIOR_EDIT_EXCESS'}[kinds.pop()]
    return dict(outcome=outcome,decision=dict(status=outcome),views=views,training=training,
                graph_identity=graph_identity,alignment=dict(lines=lineage['lines'],agreed_roles=len(identities)),
                source_policy_counts=policy)


def qualify():
    cases = [('aab','ab','AMBIGUOUS',(0,1)),('aa','aaa','AMBIGUOUS',(0,1,2)),
             ('ab','acb','INNER',(1,)),('abb','ab','AMBIGUOUS',(1,2)),
             ('ab','ac','EDGE',(1,)),('aba','aca','INNER',(1,)),('a','aa','EDGE',(0,1))]
    for a,b,kind,positions in cases:
        x,y = classify(a,b,False),classify(a,b,True)
        assert x==y and x[1:3]==(kind,positions)
    r = panel([(5,5,4,F(1),F(2)),(7,3,1,F(2),F(3))])
    assert r['status']=='EDGE_EXCESS' and r['observed']=='3/5' and r['bounds']==['3/20','1/4']


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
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
        for r,split,folds in bound.fixture():
            f.write(encode(r))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert all(sum(v['counts'])>0 for v in r['views'].values())
    assert len(r['graph_identity'])==5 and len(r['training'])==5
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['prefix-suffix versus direct deletion location oracles','terminal interior and ambiguous positions','operation-matched conditional mixture bound','full invented edit position audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and not (SOURCE.keys() & reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
