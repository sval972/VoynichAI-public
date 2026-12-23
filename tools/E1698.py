"""Test disagreement dependence across repeats at matched binary marginals."""
from collections import Counter, defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import comb, fsum, log2, prod
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from src.statistics import witness_change_incidence as incidence
from tools import E1697 as aligned

page,base,edits,encode = aligned.page,aligned.base,aligned.edits,aligned.encode
SOURCE = aligned.SOURCE
OUT = 'results/E1698'
REG = 'data/metadata/E1698_registration.json'
PROTOCOL = 'experiments/E1698_REPEATED_TYPE_DISAGREEMENT_PROTOCOL.md'
CODE = 'tools/E1698.py'
LAWS = ('IID','PAGE','GROUP')
GRID = tuple(Fraction(x) for x in ('0','1/8','1/4','1/2','3/4'))
METRICS = ('CHANGE','WITHIN_BOTH','BETWEEN_BOTH')


def project(entries,lineage):
    rows = {v:[] for v in edits.VIEWS}
    for r in lineage['receipts']:
        g,p,f,locus = (r[k] for k in ('group','page','fold','locus'))
        a,b = [entries[v][locus] for v in edits.VIEWS]
        for x,y,h1,h2,_,_ in r['matched']:
            one,two = a['tokens'][x],b['tokens'][y]
            assert (edits.word_hash(one),edits.word_hash(two))==(h1,h2)
            changed = one!=two
            for v,record,pos,w in zip(edits.VIEWS,(a,b),(x,y),(one,two),strict=True):
                assert set(w)<=set(incidence.ALPHABET)
                role = 'FIRST' if pos==1 else 'LAST' if pos==len(record['tokens'])-1 else 'BODY'
                rows[v].append(dict(group=g,page=p,fold=f,locus=locus,index=pos,other_index=y if v=='ZL_EVA' else x,
                    word=w,shape=(role,len(w),len(record['units'][pos])),changed=changed))
    return rows


def risk_fit(rows,audit):
    if audit:
        values = incidence.fit([(r['word'],r['shape'],r['changed']) for r in rows])
        return values[:3]
    totals,shapes,words = Counter(),defaultdict(Counter),defaultdict(Counter)
    for r in rows:
        w,s,y = r['word'],r['shape'],r['changed']
        totals[y] += 1
        shapes[s][y] += 1
        words[w][y] += 1
    return totals,shapes,words


def risk(row,fit,audit):
    totals,shapes,words = fit
    s,w = shapes.get(row['shape'],Counter()),words.get(row['word'],Counter())
    prior = Fraction(2*totals[True]+1,2*totals.total()+2)
    if audit:
        def merge(counts,p):
            n = counts.total()
            return Fraction(n,n+incidence.SMOOTH)*Fraction(counts[True],n)+Fraction(incidence.SMOOTH,n+incidence.SMOOTH)*p if n else p
        result = merge(w,merge(s,prior))
    else:
        shaped = (s[True]+incidence.SMOOTH*prior)/(s.total()+incidence.SMOOTH)
        result = (w[True]+incidence.SMOOTH*shaped)/(w.total()+incidence.SMOOTH)
    assert 0<result<1
    return result


def forecast(train,test,audit,budget):
    fit = risk_fit(train,audit)
    groups = {r['group'] for r in train}
    cache = {}
    output = []
    for row in test:
        budget()
        assert row['group'] not in groups
        key = row['word'],row['shape']
        if key not in cache:
            cache[key] = risk(row,fit,audit)
        output.append(row | dict(p=cache[key]))
    return output


def blocks(rows,law):
    out = defaultdict(list)
    for r in rows:
        key = (r['group'],r['page'],r['word']) if law=='PAGE' else (r['group'],r['word'])
        out[key].append(r)
    return out


def block_prob(rows,eta,audit):
    ps = [r['p'] for r in rows]
    y = [r['changed'] for r in rows]
    independent = prod(p if changed else 1-p for p,changed in zip(ps,y,strict=True))
    if not eta:
        return independent
    if audit:
        points = sorted({Fraction(),Fraction(1),*ps})
        shared = sum(b-a for a,b in zip(points,points[1:])
                     if all((a<p)==changed for p,changed in zip(ps,y,strict=True)))
    else:
        upper = min((p for p,changed in zip(ps,y,strict=True) if changed),default=Fraction(1))
        lower = max((p for p,changed in zip(ps,y,strict=True) if not changed),default=Fraction())
        shared = max(Fraction(),upper-lower)
    return (1-eta)*independent+eta*shared


def block_log(rows,eta,audit):
    p = block_prob(rows,eta,audit)
    return log2(p.numerator)-log2(p.denominator)


def repeated_groups(rows):
    r = blocks(rows,'GROUP')
    return [x for values in r.values() if len(values)>1 for x in values]


def fit_eta(rows,outer,audit,budget):
    nested = []
    fit = [r for r in rows if r['fold']!=outer]
    for inner in sorted({r['fold'] for r in fit}):
        selected = [r for r in fit if r['fold']==inner]
        train = [r for r in fit if r['fold']!=inner]
        nested.extend(forecast(train,selected,audit,budget))
    cells = {k:seq for k,seq in blocks(nested,'PAGE').items() if len(seq)>1}
    groups = Counter()
    for k,seq in cells.items():
        groups[k[0]] += len(seq)
    support = dict(occurrences=sum(groups.values()),groups=len(groups),
        digest=sha256(encode([[r['locus'],r['index'],r['fold'],str(r['p'])] for r in nested])).hexdigest())
    if support['occurrences']<100 or support['groups']<10:
        return None,support
    means = []
    for eta in GRID:
        by_group = defaultdict(list)
        for k,seq in cells.items():
            budget()
            by_group[k[0]].append(block_log(seq,eta,audit))
        means.append(fsum(fsum(v)/groups[g] for g,v in by_group.items())/len(groups))
    best = max(means)
    chosen = next(t for t,v in zip(GRID,means,strict=True) if v>=best-1e-12)
    return chosen,support | dict(grid_scores=means,eta=str(chosen))


def score(rows,eta,audit,index,budget):
    summaries = {}
    for cohort,selected in [('ALL',rows),('REPEATED',repeated_groups(rows))]:
        groups = defaultdict(lambda:[0,[0.,0.,0.]])
        for r in selected:
            groups[r['group']][0] += 1
        for j,law in enumerate(LAWS):
            use = blocks(selected,law)
            for k,seq in use.items():
                budget()
                f = seq[0]['fold']
                assert all(r['fold']==f for r in seq)
                groups[k[0]][1][j] += block_log(seq,eta[f] if j else Fraction(),audit)
        boot = base.reference_bootstrap if audit else base.bootstrap
        contrasts = {}
        for a,b in combinations(range(3),2):
            rr = [dict(group=g,glyphs=n,gain_bits=s[a]-s[b]) for g,(n,s) in sorted(groups.items())]
            result = boot(rr,1698000+index)
            result['summary']['negative_groups'] = sum(r['gain_bits']/r['glyphs']<-1e-10 for r in rr)
            contrasts[LAWS[a]+'-'+LAWS[b]] = result
        summaries[cohort] = dict(contrasts=contrasts,groups=groups)
    return summaries


def repeated_cells(rows):
    out = defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    for r in repeated_groups(rows):
        out[r['group']][r['word']][r['page']].append(r)
    return out


def pair_counts(cells,labels):
    result = {}
    for g,words in cells.items():
        totals = [0]*6
        for pages in words.values():
            sizes = [len(seq) for seq in pages.values()]
            changed = [sum(labels[r['locus'],r['index']] for r in seq) for seq in pages.values()]
            n,y = sum(sizes),sum(changed)
            a,b = sum(comb(x,2) for x in sizes),sum(comb(x,2) for x in changed)
            delta = [n,y,a,b,comb(n,2)-a,comb(y,2)-b]
            totals = [x+z for x,z in zip(totals,delta,strict=True)]
        result[g] = totals
    return result


def rates(counts):
    summary = []
    for i in (0,2,4):
        vals = [x[i+1]/x[i] for x in counts.values() if x[i]]
        summary.append(1000*fsum(vals)/len(vals) if vals else None)
    return summary


def generate(rows,law,eta,rng):
    labels = {}
    for key,seq in sorted(blocks(rows,law).items()):
        e = eta[seq[0]['fold']] if law!='IID' else Fraction()
        rank = rng.random() if e and rng.randrange(e.denominator)<e.numerator else None
        for r in seq:
            u = rng.random() if rank is None else rank
            labels[r['locus'],r['index']] = u<float(r['p'])
    assert len(labels)==len(rows)
    return labels


def panel(rows,eta,index,budget,checkpoint):
    cells = repeated_cells(rows)
    actual = {(r['locus'],r['index']):r['changed'] for r in rows}
    counts = pair_counts(cells,actual)
    observed = rates(counts)
    opportunities = [[sum(r[j] for r in counts.values()),sum(r[j]>0 for r in counts.values())] for j in (0,2,4)]
    if any(n<100 or g<10 for n,g in opportunities[1:]):
        return dict(status='UNASSESSABLE_PAIR_PANEL',observed=observed,observed_counts=counts,opportunities=opportunities)
    targets = repeated_groups(rows)
    models = {}
    for j,law in enumerate(LAWS):
        samples = []
        for i in range(page.REPLICATES):
            budget()
            seed = 1698100+10000*index+100*j+i
            labels = generate(targets,law,eta,Random(seed))
            details = pair_counts(cells,labels)
            digest = sha256(bytes(labels[k] for k in sorted(labels))).hexdigest()
            samples.append(dict(seed=seed,hash=digest,counts=details,rates=rates(details)))
        summary = {}
        for k,m in enumerate(METRICS):
            vals = [r['rates'][k] for r in samples]
            o,mean = observed[k],fsum(vals)/len(vals)
            low,high = min(vals),max(vals)
            summary[m] = dict(observed=o,mean=mean,low=low,high=high,passes=low<=o<=high and abs(o-mean)<=5)
        models[law] = dict(draws=samples,summary=summary,passes=all(d['passes'] for d in summary.values()))
        checkpoint(dict(view=index,law=law,replicates=len(samples)))
    return dict(status='COMPLETE',observed=observed,observed_counts=counts,opportunities=opportunities,models=models)


def evaluate(raw,split,folds,audit,budget,checkpoint,owned=False):
    entries,policy = edits.parse_records(raw,split,folds,audit,budget,owned)
    _,lineage = aligned.alignment(entries,audit,budget,owned)
    if not lineage['passes']:
        return dict(outcome='UNASSESSABLE_DISAGREEMENT_ALIGNMENT_COST',alignment=lineage,source_policy_counts=policy)
    rows = project(entries,lineage)
    views,prepared = {},{}
    for v in edits.VIEWS:
        raw_rows = rows[v]
        assert owned or (len(raw_rows),sum(r['changed'] for r in raw_rows))==(4855,190)
        repeated = repeated_groups(raw_rows)
        changes = [r for r in repeated if r['changed']]
        support = dict(words=len(raw_rows),repeated=len(repeated),groups=len({r['group'] for r in repeated}),
                       changed=len(changes),changed_groups=len({r['group'] for r in changes}))
        fold_ids = sorted({r['fold'] for r in raw_rows})
        fit_eta_rows = {f:fit_eta(raw_rows,f,audit,budget) for f in fold_ids}
        views[v] = dict(support=support,inner={str(f):s for f,(_,s) in fit_eta_rows.items()})
        prepared[v] = raw_rows,fold_ids,fit_eta_rows
        checkpoint(dict(view=v,support=support,inner=views[v]['inner']))
    output = dict(views=views,alignment=lineage,source_policy_counts=policy)
    if any(v['support']['repeated']<500 or v['support']['groups']<20 or
           v['support']['changed']<25 or v['support']['changed_groups']<12 or
           any(s['occurrences']<100 or s['groups']<10 for s in v['inner'].values()) for v in views.values()):
        return output | dict(outcome='UNASSESSABLE_REPEATED_DISAGREEMENT')
    for i,v in enumerate(edits.VIEWS):
        raw_rows,fold_ids,fit_eta_rows = prepared[v]
        test = []
        for f in fold_ids:
            test.extend(forecast([r for r in raw_rows if r['fold']!=f],[r for r in raw_rows if r['fold']==f],audit,budget))
        eta = {f:e for f,(e,_) in fit_eta_rows.items()}
        ledger = [[r['locus'],r['index'],r['other_index'],r['group'],r['page'],r['fold'],
                   edits.word_hash(r['word']),list(r['shape']),r['changed'],str(r['p'])] for r in test]
        views[v].update(scores=score(test,eta,audit,i,budget),panel=panel(test,eta,i,budget,checkpoint),ledger=ledger)
    def wins(a,b):
        forward = LAWS.index(a)<LAWS.index(b)
        key,sign = (a+'-'+b,1) if forward else (b+'-'+a,-1)
        return all(sign*r['mean']>.005 and sign*r['low' if forward else 'high']>1e-10 for r in
                   (v['scores']['REPEATED']['contrasts'][key]['summary'] for v in views.values()))
    winners = [m for m in LAWS if all(wins(m,n) for n in LAWS if m!=n)]
    assert len(winners)<=1
    joint = {m:all(v['panel']['status']=='COMPLETE' and v['panel']['models'][m]['passes'] for v in views.values()) for m in LAWS}
    return output | dict(outcome=winners[0]+'_WINS_REPEATED_DISAGREEMENT' if winners else 'UNRESOLVED_REPEATED_DISAGREEMENT',
                         joint=joint,group_over_page=wins('GROUP','PAGE'))


def qualify():
    assert len(aligned.edit.coverage.setup.layout_metadata())==2
    probabilities = [Fraction(x) for x in ('1/4','1/2','3/4')]
    eta = Fraction(1,4)
    all_probabilities = {}
    for labels in product((False,True),repeat=3):
        rows = [dict(p=p,changed=y) for p,y in zip(probabilities,labels,strict=True)]
        value = block_prob(rows,eta,False)
        assert value==block_prob(rows,eta,True)
        all_probabilities[labels] = value
    assert sum(all_probabilities.values())==1
    for i,p in enumerate(probabilities):
        assert sum(q for k,q in all_probabilities.items() if k[i])==p
    for x,y in product((False,True),repeat=2):
        rows = [dict(p=p,changed=v) for p,v in zip(probabilities[:2],(x,y),strict=True)]
        assert all_probabilities[x,y,False]+all_probabilities[x,y,True]==block_prob(rows,eta,False)
    together = [dict(p=p,changed=True) for p in probabilities]
    apart = [dict(p=p,changed=i==0) for i,p in enumerate(probabilities)]
    assert block_prob(together,eta,False)>block_prob(together,Fraction(),False)
    assert block_prob(apart,eta,False)<block_prob(apart,Fraction(),False)
    rows = [dict(word=w,shape=('BODY',len(w),len(w)),changed=y)
            for w,y in [('abc',True),('abc',False),('abd',False),('abc',False)]]
    fitted = incidence.fit([(r['word'],r['shape'],r['changed']) for r in rows])
    for audit in (False,True):
        estimates = risk_fit(rows,audit)
        assert all(risk(r,estimates,audit)==incidence.forecast(r['word'],r['shape'],fitted,audit)['WORD'] for r in rows)


def fixture():
    codes = '123456789abcdefghijklmnopq'
    for row,split,folds in aligned.fixture():
        g = row['folio_group']
        line = row['source_line_start']-1
        face = 'rv'[(line//45)%2]
        locus = g+face+'.'+row['locus_id'].split('.',1)[1]
        split = {k:v | dict(pages=[k+'r',k+'v']) for k,v in split.items()}
        words = list(row['tokens'])
        words[1] = 'aaboad' if row['source']=='IT' and int(g[1:])%3==0 else 'aabbad'
        units = [['A'+codes[aligned.edit.ALPHABET.index(c)] for c in w] for w in words]
        spans = [[dict(start=i,end=i+1,code=c,rule_line=1) for i,c in enumerate(u)] for u in units]
        yield row | dict(locus_id=locus,tokens=words,units=units,spans=spans),split,folds


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start = time.monotonic()
    peak,consumed = 0,[]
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
        base.write(f'{out}/{phase}_original_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   consumed=consumed,remaining_passes_retired=True))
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
    assert r['alignment']['lines']==682 and all(v['panel']['status']=='COMPLETE' for v in r['views'].values())
    assert all(len(m['draws'])==49 for v in r['views'].values() for m in v['panel']['models'].values())
    base.write(out+'/qualification.json',dict(status='PASS',native_payload_reads=0,complete=receipt,
        checks=['exact coupled law and one-page marginal','coherent and discordant controls','E1605 exact risks',
                'nested group isolation','native metadata loader','682 invented common lines and 294 draws','full audit']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    if sys.argv[1:]==['--preflight']:
        qualify()
        print('LAYOUT_AND_FORMULAS_PASS')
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
