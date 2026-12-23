"""Check the whole-tail edit surplus under one joint spelling equivalence."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1737 as widths, E1793 as normalized, E1808 as tails

base,page,edits,aligned,encode = tails.base,tails.page,tails.edits,tails.aligned,tails.encode
matched,bound,learned,prior = tails.matched,tails.bound,tails.learned,tails.prior
SOURCE = tails.SOURCE
OUT = 'results/E1809'
REG = 'data/metadata/E1809_registration.json'
PROTOCOL = 'experiments/E1809_JOINT_SPELLING_EQUIVALENCE_PROTOCOL.md'
CODE = 'tools/E1809.py'


def spelling(w,audit):
    x = widths.normalize(widths.normalize(w,'i',audit),'e',audit)
    return x,x[1:] if normalized.removable(x) else x


def inventory(rows,stock,mapping,stage,common):
    raw = tails.line_inventories(rows,stock)
    forms = defaultdict(dict)
    counts = Counter()
    for l,z in sorted(raw.items()):
        if l not in common:
            continue
        for c,r in z.items():
            out = Counter()
            for w,n in r.items():
                x,u = stage[w],mapping[w]
                out[u] += n
                counts['known'] += n
                counts['width'] += n*(w!=x)
                counts['prefix'] += n*(x!=u)
                counts['both'] += n*(w!=x and x!=u)
            assert out.total()==r.total()
            forms[l][c] = out
    return forms,counts


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    rows = {v:matched.whole.project(r,audit,budget) for v,r in entries.items()}
    pages = tails.common_lines(entries)
    totals = Counter()
    groups = {v:{} for v in rows}
    changed = {v:Counter() for v in rows}
    receipts = {}
    for held,pages_for_fold in sorted(pages.items()):
        budget()
        fits,test = {},{}
        for v,z in rows.items():
            build = [r for r in z if r['fold']!=held]
            test[v] = [r for r in z if r['fold']==held]
            assert not ({r['group'] for r in build}&{r['group'] for r in test[v]})
            fits[v],_ = matched.prior.fit(build,audit,budget)
        stock = set.intersection(*(f['stock'] for f in fits.values()))
        variants = {w:spelling(w,audit) for w in sorted(stock)}
        stage = {w:x for w,(x,_) in variants.items()}
        mapping = {w:u for w,(_,u) in variants.items()}
        vocabulary = set(mapping.values())
        graph = edits.model.edges({w:w for w in vocabulary},audit,budget)
        neighbors = prior.neighbors(graph)
        common = {l for z in pages_for_fold.values() for l,_ in z}
        inventories = []
        for v,z in test.items():
            inv,transform = inventory(z,stock,mapping,stage,common)
            inventories.append(inv)
            changed[v].update(transform)
        choices,n,c = tails.group_choices(pages_for_fold,inventories,neighbors,audit,budget)
        totals.update(lines=n,changed=c)
        for v,f in fits.items():
            alpha = {}
            for k,q in learned.marginal(f,stock,audit).items():
                p = normalized.pushforward(q,mapping,audit)
                s,r = prior.moments(p,graph,neighbors,audit)
                alpha[k] = r/(1-s) if s<1 else None
            assert not (groups[v].keys()&choices.keys())
            for g,z in sorted(choices.items()):
                budget()
                groups[v][g] = tails.group_bound(z,alpha,audit)
        receipt = dict(fold=held,lines=n,changed=c,stock=len(stock),quotient_stock=len(vocabulary),
                       map_sha=sha256(encode(sorted(variants.items()))).hexdigest(),groups=len(choices))
        receipts[str(held)] = receipt
        checkpoint(receipt)
    views = {v:tails.summarize(z,totals['changed'],1809000+i,audit) for i,(v,z) in enumerate(groups.items())}
    eligible = all(min(z['width'],z['prefix'])>=100 for z in changed.values())
    outcome = 'UNASSESSABLE_JOINT_SPELLING_EQUIVALENCE'
    if eligible and all(z['support'] for z in views.values()):
        outcome = 'JOINT_SPELLING_EQUIVALENCE_OPEN'
        if all(z['metrics']['lower']['robust'] for z in views.values()):
            outcome = 'ROBUST_JOINT_SPELLING_EQUIVALENCE_EDIT_EXCESS'
        elif all(z['metrics']['upper']['robust'] for z in views.values()):
            outcome = 'ROBUST_JOINT_SPELLING_EQUIVALENCE_EDIT_DEFICIT'
    return dict(outcome=outcome,decision=dict(status=outcome,transformation_supported=eligible),
                views=views,folds=receipts,scope=dict(totals),source_policy_counts=policy,
                transformations={v:dict(z) for v,z in changed.items()})


def qualify():
    tails.qualify()
    examples = {'qdeeldaiin':('qdeldain','deldain'),'qiid':('qid','id'),
                'qiindi':('qiindi','iindi'),'q':('q','q'),'deeel':('deeel','deeel')}
    for audit in (False,True):
        assert {w:spelling(w,audit) for w in examples}==examples
        stock = {'deldain','qdeeldaiin','qat'}
        words = {w:spelling(w,audit) for w in stock}
        mapping = {w:u for w,(_,u) in words.items()}
        stage = {w:u for w,(u,_) in words.items()}
        p = normalized.pushforward(dict(deldain=.25,qdeeldaiin=.5,qat=.25),mapping,audit)
        assert p==dict(deldain=.75,at=.25)
        rows = [dict(word=w,locus='x',role='r',kind=1) for w in words]
        z,n = inventory(rows,stock,mapping,stage,{'x'})
        assert z['x']['r',1]==Counter(deldain=2,at=1)
        assert n==Counter(known=3,width=1,prefix=2,both=1)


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
                progress.write(encode(row));progress.flush()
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
    for audit in (False,True):
        receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert len(r['folds'])==5 and len(r['views'])==2
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
                 checks=['two complete normalization implementations',
                         'collision and marginal pushforward','opportunity and condition preservation',
                         'variable-denominator and full invented phase audit']))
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
    assert len(freeze)==40 and subprocess.check_output(
        ['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
