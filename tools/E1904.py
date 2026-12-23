"""Calibrate complete editorial segmentation against paired historical word division."""
from collections import defaultdict
from hashlib import sha256
from io import BytesIO
from itertools import accumulate, product
from math import fsum
from pathlib import Path
from random import Random
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1860 as known, E1899 as manuscript, E1900 as partition

base,page,encode = partition.base,partition.page,partition.encode
historical = known.historical
NATIVE_PATH = next(iter(partition.SOURCE))
SOURCE = partition.SOURCE | known.SOURCE
CODE = 'tools/E1904.py'
OUT = 'results/E1904'
REG = 'data/metadata/E1904_registration.json'
PROTOCOL = 'experiments/E1904_HISTORICAL_PARTITION_CALIBRATION_PROTOCOL.md'
NATIVE_ROLE = 'E008_TRAIN_DERIVED'
HISTORICAL_ROLE = 'HISTORICAL_E013_DERIVED'
MARGIN = .025
LAWS = partition.LAWS


def shape(words):
    n, width = len(words), sum(map(len,words))
    return (n,width//8) if 3<=n<=20 and width<=120 else None


def cells(entries):
    strata = defaultdict(list)
    for locus,row in entries.items():
        key = shape(row['tokens'])
        if key is not None:
            strata[key].append(locus)
    return strata


def shared_cells(panels,cohorts):
    keys = sorted(set.intersection(*(set(s) for s in cohorts.values())))
    return {k:min(len(s[k]) for s in cohorts.values()) for k in keys if all(
        len(s[k])>=8 and len({panels[name][l]['group'] for l in s[k]})>=5
        for name,s in cohorts.items())}


def selection(panels,history_runs):
    cohorts = {name:cells(rows) for name,rows in panels.items()}
    possible = shared_cells(panels,cohorts)
    by_page = defaultdict(list)
    for r in history_runs:
        if all(shape(r['forms'][form]) in possible for form in known.FORMS):
            by_page[r['page']].append(r['run'])
    chosen = {l for group in by_page.values()
              for l in sorted(group,key=lambda name:(sha256(encode(name)).digest(),name))[:6]}
    for name in known.FORMS:
        cohorts[name] = {k:[l for l in rows if l in chosen] for k,rows in cohorts[name].items()}
    return cohorts,shared_cells(panels,cohorts),chosen


def score_panel(entries,cohort,weights,audit,budget,checkpoint):
    held_loci = {l for k in weights for l in cohort[k]}
    train_rows = []
    for locus,r in entries.items():
        budget()
        train_rows.extend(dict(locus=locus,fold=r['fold'],i=i,word=w)
                          for i,w in enumerate(r['tokens'][1:],1))
    values = {k:defaultdict(list) for k in weights}
    fit_log = {}
    for fold in sorted({row['fold'] for row in entries.values()}):
        fit = [r for r in entries.values() if r['fold']!=fold]
        query = [(l,r) for l,r in entries.items() if l in held_loci and r['fold']==fold]
        assert not ({r['group'] for _,r in query}&{r['group'] for r in fit})
        if not query:
            continue
        joined = [r for r in train_rows if r['fold']!=fold]
        law = partition.LineLaw(fit,joined,audit)
        opportunities = sum(len(a)>=2 and len(b)>=2 for r in fit
                            for a,b in zip(r['tokens'][1:],r['tokens'][2:]))
        digest = sha256()
        for locus,r in query:
            words = r['tokens']
            cuts = tuple(accumulate(map(len,words[:-1])))
            scores = law.score(''.join(words),cuts,budget)
            digest.update(encode([locus,cuts,[z['predicted'] for z in scores]]))
            values[shape(words)][r['group']].append(tuple(
                v for z in scores for v in (z['score']/len(words),float(z['exact']))))
        fold_info = dict(train_lines=len(fit),query_lines=len(query),paired_edges=opportunities,
                        decision_sha256=digest.hexdigest())
        fit_log[str(fold)] = fold_info
        checkpoint(dict(fold=fold,**fold_info))
    groups = {k:{g:(len(v),tuple(fsum(column)/len(v) for column in zip(*v,strict=True)))
                 for g,v in sorted(src.items())} for k,src in values.items()}
    return groups,fit_log


def score_means(table,weights):
    count = sum(weights.values())
    by_cell = {k:tuple(fsum(v)/len(v) for v in zip(*(z[1] for z in rows.values()),strict=True))
               for k,rows in table.items()}
    return tuple(fsum(weights[k]*by_cell[k][i] for k in weights)/count for i in range(2*len(LAWS)))


def edge_advantage(table,weights):
    edge,spell = 2*LAWS.index('EDGE'),2*LAWS.index('SPELL')
    total = sum(weights.values())
    return [([(g,z[1][edge]-z[1][spell]) for g,z in table[k].items()],weights[k]/total) for k in weights]


def weighted_mean(cells,weights):
    return fsum(w*fsum(weights[g]*v for g,v in rows)/fsum(weights[g] for g,_ in rows) for rows,w in cells)


def infer(panels,weights,native,budget):
    history = known.FORMS
    family = {name:'native' if name in native else 'historical' for name in panels}
    cells = {name:edge_advantage(table,weights) for name,table in panels.items()}
    units = {name:sorted({g for rows,_ in cells[name] for g,_ in rows}) for name in cells}
    all_units = {f:sorted({g for n,ids in units.items() if family[n]==f for g in ids}) for f in set(family.values())}
    pairs = list(product(native,history))
    estimates = {n:weighted_mean(x,dict.fromkeys(units[n],1.)) for n,x in cells.items()}
    observed = {a+' minus '+b:estimates[a]-estimates[b] for a,b in pairs}
    draws = {key:[] for key in observed}
    deletion = {key:[] for key in observed}
    rng = Random(1904000)
    for i in range(2000):
        if i%20==0:
            budget()
        w = {f:{g:rng.expovariate(1.) for g in all_units[f]} for f in sorted(all_units)}
        m = {n:weighted_mean(x,w[family[n]]) for n,x in cells.items()}
        for a,b in pairs:
            draws[a+' minus '+b].append(m[a]-m[b])
    for f,ids in sorted(all_units.items()):
        w = dict.fromkeys(ids,1.)
        for g in ids:
            budget()
            w[g] = 0.
            m = {n:weighted_mean(x,w) if family[n]==f else estimates[n] for n,x in cells.items()}
            for a,b in pairs:
                deletion[a+' minus '+b].append(m[a]-m[b])
            w[g] = 1.
    contrasts = {}
    for key,mean in observed.items():
        values = sorted(draws[key])
        contrasts[key] = dict(mean=mean,interval=[values[50],values[1949]],
                              deletion=[min(deletion[key]),max(deletion[key])])
    return estimates,contrasts


def evaluate(raw,alignment,runs,split,folds,audit,budget,checkpoint,owned):
    native,policy = partition.edits.parse_records(raw,split,folds,audit,budget,owned)
    paired,hist_policy = historical.historical.paired_runs(BytesIO(alignment),BytesIO(runs),audit,budget,not owned)
    panels = {name:{l:r for l,r in src.items() if shape(r['tokens']) is not None} for name,src in native.items()}
    for form in known.FORMS:
        panels[form] = {r['run']:dict(group=r['group'],page=r['page'],fold=r['fold'],
                                    tokens=tuple(''.join(w) for w in r['forms'][form]))
                        for r in paired if all(shape(r['forms'][f]) is not None for f in known.FORMS)}
    cohorts,weights,chosen = selection(panels,paired)
    checkpoint(dict(stage='SHARED_GEOMETRY',strata=len(weights),paired_historical_runs=len(chosen)))
    tables,summary = {},{}
    for name,entries in panels.items():
        cohort = cohorts[name]
        table,fits = score_panel(entries,cohort,weights,audit,budget,lambda r:checkpoint(dict(panel=name,**r)))
        tables[name] = table
        groups = len({g for rows in table.values() for g in rows})
        count = sum(z[0] for rows in table.values() for z in rows.values())
        means = score_means(table,weights) if weights else ()
        summary[name] = dict(fits=fits,fit_pool=len(entries),groups=groups,lines=count,models={
            law:dict(score=means[2*i],exact=means[2*i+1]) for i,law in enumerate(LAWS) if means},
            shapes={f'{k[0]}/{k[1]}':dict(count=len(cohort[k]),groups=table[k]) for k in weights})
    support = bool(weights) and all(z['groups']>=25 and z['lines']>=150 and
                                    all(f['paired_edges']>=500 for f in z['fits'].values())
                                    for z in summary.values())
    means,contrasts = infer(tables,weights,tuple(native),budget) if support else ({},{})
    stronger = support and all(means[n]>0 for n in native) and all(
        min(z['mean'],z['deletion'][0])>MARGIN and z['interval'][0]>0 for z in contrasts.values())
    weaker = support and all(means[n]>0 for n in known.FORMS) and all(
        max(z['mean'],z['deletion'][1])<-MARGIN and z['interval'][1]<0 for z in contrasts.values())
    tag = 'VOYNICH_STRONGER' if stronger else 'HISTORICAL_STRONGER' if weaker else 'OPEN' if support else 'UNASSESSABLE'
    return dict(outcome='HISTORICAL_PARTITION_CALIBRATION_'+tag,primary=means,contrasts=contrasts,
                panels=summary,weights={f'{k[0]}/{k[1]}':v for k,v in weights.items()},
                sample_hash=sha256(encode(sorted(chosen))).hexdigest(),paired_sample_count=len(chosen),
                native_policy=policy,historical_policy_counts=hist_policy['statuses'])


def historical_fixture():
    records,runs = [],[]
    for i in range(123):
        page_id = f'ownedpage{i}'
        for j in range(52):
            words = ['a','a','bbb',chr(99+(i+j)%12)*2,'de','bbb','efgg','a','hh','ii']
            ids = []
            for word in words:
                rid = f'r{len(records)}'
                dipl = 'v'+word[1:]
                records.append(dict(record_id=rid,byte_start=len(records),page_event_path=page_id,
                    line_event_path=f'l{j}',status='accepted',facs=word,dipl=dipl,**{'class':'marked_changed'},
                    outside_chunks=['',''],spans=[dict(facs=dict(text=word),dipl=dict(text=dipl))]))
                ids.append(rid)
            runs.append(dict(run_id=f'run{len(runs)}',record_ids=ids,page_event_path=page_id,line_event_path=f'l{j}'))
    return tuple(b''.join(map(encode,x)) for x in (records,runs))


def qualify():
    partition.qualify()
    assert shape(['a','b','abcdef'])==(3,1) and shape(['a','b']) is None
    fits = {str(j):{str(i):dict(group=str(i%5),tokens=['a','b','abcdef']) for i in range(8)} for j in range(4)}
    assert shared_cells(fits,{n:cells(x) for n,x in fits.items()})=={(3,1):8}
    fits['1']['5']['tokens'] = ['a','b']
    assert shared_cells(fits,{n:cells(x) for n,x in fits.items()})=={}
    values = [([('a',2.),('b',4.)],.5),([('a',0.),('c',8.)],.5)]
    assert weighted_mean(values,dict(a=1.,b=1.,c=1.))==3.5
    assert weighted_mean(values,dict(a=0.,b=1.,c=1.))==6.


def run_once(sources,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned,sources=sources))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        assert peak<512*1024**2 and time.monotonic()-start<300
    try:
        with (ROOT/out/f'{phase}_source_journal.jsonl').open('xb') as journal, (
             ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            inputs = []
            for i,(p,h) in enumerate(sources.items()):
                budget()
                role = NATIVE_ROLE if i==0 else HISTORICAL_ROLE
                journal.write(encode(dict(path=p,sha256=h,role=role)))
                journal.flush()
                consumed.append(p)
                inputs.append(partition.edits.read_archive(p,h,True) if i==0 else historical.read(p,h))
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<4*1024**2
            result = evaluate(*inputs,split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result)) <= 16*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
                   error=str(error),consumed=consumed,remaining_passes_retired=True))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        native_path = out+'/invented_native.jsonl.gz'
        with gzip.open(ROOT/native_path,'xb') as stream:
            for row,split,folds in manuscript.fixture():
                stream.write(encode(row))
        sources = {native_path:base.sha(native_path)}
        for i,z in enumerate(historical_fixture()):
            path = out+f'/invented_historical_{i}.jsonl.gz'
            with gzip.open(ROOT/path,'xb') as stream:
                stream.write(z)
            sources[path] = base.sha(path)
        for audit in (False,True):
            receipt = run_once(sources,split,folds,out,audit,'0'*40,True)
        r = base.readgz(out+'/producer.json.gz')
        assert receipt['status']=='AUDIT_PASS' and len(r['contrasts'])==4
        assert r['paired_sample_count']==738 and r['weights']
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['complete partition oracle','geometry support and refusal','weighted group deletion',
                'paired known-run cap','both full-size invented phases and four contrasts']))
    print(out+'/qualification.json')


def main():
    if sys.argv[1:]==['--owned']:
        owned()
        return
    audit = '--audit' in sys.argv
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['source']==SOURCE and list(SOURCE)==reg['source_order']
    assert not (SOURCE.keys()&reg['bindings'].keys())
    assert all(base.sha(p)==h for p,h in reg['bindings'].items())
    assert base.load(reg['qualification'])['status']=='PASS'
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = partition.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(SOURCE,split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
