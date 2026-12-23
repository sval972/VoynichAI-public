"""Test cross-role page dependence at fixed familiar word marginals."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from math import fsum
from pathlib import Path
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1748 as bound

matched = bound.matched
base,page,edits,aligned,encode = bound.base,bound.page,bound.edits,bound.aligned,bound.encode
SOURCE = bound.SOURCE
OUT = 'results/E1754'
REG = 'data/metadata/E1754_registration.json'
PROTOCOL = 'experiments/E1754_CROSS_ROLE_PAGE_DEPENDENCE_PROTOCOL.md'
CODE = 'tools/E1754.py'
SELECT = 'experiments/20261107_POST_E1753_TRAIN_PRESELECTION.md'
MARGIN = .002


def matched_probabilities(p,q,audit):
    keys = sorted(p.keys()|q.keys()) if audit else p
    overlap = fsum(min(p.get(w,0.),q.get(w,0.)) for w in keys)
    independent = fsum(p.get(w,0.)*q.get(w,0.) for w in keys)
    assert 0<=independent<=overlap+1e-12<=1+2e-12
    return independent,overlap


def collision_counts(lines,audit,budget):
    stats = defaultdict(lambda:[0,0])
    def compare(a,b):
        for (r,c),p in a.items():
            for (s,d),q in b.items():
                if c!=d:
                    continue
                key = c,*sorted((r,s))
                z = stats[key]
                z[0] += p.total()*q.total()
                if audit:
                    z[1] += sum(p[w]*q[w] for w in p.keys()&q.keys())
                else:
                    z[1] += sum(n*q[w] for w,n in p.items())
    if audit:
        for i,(a,b) in enumerate(combinations(lines,2)):
            if i%100==0:
                budget()
            compare(a,b)
    else:
        earlier = defaultdict(Counter)
        for line in lines:
            budget()
            compare(line,earlier)
            for k,v in line.items():
                earlier[k].update(v)
    return stats


def panel(tables,selector,seed,audit):
    q = []
    for g,d in sorted(tables.items()):
        rows = [r for key,r in d.items() if selector(key)]
        if not rows:
            continue
        n = sum(r[0] for r in rows)
        observed = sum(r[1] for r in rows)
        independent = fsum(r[2] for r in rows)
        ceiling = fsum(r[3] for r in rows)
        q.append(dict(group=g,glyphs=n,observed=observed,independent=independent,ceiling=ceiling))
    if not q:
        return dict(support=False,pairs=0,groups=0,observed_hits=0)
    boot = base.reference_bootstrap if audit else base.bootstrap
    def summarize(which):
        z = [dict(group=r['group'],glyphs=r['glyphs'],gain_bits=r['observed']-r[which]) for r in q]
        return boot(z,seed)['summary']
    means = {k:fsum(r[k]/r['glyphs'] for r in q)/len(q) for k in ('observed','independent','ceiling')}
    p,h = sum(r['glyphs'] for r in q),sum(r['observed'] for r in q)
    a,b,c = [means[k] for k in ('observed','independent','ceiling')]
    requirement = max(0.,(a-b)/(c-b)) if c>b+1e-14 and a<=c+1e-14 else None
    return dict(support=p>=5000 and len(q)>=20 and h>=50,pairs=p,groups=len(q),observed_hits=h,
                rate=means,independent_gap=summarize('independent'),ceiling_gap=summarize('ceiling'),
                minimum_point_fraction=requirement,by_group=q)


def score(rows,fits,seed,audit,budget):
    stock = {k:f['stock'] for k,f in fits.items()}
    fresh = {k:bound.prepare(f,audit,budget)[0] for k,f in fits.items()}
    probs = {f:{(c,r,s):matched_probabilities(p[r,c],p[s,c],audit)
              for c in (0,1) for r in bound.earlier.ROLES for s in bound.earlier.ROLES if r<=s}
             for f,p in fresh.items()}
    pages,identities = defaultdict(dict),{}
    for r in rows:
        p,l = r['page'],r['locus']
        gid = r['group'],r['fold']
        assert identities.setdefault(p,gid)==gid
        line = pages[p].setdefault(l,defaultdict(Counter))
        if r['word'] in stock[r['fold']]:
            line[r['role'],int(bool(r['kind']))][r['word']] += 1
    groups = defaultdict(lambda:defaultdict(lambda:[0,0]))
    folds = {}
    for p,lines in pages.items():
        g,f = identities[p]
        assert folds.setdefault(g,f)==f
        counts = collision_counts(list(lines.values()),audit,budget)
        for k,r in counts.items():
            for i in range(2):
                groups[g][k][i] += r[i]
    table = {g:{k:[n,h,probs[folds[g]][k][0]*n,probs[folds[g]][k][1]*n]
               for k,(n,h) in sorted(z.items()) if n} for g,z in sorted(groups.items())}
    out = dict(CROSS=panel(table,lambda k:k[1]!=k[2],seed,audit),
               SAME=panel(table,lambda k:k[1]==k[2],seed+1,audit))
    roles = sorted(bound.earlier.ROLES)
    for i,(a,b) in enumerate(combinations(roles,2)):
        out[a+'_'+b] = panel(table,lambda k:k[1:]==(a,b),seed+10+i,audit)
    ledger = {g:[dict(cell=[*k],pairs=r[0],observed=r[1],independent=r[2],ceiling=r[3]) for k,r in z.items()]
              for g,z in table.items()}
    return dict(panels=out,ledger=ledger)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for i,(v,recs) in enumerate(entries.items()):
        rows = matched.whole.project(recs,audit,budget)
        fits,training = {},{}
        for k in sorted({r['fold'] for r in rows}):
            train = [r for r in rows if r['fold']!=k]
            assert not ({r['group'] for r in train}&{r['group'] for r in rows if r['fold']==k})
            fits[k],training[str(k)] = matched.prior.fit(train,audit,budget)
        z = score(rows,fits,1754000+100*i,audit,budget)
        views[v] = z | dict(training=training)
        c = z['panels']['CROSS']
        checkpoint(dict(view=v,support=c['support'],pairs=c['pairs']))
    x = [z['panels']['CROSS'] for z in views.values()]
    status = 'UNASSESSABLE'
    if all(z['support'] for z in x):
        status = 'UNRESOLVED'
        if all(z['independent_gap']['mean']>MARGIN and z['independent_gap']['low']>1e-10 for z in x):
            status = 'CROSS_ROLE_EXCESS'
        if all(z['ceiling_gap']['mean']>MARGIN and z['ceiling_gap']['low']>1e-10 for z in x):
            status = 'MARGINAL_CEILING_INADEQUATE'
    return dict(outcome=status,decision=dict(page_dependence=status),views=views,source_policy_counts=policy)


def qualify():
    s,i = ('SECOND',0),('INTERIOR',0)
    lines = [{s:Counter(a=1),i:Counter(b=1)},{s:Counter(a=1),i:Counter(a=1)},
             {s:Counter(b=1),i:Counter(b=1),('LAST',1):Counter(c=1)}]
    x = collision_counts(lines,False,lambda:None)
    assert x==collision_counts(lines,True,lambda:None)
    assert x=={(0,'INTERIOR','SECOND'):[6,2],(0,'SECOND','SECOND'):[3,1],(0,'INTERIOR','INTERIOR'):[3,1]}
    p,q = {'a':.8,'b':.2},{'a':.3,'b':.7}
    for audit in (False,True):
        a,b = matched_probabilities(p,q,audit)
        assert abs(a-.38)<1e-14 and abs(b-.5)<1e-14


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
    assert all(z['panels']['CROSS']['support'] for z in r['views'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact cross-line counts and class exclusion','finite marginal overlap ceiling','independent line-pair enumeration','full invented physical groups and audit']))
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
