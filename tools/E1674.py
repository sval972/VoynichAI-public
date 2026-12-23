"""Compare occurrence-level and physical-group vocabulary coverage forecasts."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
from math import fsum, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1671 as prior

base,edits,model,encode = prior.base,prior.edits,prior.model,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1674'
REG = 'data/metadata/E1674_registration.json'
PROTOCOL = 'experiments/E1674_GROUP_NOVELTY_PROTOCOL.md'
CODE = 'tools/E1674.py'
LAWS = ('OCCURRENCE','GROUP','BASE','SPLICE')


def counts(rows,audit):
    occurrence = Counter(r['word'] for r in rows)
    if audit:
        own_group = Counter((r['word'],r['group']) for r in rows)
    else:
        groups = defaultdict(set)
        for r in rows:
            groups[r['word']].add(r['group'])
    cells = defaultdict(lambda:[0,0,0])
    for r in rows:
        word,role,group = (r[k] for k in ('word','role','group'))
        shape = model.shape(word)
        count = occurrence[word]
        singleton = count==1
        confined = own_group[word,group]==count if audit else len(groups[word])==1
        for key in ((),(role,len(word)),(role,*shape)):
            bucket = cells[key]
            bucket[0] += 1
            bucket[1] += singleton
            bucket[2] += confined
    return dict(cells)


def unseen(cells,role,shape):
    g = cells[()]
    out = [Fraction(g[j]+1,g[0]+2) for j in (1,2)]
    for key in ((role,shape[0]),(role,*shape)):
        count = cells.get(key,[0,0,0])
        out = [(count[j]+8*p)/(count[0]+8) for j,p in zip((1,2),out,strict=True)]
    assert 0<out[0]<=out[1]<1
    return out


def summarize(groups,audit,index):
    rows = []
    for g,items in sorted(groups.items()):
        n = len(items)
        observed = sum(known for known,_ in items)/n
        q = {k:fsum(p[k] for _,p in items)/n for k in LAWS}
        brier = {k:fsum((p[k]-event)**2 for event,p in items)/n for k in LAWS}
        score = {k:fsum(log2(p[k] if event else 1-p[k]) for event,p in items)/n for k in LAWS}
        rows.append(dict(group=g,words=n,observed=observed,expected=q,brier=brier,score=score))
    boot = base.reference_bootstrap if audit else base.bootstrap
    contrasts = {}
    for a,b in combinations(LAWS,2):
        details = [dict(group=r['group'],glyphs=1,gain_bits=r['score'][a]-r['score'][b]) for r in rows]
        contrasts[a+'-'+b] = boot(details,1674000+index)
    n = len(rows)
    observed = 1000*fsum(r['observed'] for r in rows)/n
    rates = {}
    for k in LAWS:
        expected = 1000*fsum(r['expected'][k] for r in rows)/n
        rates[k] = dict(expected=expected,passes=abs(expected-observed)<=5,
                        brier=fsum(r['brier'][k] for r in rows)/n)
    return dict(contrasts=contrasts,observed=observed,rates=rates,group_summary=rows)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,v in enumerate(edits.VIEWS):
        words,ledger,coverage = prior.prior.previous.project(entries[v],budget)
        queries,rejected,tables,stocks,roster = prior.prior.prepare(words,audit,budget)
        novel = sum(r['novel'] for _,r,_ in queries)
        assert owned or (len(queries),novel)==prior.EXPECTED[v]
        support = dict(novel=novel,known=len(queries)-novel,groups=len({r['group'] for _,r,_ in queries}))
        checkpoint(dict(view=v,support=support))
        out = dict(support=support,coverage=coverage,identities=ledger,rejected=rejected,stock=roster)
        views[v] = out
        if min(support['known'],support['novel'])<100 or support['groups']<20:
            continue
        training = {}
        for fold in sorted(tables):
            fit = [r for r in words if r['fold']!=fold]
            training[fold] = counts(fit,audit)
        fitted,rows,groups = {},[],defaultdict(list)
        for w,r,key in queries:
            budget()
            fold,role,shape = key[0],r['role'],key[1:]
            slot = (fold,role,*shape)
            if slot not in fitted:
                exact = unseen(training[fold],role,shape)
                membership,_ = prior.masses(role,stocks[key],tables[fold],audit,budget)
                p = dict(zip(LAWS,[*map(float,exact),1-membership['BASE'],1-membership['SPLICE']],strict=True))
                assert all(0<v<1 for v in p.values())
                fitted[slot] = p,[str(x) for x in exact]
            p,_ = fitted[slot]
            assert (w not in stocks[key].words)==r['novel']
            groups[r['group']].append((r['novel'],p))
            rows.append([r['locus'],r['position'],r['group'],r['word_sha256'],list(slot),r['novel']])
        out.update(summarize(groups,audit,i),rows=rows,
            fields=['locus','position','group','word_sha256','slot','novel'],
            slot_forecasts=[[list(k),p,exact] for k,(p,exact) in sorted(fitted.items())],
            training=[[fold,[[list(k),n] for k,n in sorted(c.items())]] for fold,c in sorted(training.items())])
    if any('contrasts' not in v for v in views.values()):
        return dict(outcome='UNASSESSABLE_GROUP_NOVELTY_SUPPORT',views=views,source_policy_counts=policy)
    def wins(law,rival):
        direct = LAWS.index(law)<LAWS.index(rival)
        key = f'{law}-{rival}' if direct else f'{rival}-{law}'
        sign = 1 if direct else -1
        return all(sign*q['contrasts'][key]['summary']['mean']>.02 and
                   sign*q['contrasts'][key]['summary']['low' if direct else 'high']>1e-10 for q in views.values())
    winners = [law for law in LAWS if all(wins(law,rival) for rival in LAWS if rival!=law)]
    assert len(winners)<=1
    return dict(outcome=(winners[0]+'_WINS') if winners else 'UNRESOLVED_GROUP_NOVELTY',
                views=views,source_policy_counts=policy,
                novelty_rate_fit={k:all(v['rates'][k]['passes'] for v in views.values()) for k in LAWS})


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,prior.prior.previous.prior.prior.prior.working_set())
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
        return prior.prior.previous.prior.prior.prior.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
        raise


def qualify():
    rows = [dict(word=w,group=g,role='BODY') for w,g in
            (('aaaad','g1'),('aaaad','g1'),('aacad','g1'),('aacad','g2'),('abbad','g2'))]
    a,b = [counts(rows,x) for x in (False,True)]
    assert a==b and a[()]==[5,1,3]
    p,q = unseen(a,'BODY',model.shape('aacad'))
    assert 0<p<q<1
    assert unseen(a,'LAST',(12,'x','y'))==[Fraction(2,7),Fraction(4,7)]
    prior.qualify()


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in prior.fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert sum(len(v['rows']) for v in r['views'].values())==17676
    assert all(len(v['training'])==5 for v in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['group and occurrence removal two ways','exact shrinkage and fallback',
                'binary comparator and original stock','17,676 held-out predictions','gzip and complete audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    source = prior.prior.owned_source
    split,folds = base.load(source.SPLIT),base.load(source.FOLDS)['folds']
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__ == '__main__':
    main()
