"""Test exact earlier-word context against geometry for binary i-run width."""
from collections import Counter, defaultdict
from hashlib import sha256
from math import exp, fsum, log, log2
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1727 as donors

whole,base,page,edits,aligned,encode = donors.whole,donors.base,donors.page,donors.edits,donors.aligned,donors.encode
SOURCE = donors.SOURCE
OUT = 'results/E1734'
REG = 'data/metadata/E1734_registration.json'
PROTOCOL = 'experiments/E1734_LEXICAL_CONTEXT_WIDTH_PROTOCOL.md'
CODE = 'tools/E1734.py'
MODELS = ('BASE','GEOM','WORD')
PAIRS = ((1,0),(2,0),(2,1))


def close_word(a,b):
    if len(a)==len(b):
        return sum(x!=y for x,y in zip(a,b,strict=True))<=1
    if len(a)>len(b):
        a,b = b,a
    if len(b)-len(a)!=1:
        return False
    i = next((k for k,(x,y) in enumerate(zip(a,b)) if x!=y),len(a))
    return a[i:]==b[i+1:]


def geometry(w):
    return len(w),w[0],w[-1],'i' in w,'e' in w


def project(records,audit,budget):
    ordered = defaultdict(list)
    for l,r in records.items():
        ordered[r['page']].append((r['role']['source_line_start'],l))
    contexts = {}
    for ls in ordered.values():
        ls.sort()
        for (a,left),(b,target) in zip(ls,ls[2:]):
            assert a<b
            contexts[target] = left,records[left]['tokens'][1]
    rows = []
    disposition = Counter()
    for r in whole.project(records,audit,budget):
        if not r['kind'] or r['kind'][1] not in (1,2):
            disposition['OUTSIDE_BINARY_CLASS'] += 1
            continue
        s,k = r['kind']
        candidate = contexts.get(r['locus'])
        donor = None
        if not candidate:
            disposition['NO_EARLIER_CONTEXT'] += 1
        else:
            l,w = candidate
            assert records[l]['page']==r['page']
            if any(close_word(w,s[0]+'i'*k+s[1]) for k in (1,2)):
                disposition['DIRECT_NEIGHBOR_EXCLUDED'] += 1
            else:
                donor = w
                disposition['ELIGIBLE_CONTEXT'] += 1
        rows.append(r | dict(shape=s,double=int(k==2),donor=donor,donor_locus=candidate[0] if donor else None,
                             geometry=geometry(donor) if donor else None))
    return rows,dict(disposition)


def log_odds(p):
    return log(p/(1-p))


def sigmoid(x):
    return 1/(1+exp(-x))


def estimate(items,audit):
    groups = Counter(g for g,_,_ in items)
    if len(groups)<3 or len({y for _,y,_ in items})<2:
        return None
    cases = [(1/groups[g],y,b) for g,y,b in items]
    lo,hi = -log(4.),log(4.)
    add = fsum if audit else sum
    for _ in range(55):
        mid = (lo+hi)/2
        derivative = add(w*(sigmoid(b+mid)-y) for w,y,b in cases)+2*mid
        if derivative<0:
            lo = mid
        else:
            hi = mid
    return (lo+hi)/2


def fit(rows,audit,budget):
    f = donors.fit(rows)
    folds = {r['fold'] for r in rows}
    nested = {}
    for j in folds:
        budget()
        fit_rows = [r for r in rows if r['fold']!=j]
        assert not ({r['group'] for r in fit_rows} & {r['group'] for r in rows if r['fold']==j})
        nested[j] = donors.fit(fit_rows)
    tab = defaultdict(list)
    ready = [(r,log_odds(donors.baseline(nested[r['fold']],r))) for r in rows if r['donor']]
    for r,p in ready:
        tab[r['geometry']].append((r['group'],r['double'],p))
    shape = {k:b for k,h in tab.items() if (b:=estimate(h,audit)) is not None}
    tab = defaultdict(list)
    for r,p in ready:
        tab[r['donor']].append((r['group'],r['double'],p+shape.get(r['geometry'],0.)))
    word = {k:b for k,h in tab.items() if (b:=estimate(h,audit)) is not None}
    return dict(base=f,geometry=shape,word=word),dict(eligible_fit_targets=len(ready),geometry_effects=len(shape),word_effects=len(word),
          exact_word_effects={edits.word_hash(w):dict(shift=b,groups=len({g for g,_,_ in tab[w]})) for w,b in sorted(word.items())})


def predict(f,r):
    p = donors.baseline(f['base'],r)
    g = log_odds(p)+f['geometry'].get(r['geometry'],0.)
    return (p,sigmoid(g),sigmoid(g+f['word'].get(r['donor'],0.))),r['donor'] in f['word']


def summaries(rows,seed,audit):
    groups = defaultdict(list)
    for r in rows:
        groups[r['group']].append(r)
    if not groups:
        return {}
    out = {}
    boot = base.reference_bootstrap if audit else base.bootstrap
    for m,b in PAIRS:
        values = [dict(group=g,glyphs=len(rs),gain_bits=fsum(r['bits'][m]-r['bits'][b] for r in rs)) for g,rs in sorted(groups.items())]
        out[MODELS[m]+'-'+MODELS[b]] = boot(values,seed)['summary']
    measures = {'observed':fsum(fsum(r['double'] for r in rs)/len(rs) for rs in groups.values())/len(groups)}
    for j,m in enumerate(MODELS):
        means = [fsum(r['probabilities'][j] for r in rs)/len(rs) for rs in groups.values()]
        errors = [fsum((r['double']-r['probabilities'][j])**2 for r in rs)/len(rs) for rs in groups.values()]
        measures[m] = dict(prevalence=fsum(means)/len(means),brier=fsum(errors)/len(errors))
    return dict(contrasts=out,measures=measures)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows,disposition = project(recs,audit,budget)
        fits,details = {},{}
        for j in sorted({r['fold'] for r in rows}):
            budget()
            train = [r for r in rows if r['fold']!=j]
            assert not ({r['group'] for r in train} & {r['group'] for r in rows if r['fold']==j})
            fits[j],details[str(j)] = fit(train,audit,budget)
        scored = []
        for r in rows:
            if not r['donor']:
                continue
            p,active = predict(fits[r['fold']],r)
            scored.append({k:r[k] for k in ('locus','group','i','fold','double','role','donor_locus')}
                | dict(geometry=r['geometry'],donor_sha=edits.word_hash(r['donor']),word_active=active,
                       probabilities=p,bits=[log2(x if r['double'] else 1-x) for x in p]))
        a = [r for r in scored if r['word_active']]
        n,g = len(scored),len({r['group'] for r in scored})
        na,ga = len(a),len({r['group'] for r in a})
        support = dict(targets=n,groups=g,word_active=na,word_active_groups=ga,passes=n>=250 and g>=20 and na>=80 and ga>=12)
        views[v] = dict(support=support,dispositions=disposition,ledger=scored,training=details,
                        all=summaries(scored,1734000+100*i,audit),active=summaries(a,1734001+100*i,audit))
        checkpoint(dict(view=v,support=support))
    if not all(z['support']['passes'] for z in views.values()):
        status = 'UNASSESSABLE'
    else:
        q = [z['all']['contrasts'] for z in views.values()]
        def wins(r,k):
            return r[k]['mean']>.01 and r[k]['low']>1e-10
        if all(wins(r,'WORD-GEOM') and wins(r,'WORD-BASE') for r in q):
            status = 'LEXICAL_CUE'
        elif all(wins(r,'GEOM-BASE') and -.01<r['WORD-GEOM']['low']<=r['WORD-GEOM']['high']<.01 for r in q):
            status = 'GEOMETRY_SUFFICIENT'
        else:
            status = 'UNRESOLVED'
    return dict(outcome=status,decision=dict(context=status),views=views,source_policy_counts=policy)


def qualify():
    assert close_word('abcd','abc') and close_word('abcd','abce') and close_word('abcd','abcd')
    assert not close_word('abcd','abef') and not close_word('abcd','abcfde')
    assert geometry('dalo')==geometry('daro')
    rows = [('A',1,0.),('B',1,0.),('C',1,0.),('D',0,0.)]
    a,b = (estimate(rows,x) for x in (False,True))
    assert a>0 and abs(a-b)<1e-13
    assert estimate(rows[:2],False) is None and estimate(rows[:3],True) is None


def fixture():
    codes = '123456789abcdefghijklmnopq'
    alphabet = aligned.edit.ALPHABET
    history = defaultdict(list)
    for r,split,folds in whole.fixture():
        key = r['view'],r['locus_id'].rsplit('.',1)[0]
        rows = history[key]
        current = 'dalo' if len(rows)%2 else 'daro'
        y = bool(len(rows)>=2 and rows[-2]=='daro') ^ (len(rows)%7==0)
        rows.append(current)
        words = list(r['tokens'])
        words[1] = current
        words[2:5] = [a+'i'*(1+y)+b for a,b in (('da','n'),('to','r'),('po','n'))]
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
    assert r['outcome']=='LEXICAL_CUE'
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
               checks=['group-balanced residual and refusal','same-geometry planted lexical cue',
                       'full earlier-context folds and independent replay']))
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
