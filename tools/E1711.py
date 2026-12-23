"""Test factorization of leading q and run length with exact matched margins."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import comb, fsum, log2
from pathlib import Path
import gzip
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import conditional_layout as exact
from tools import E1702 as prior

base, page, edits, aligned, encode = prior.base,prior.page,prior.edits,prior.aligned,prior.encode
SOURCE = prior.SOURCE
OUT = 'results/E1711'
REG = 'data/metadata/E1711_registration.json'
PROTOCOL = 'experiments/E1711_PREFIX_RUN_SEPARABILITY_PROTOCOL.md'
CODE = 'tools/E1711.py'
VIEWS, SIGNS = edits.VIEWS, prior.prior.SIGNS
TILTS = {'COPRESENCE':Fraction(2),'AVOIDANCE':Fraction(1,2)}


def role(i,n):
    return 'SECOND' if i==1 else 'LAST' if i==n-1 else 'INTERIOR'


def exact_sites(entries,audit,budget,owned):
    _, lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return None,None
    sites = [set(),set()]
    for r in lineage['receipts']:
        l = r['locus']
        a,b = [entries[v][l]['tokens'] for v in VIEWS]
        matches = {(i,j) for i,j,x,y,_,_ in r['matched'] if x==y and a[i]==b[j]}
        for i,j in matches:
            if (i-1,j-1) in matches and role(i,len(a))==role(j,len(b)):
                sites[0].add((l,i))
                sites[1].add((l,j))
    assert len(sites[0])==len(sites[1])
    return sites,dict(common_lines=lineage['lines'],exact_preceding_pairs=len(sites[0]))


def project(records,sites,audit,budget):
    rows = {s:[] for s in SIGNS}
    dispos = {s:Counter() for s in SIGNS}
    for l,r in sorted(records.items()):
        budget()
        words = r['tokens']
        for i,w in enumerate(words[1:],1):
            q = w.startswith('q')
            stripped = w[1:] if q else w
            if not re.fullmatch('[a-z]+',stripped):
                for s in SIGNS:
                    dispos[s]['EMPTY_OR_OTHER_CODEPOINT'] += 1
                continue
            y = words[i-1].endswith('y')
            runs = prior.duration.word_runs(stripped,audit)
            for s in SIGNS:
                selected = [(start,n) for sign,start,n in runs if sign==s]
                if len(selected)!=1:
                    dispos[s]['ZERO_OR_MULTIPLE_RUNS'] += 1
                    continue
                start,n = selected[0]
                if start==0 or start+n==len(stripped):
                    dispos[s]['AT_WORD_EDGE'] += 1
                    continue
                key = sha256(encode([stripped[:start],stripped[start+n:]])).hexdigest()
                dispos[s]['ADMITTED'] += 1
                rows[s].append((r['group'],r['page'],key,role(i,len(words)),y,l,i,q,n,(l,i) in sites))
    return rows,{s:dict(c) for s,c in dispos.items()}


def stratum(rows,audit):
    counts = {k:0 for k in exact.CELLS}
    for row in rows:
        q,n = row[7:9]
        cell = ('last_' if n>=2 else 'interior_')+('m' if q else 'r')
        counts[cell] += 1
    lo,weights,den,mean = exact.distribution(counts)
    if audit:
        n = len(rows)
        long = counts['last_r']+counts['last_m']
        q = counts['interior_m']+counts['last_m']
        expected = [Fraction(comb(q,x)*comb(n-q,long-x),comb(n,long)) for x in range(lo,lo+len(weights))]
        assert [Fraction(w,den) for w in weights]==expected
    return counts,lo,weights,den,mean


def tilt(lo,weights,den,observed,theta):
    normalizer = sum(w*theta**(lo+i) for i,w in enumerate(weights))
    return den*theta**observed/normalizer


def assess(rows,panel,seed,audit,budget):
    cells = defaultdict(list)
    for row in rows:
        cells[row[:5]].append(row)
    variable, ledger = [], []
    for key,items in sorted(cells.items()):
        counts,lo,weights,den,mean = stratum(items,audit)
        record = dict(context=key[1:],group=key[0],counts=counts,variable=len(weights)>1)
        ledger.append(record)
        if record['variable']:
            variable.append((record,lo,weights,den,mean,len(items)))
    active_groups = {r['group'] for r,*_ in variable}
    total = sum(x[-1] for x in variable)
    n,c,g = (50,10,5) if panel=='FULL' else (30,6,4)
    support = dict(events=len(rows),strata=len(cells),variable_events=total,
                   variable_strata=len(variable),variable_groups=len(active_groups),
                   passes=total>=n and len(variable)>=c and len(active_groups)>=g)
    result = dict(support=support,cells=ledger)
    if not support['passes']:
        return result
    counts = exact.total([v[0] for v in variable])
    null = counts['distribution']
    den = int(null['denominator'])
    observed = counts['observed_last_m']
    offset = null['offset']
    lower = Fraction(sum(int(w) for i,w in enumerate(null['weights']) if offset+i<=observed),den)
    upper = Fraction(sum(int(w) for i,w in enumerate(null['weights']) if offset+i>=observed),den)
    summary = {}
    for name,theta in TILTS.items():
        by_group = defaultdict(list)
        occurrences = Counter()
        for record,lo,weights,den,_,n in variable:
            budget()
            ratio = tilt(lo,weights,den,record['counts']['last_m'],theta)
            record[name] = str(ratio)
            group = record['group']
            by_group[group].append(log2(ratio.numerator)-log2(ratio.denominator))
            occurrences[group] += n
        groups = [dict(group=g,glyphs=occurrences[g],gain_bits=fsum(values))
                  for g,values in sorted(by_group.items())]
        boot = base.reference_bootstrap if audit else base.bootstrap
        measure = boot(groups,seed)['summary']
        measure['negative_groups'] = sum(r['gain_bits']<-1e-10 for r in groups)
        summary[name] = dict(score=measure,groups=groups)
    return result | dict(contrasts=summary,observed=observed,expected=counts['expected_last_m'],
                         excess=counts['excess'],upper_tail=str(upper),lower_tail=str(lower),null=null)


def decision(views):
    full = [r['FULL'] for r in views.values()]
    anchor = [r['ANCHOR'] for r in views.values() if r['ANCHOR']['support']['passes']]
    if not all(r['support']['passes'] for r in full):
        return 'UNASSESSABLE_PREFIX_RUN_SUPPORT'
    for k,sign,other in (('COPRESENCE',1,'AVOIDANCE'),('AVOIDANCE',-1,'COPRESENCE')):
        def direction(r):
            f = r['excess']
            return sign*Fraction(int(f['numerator']),int(f['denominator']))>0
        if all(direction(r) for r in full+anchor) and all(
                r['contrasts'][k]['score']['mean']>max(.05,r['contrasts'][other]['score']['mean'])
                and r['contrasts'][k]['score']['low']>1e-10 for r in full):
            return k+'_AT_FIXED_SCAFFOLD'
    return 'UNRESOLVED_PREFIX_RUN_SEPARABILITY'


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    sites,alignment = exact_sites(entries,audit,budget,owned)
    if sites is None:
        return dict(outcome='UNASSESSABLE_ALIGNMENT')
    results, exclusions = {s:{} for s in SIGNS}, {}
    for i,v in enumerate(VIEWS):
        by_sign,dispos = project(entries[v],sites[i],audit,budget)
        exclusions[v] = dispos
        for j,s in enumerate(SIGNS):
            rows = by_sign[s]
            panels = {'FULL':rows,'ANCHOR':[r for r in rows if r[-1]]}
            results[s][v] = {}
            for k,(p,x) in enumerate(panels.items()):
                y = assess(x,p,1711000+100*i+10*j+k,audit,budget)
                results[s][v][p] = y
                checkpoint(dict(view=v,sign=s,panel=p,support=y['support']))
    flags = {s:decision(v) for s,v in results.items()}
    return dict(outcome=flags['i'],decisions=flags,signs=results,
                alignment=alignment,dispositions=exclusions,source_policy_counts=policy)


def qualify():
    for n,l,q in product(range(1,8),range(8),range(8)):
        if l>n or q>n:
            continue
        samples = Counter(sum(i<l for i in chosen) for chosen in combinations(range(n),q))
        lo = min(samples)
        weights = [samples[i] for i in range(lo,max(samples)+1)]
        for theta in TILTS.values():
            assert sum(Fraction(w,comb(n,q))*tilt(lo,weights,comb(n,q),lo+i,theta)
                       for i,w in enumerate(weights))==1
    assert len(aligned.edit.coverage.setup.layout_metadata())==2


def fixture():
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in prior.prior.bound.fixture():
        words = ['dalo']*len(row['tokens'])
        cycle = ((row['source_line_start']-1)//45)%4
        words[2] = ('dain','qdaiin','qdel','deel')[cycle]
        units = [['A'+codes[aligned.edit.ALPHABET.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(tokens=words,units=units,spans=spans),split,folds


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
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,
            error_type=type(error).__name__,error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(native_payload_reads=0))
    qualify()
    path = out+'/invented.jsonl.gz'
    with gzip.open(ROOT/path,'xb') as f:
        for row,split,folds in fixture():
            f.write(encode(row))
    digest = base.sha(path)
    for audit in (False,True):
        receipt = run_once(path,digest,split,folds,out,audit,'0'*40,True)
    assert receipt['status']=='AUDIT_PASS'
    r = base.readgz(out+'/producer.json.gz')
    assert r['decisions']=={'i':'COPRESENCE_AT_FIXED_SCAFFOLD','e':'AVOIDANCE_AT_FIXED_SCAFFOLD'}
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exhaustive small fixed margins','independent reversed hypergeometric math',
                'actual metadata loader','opposed directions in full invented envelopes and audit']))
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
