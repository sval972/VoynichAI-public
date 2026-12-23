"""Compare final-word unfamiliarity at a common fitting word budget."""
from collections import Counter, defaultdict
from hashlib import sha256
from io import BytesIO
from math import comb, fsum, prod
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1839 as native, E1602 as historical

base, page, edits, aligned, encode = native.base,native.page,native.edits,native.aligned,native.encode
SOURCE = native.SOURCE | historical.SOURCES
OUT = 'results/E1847'
REG = 'data/metadata/E1847_registration.json'
PROTOCOL = 'experiments/E1847_HISTORICAL_FINAL_NOVELTY_PROTOCOL.md'
CODE = 'tools/E1847.py'
WORD_BUDGET = 3000
NATIVE = ('ZL_EVA','IT_EVA')
CONTROL = ('WORMIANUS_ABBREVIATED','WORMIANUS_EXPANDED')
FORM_NAMES = ('facs','dipl')


def absence(n,f,m,audit):
    assert 0<=f<=n and 0<=m<=n
    if f>n-m:
        return 0.
    if audit:
        return comb(n-f,m)/comb(n,m)
    return prod((n-m-i)/(n-i) for i in range(f))


def line_score(forms,active,get_probability):
    width = tuple(len(w[-1]) for w in forms)
    body = [j for j in range(1,len(forms[0])-1)
            if tuple(len(w[j]) for w in forms)==width]
    if not body:
        return None
    words = forms[active]
    q = get_probability(words[-1])
    others = [get_probability(words[j]) for j in body]
    return q,fsum(others)/len(others),len(body),any(p!=q for p in others),width


def native_lines(z):
    return [(r['group'],r['fold'],(tuple(r['tokens']),tuple(map(tuple,r['units'])))) for r in z.values()]


def historical_lines(rows,lineage):
    by_line = defaultdict(list)
    for r in rows:
        by_line[r['page'],r['line']].append(r)
    excluded = {(r['page'],r['line']) for r in lineage['excluded']}
    counts = Counter()
    result = []
    for key,z in sorted(by_line.items()):
        if key in excluded:
            counts['known_barrier'] += 1
        elif len(z)!=1:
            counts['multiple_runs'] += 1
        elif len(z[0]['ids'])<3:
            counts['too_short'] += 1
        else:
            r = z[0]
            result.append((r['page'],r['fold'],tuple(r['forms'][f] for f in FORM_NAMES)))
            counts['intact'] += 1
    assert sum(counts.values())==len(by_line)
    return result,dict(counts)


def central(draws):
    xs = sorted(draws)
    assert len(xs)==2000
    return [xs[50],xs[1949]]


def effect(values,seed,audit):
    samples = [x for _,x in sorted(values.items())]
    n = len(samples)
    total = fsum(samples)
    mean = total/n
    omissions = [(total-x)/(n-1) for x in samples]
    rng = Random(seed)
    if audit:
        draws = [fsum(samples[int(rng.random()*n)] for _ in range(n))/n for _ in range(2000)]
    else:
        draws = [fsum(rng.choices(samples,k=n))/n for _ in range(2000)]
    interval = central(draws)
    return dict(mean=mean,deletion=[min(omissions),max(omissions)],range=interval,
                passes=min(mean,*omissions)>.02 and interval[0]>0),draws


def evaluate_panel(lines,active,seed,audit,budget,word_budget):
    by_fold = defaultdict(Counter)
    total = Counter()
    for g,f,forms in lines:
        words = forms[active]
        by_fold[f].update(words)
        total.update(words)
    train = {f:total-c for f,c in by_fold.items()}
    sizes = {str(f):v.total() for f,v in train.items()}
    out = dict(fit_words=sizes,lines=len(lines),scored=0,groups=0,variable=0,support=False,
               fitting_gate=len(sizes)==5 and min(sizes.values(),default=0)>=word_budget)
    if not out['fitting_gate']:
        return out,[]
    by_group = defaultdict(list)
    widths = Counter()
    cache = defaultdict(dict)
    for j,(g,f,forms) in enumerate(lines):
        if j%200==0:
            budget()
        def lookup(word):
            freq = train[f][word]
            if freq not in cache[f]:
                cache[f][freq] = absence(sizes[str(f)],freq,word_budget,audit)
            return cache[f][freq]
        z = line_score(forms,active,lookup)
        if z is None:
            continue
        q,p,n,d,width = z
        by_group[g].append((q,p,n,d))
        widths[width] += 1
    out.update(groups=len(by_group),scored=sum(map(len,by_group.values())),
               variable=sum(d for z in by_group.values() for _,_,_,d in z),
               candidates=sum(n for z in by_group.values() for _,_,n,_ in z),
               matched_widths=[[list(k),v] for k,v in sorted(widths.items())])
    out['support'] = out['groups']>=25 and out['scored']>=150 and out['variable']>=50
    if len(by_group)<2:
        return out,[]
    ledger = {}
    for g,z in sorted(by_group.items()):
        ledger[g] = dict(lines=len(z),final=fsum(q for q,_,_,_ in z)/len(z),
                         body=fsum(p for _,p,_,_ in z)/len(z),
                         delta=fsum(q-p for q,p,_,_ in z)/len(z))
    stats,draws = effect({g:z['delta'] for g,z in ledger.items()},seed,audit)
    final,body = [fsum(z[k] for z in ledger.values())/len(ledger) for k in ('final','body')]
    return out|stats|dict(final=final,body=body,ledger=ledger),draws


def decision(views, draws):
    contrasts = {}
    for a in NATIVE:
        for b in CONTROL:
            if not draws[a] or not draws[b]:
                continue
            n,h = views[a],views[b]
            point = n['mean']-h['mean']
            deletion = n['deletion'][0]-h['deletion'][1], n['deletion'][1]-h['deletion'][0]
            band = central([x-y for x,y in zip(draws[a],draws[b],strict=True)])
            contrasts[a+'_'+b] = dict(mean=point,deletion=deletion,range=band,
                                      passes=min(point,*deletion)>.02 and band[0]>0)
    outcome = 'OPEN_FINAL_NOVELTY_CONTROL'
    if not all(z['support'] for z in views.values()):
        outcome = 'UNASSESSABLE_FINAL_NOVELTY_CONTROL'
    elif all(views[v]['passes'] for v in NATIVE) and all(z['passes'] for z in contrasts.values()):
        outcome = 'NATIVE_STRONGER_FINAL_NOVELTY'
    elif all(z['passes'] for z in views.values()):
        outcome = 'SHARED_FINAL_NOVELTY'
    return dict(status=outcome,contrasts=contrasts)


def evaluate(raw,alignment,runs,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    words,ancestry = historical.historical.paired_runs(BytesIO(alignment),BytesIO(runs),audit,budget,not owned)
    history,counts = historical_lines(words,ancestry)
    native_data = {w:native_lines(entries[w]) for w in NATIVE}
    del entries,words
    views,draws = {},{}
    for k,v in enumerate(NATIVE+CONTROL):
        native_panel = k<2
        lines = native_data[v] if native_panel else history
        active = 0 if native_panel else k-2
        views[v],draws[v] = evaluate_panel(lines,active,1847000+min(k,2),audit,budget,WORD_BUDGET)
        z = views[v]
        checkpoint(dict(view=v,lines=z['lines'],scored=z['scored'],groups=z['groups'],support=z['support']))
    d = decision(views,draws)
    return dict(outcome=d['status'],decision=d,views=views,historical_coverage=counts,
                historical_policy=ancestry['statuses'],source_policy_counts=policy)


def qualify():
    for audit in (False,True):
        for n in range(1,18):
            for f in range(n+1):
                for m in range(n+1):
                    exact = comb(n-f,m)/comb(n,m)
                    assert abs(absence(n,f,m,audit)-exact)<1e-14
        x = (('aaaa','cccc','bbb','dddd'),(('A',)*4,('B',)*4,('C',)*3,('D',)*4))
        q,p,n,d,w = line_score(x,0,lambda w:1. if w in ('aaaa','dddd') else .25)
        assert (q,p,n,d,w)==(1.,.25,1,True,(4,4))
        line = dict(page='p',line='l',fold=0,ids=['a','b','c'],forms={f:(('a',),)*3 for f in FORM_NAMES})
        assert historical_lines([line],dict(excluded=[line]))==([],dict(known_barrier=1))
        assert historical_lines([line,line],dict(excluded=[]))==([],dict(multiple_runs=1))
        assert historical_lines([line],dict(excluded=[]))[1]==dict(intact=1)
        views,draws = {},{}
        for i,v in enumerate(NATIVE+CONTROL):
            value = .08 if i<2 else .01
            r,draws[v] = effect({str(g):value for g in range(30)},1847000+min(i,2),audit)
            views[v] = r|dict(support=True)
        assert decision(views,draws)['status']=='NATIVE_STRONGER_FINAL_NOVELTY'


def historical_fixture():
    records,runs = [],[]
    def add(p,line,pairs,barrier=False):
        ids = []
        for f,d in pairs:
            idx = len(records)
            rid = f'owned{idx}'
            changed = f!=d
            records.append(dict(record_id=rid,byte_start=idx,page_event_path=p,line_event_path=line,
                status='accepted',facs=f,dipl=d,**{'class':'marked_changed' if changed else 'unchanged'},
                outside_chunks=['',''] if changed else [f],
                spans=[dict(facs=dict(text=f),dipl=dict(text=d))] if changed else []))
            ids.append(rid)
        runs.append(dict(run_id=f'run{len(runs)}',record_ids=ids,page_event_path=p,line_event_path=line))
        if barrier:
            records.append(dict(record_id=f'owned{len(records)}',byte_start=len(records),page_event_path=p,
                               line_event_path=line,status='excluded',reason='invented barrier'))
    for i in range(123):
        p = f'ownedpage{i}'
        for j in range(83):
            c = chr(0x100+(i+j)%100)
            target = c+c+'ab' if j%3 else 'body'
            words = ('head','body','same','mere','word',target)
            add(p,f'l{j}',[(w,w+'a') for w in words],barrier=j%21==0)
    return tuple(b''.join(map(encode,z)) for z in (records,runs))


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<180
    try:
        with ((ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal,
              (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress):
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
                budget()
            raw = []
            for i,(path,digest) in enumerate(sources.items()):
                role = 'E008_DERIVED_TRAIN' if i==0 else 'E013_HISTORICAL_DERIVED'
                journal.write(encode(dict(path=path,sha256=digest,role=role)))
                journal.flush()
                consumed.append(path)
                raw.append(edits.read_archive(path,digest,True) if i==0 else historical.read(path,digest))
                checkpoint(dict(source=path,role=role))
            r = evaluate(*raw,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(r))<=16*1024**2
        return page.finalize(r,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    try:
        qualify()
        p,a,b = [out+'/'+n+'.jsonl.gz' for n in ('invented_native','invented_alignment','invented_runs')]
        with gzip.open(ROOT/p,'xb') as f:
            for r,split,folds in native.fixture():
                f.write(encode(r))
        for path,z in zip((a,b),historical_fixture(),strict=True):
            with gzip.open(ROOT/path,'xb') as f:
                f.write(z)
        sources = {q:base.sha(q) for q in (p,a,b)}
        for audit in (False,True):
            receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        r = base.readgz(out+'/producer.json.gz')
        assert len(r['views'])==4 and all(z['fitting_gate'] and z['scored'] for z in r['views'].values())
        assert r['historical_coverage']['known_barrier']>0
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),native_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact probability checks','first word and barrier refusal','source and width accounting',
                'decision controls','both complete invented phases']))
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
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
