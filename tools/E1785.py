"""Calibrate the exact-copy one-edit deficit on paired historical writing."""
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1774 as control, E1775 as prior

base,page,edits,aligned,encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
bound = prior.bound
historical = control.historical
SOURCE = control.SOURCE
OUT = 'results/E1785'
REG = 'data/metadata/E1785_registration.json'
PROTOCOL = 'experiments/E1785_HISTORICAL_ONE_EDIT_CAPACITY_CONTROL_PROTOCOL.md'
CODE = 'tools/E1785.py'
NATIVE,FORMS = control.NATIVE,control.FORMS


def audit_edges(words,budget):
    alphabet = defaultdict(set)
    for w in words:
        alphabet[len(w)].update(w)
    by_length = {n:sorted(cs) for n,cs in alphabet.items()}
    edges = set()
    for j,w in enumerate(sorted(words)):
        if j%64==0:
            budget()
        for i,ch in enumerate(w):
            a,b = w[:i],w[i+1:]
            v = a+b
            if v in words:
                edges.add(tuple(sorted((w,v))))
            for c in by_length[len(w)]:
                if c<=ch:
                    continue
                v = a+c+b
                if v in words:
                    edges.add((w,v))
    assert len(edges)<=1_000_000
    return edges


def summary(groups,audit,budget):
    data = prior.group_data(groups)
    counts = [sum(r['counts'][i] for r in data.values()) for i in range(3)]
    n,h,e = counts
    support = len(data)>=20 and n>=10000 and h>=100 and e>=100
    panels = {}
    if support:
        for omit in (None,*data):
            budget()
            z = [r for g,r in data.items() if g!=omit]
            a,b,c = [prior.panel(z,d,audit) for d in (-prior.GUARD,0,prior.GUARD)]
            panels[omit or 'FULL'] = b | dict(stable=a['status']==b['status']==c['status'])
    ledger = {g:[[list(k),list(map(str,r))] for k,r in cells.items()] for g,cells in groups.items()}
    return dict(support=support,counts=counts,groups=len(data),panels=panels,ledger=ledger)


def corpus(data,labels,audit,budget,checkpoint):
    counts = control.training_counts(data)
    scores,training = {v:{} for v in labels},{}
    for k in range(5):
        budget()
        model = control.fit(counts,{k})
        if model is None:
            continue
        laws,_ = model
        frames,selection = control.frame(data,laws,k,audit,budget)
        training[str(k)] = dict(selection=selection,views={})
        cached = {}
        for v,p,q in zip(labels,laws,frames,strict=True):
            stock = frozenset(p)
            if stock not in cached:
                graph = audit_edges(stock,budget) if audit else edits.model.edges({w:w for w in stock},False,budget)
                cached[stock] = graph,prior.neighbors(graph)
            graph,adjacency = cached[stock]
            p2,e = prior.moments(p,graph,adjacency,audit)
            training[str(k)]['views'][v] = dict(types=len(p),edges=len(graph),graph_sha=sha256(encode(sorted(graph))).hexdigest())
            assert not scores[v].keys()&q.keys()
            for g,pages in sorted(q.items()):
                budget()
                cells = {}
                for name,lines in sorted(pages.items()):
                    z = prior.exact_edit_counts(lines,adjacency,audit)
                    if z[0]:
                        cells[name,'NEUTRAL',0] = (*z,p2,e)
                if cells:
                    scores[v][g] = cells
        checkpoint(dict(corpus=labels[0],fold=k,paired_pages=selection['selected']))
    return {v:summary(q,audit,budget) for v,q in scores.items()},training


def evaluate(native_raw,historical_raw,split,folds,audit,budget,checkpoint,owned):
    native_data,native_lineage = control.native_positions(native_raw,split,folds,audit,budget,owned)
    if native_data is None:
        return dict(outcome='UNASSESSABLE_ALIGNMENT',decision=dict(status='UNASSESSABLE_ALIGNMENT'),views={},lineage=native_lineage)
    historical_data,historical_lineage = control.paired_history(historical_raw,audit,budget,owned)
    a,nt = corpus(native_data,NATIVE,audit,budget,checkpoint)
    b,ht = corpus(historical_data,FORMS,audit,budget,checkpoint)
    assert a[NATIVE[0]]==a[NATIVE[1]]
    native,history = prior.decision(a),prior.decision(b)
    if native=='UNASSESSABLE' or history=='UNASSESSABLE':
        result = 'UNASSESSABLE_SUPPORT'
    elif native=='ROBUST_ONE_EDIT_EXCESS' and history=='ROBUST_ONE_EDIT_EXCESS':
        result = 'SHARED_COPY_EDIT_EXCESS'
    elif native=='ROBUST_ONE_EDIT_EXCESS' and history=='COPY_EDIT_CAPACITY_OPEN':
        result = 'LIMITED_HISTORICAL_CONTRAST'
    else:
        result = 'UNRESOLVED'
    return dict(outcome=result,decision=dict(status=result,native=native,historical=history),views=a|b,
                training=dict(native=nt,historical=ht),native_lineage=native_lineage,historical_lineage=historical_lineage)


def qualify():
    prior.qualify()
    forms = {w:w for w in ('aaa','aba','àba','baa','éba','aa','aaé','aaéa','e\u0301ba')}
    a = edits.model.edges(forms,False)
    assert a==edits.model.edges(forms,True)==audit_edges(set(forms),lambda:None)


def run_once(native_source,historical_source,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress, (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            def log_pass(source,role):
                path,digest = source
                budget()
                assert path not in consumed
                journal.write(encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)
            log_pass(native_source,'DERIVED_TRAIN')
            native_raw = edits.read_archive(*native_source,True)
            log_pass(historical_source,'DERIVED_PAIRED_HISTORICAL')
            historical_raw = historical.historical.read(*historical_source)
            result = evaluate(native_raw,historical_raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    p,q = out+'/invented_train.jsonl.gz',out+'/invented_historical.jsonl.gz'
    with gzip.open(ROOT/p,'xb') as f:
        for row,split,folds in bound.fixture():
            f.write(encode(row))
    with gzip.open(ROOT/q,'xb') as f:
        for row in control.fixture_history():
            f.write(encode(row))
    for audit in (False,True):
        receipt = run_once((p,base.sha(p)),(q,base.sha(q)),split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['historical_lineage']['statuses']['accepted']==59158
    assert set(r['views'])==set(NATIVE+FORMS)
    assert all(v['counts'][0]>0 for v in r['views'].values())
    assert all(len(states)==5 for states in r['training'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['literal paired extraction and first-word refusal','independent Unicode codepoint graph construction',
                'paired hash cap and source-fold routing','full invented four-reading capacity audit']))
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
    native_source = next((k,v) for k,v in SOURCE.items() if k not in historical.SOURCE)
    historical_source = next(iter(historical.SOURCE.items()))
    print(json.dumps(run_once(native_source,historical_source,split,folds,OUT,audit,freeze)))




if __name__=='__main__':
    main()
