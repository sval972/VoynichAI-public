"""Bound two conditional segmentation mixtures with the same one-line laws."""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate
from math import fsum, log2
from pathlib import Path
import gc
import gzip
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from tools import E1908 as free

base,page,encode = free.base,free.page,free.encode
partition,markers = free.partition,free.markers
SOURCE = free.SOURCE
OUT = 'results/E1910'
REG = 'data/metadata/E1910_registration.json'
PROTOCOL = 'experiments/E1910_SEGMENTATION_SWITCHING_PROTOCOL.md'
CODE = 'tools/E1910.py'
MODES = ('LINE','GROUP')
MODELS = ('SPELL','BEFORE')
GUARD = 1e-8
BOX_CAP = 8192


def mixed_counts(before,spell,prior_before,prior_spell):
    matches = fsum(p*prior_spell.words[w] for w,p in before.items())
    matches += fsum(p*prior_before.words[w] for w,p in spell.items())
    opportunities = fsum(before.values())*prior_spell.expected_count+fsum(spell.values())*prior_before.expected_count
    return matches,opportunities


def score_group(rows,law,stock,audit,budget):
    moments = {name:free.GroupMoments() for name in ('OBSERVED',*MODELS)}
    mixed_matches,mixed_opportunities = [],[]
    scores = []
    for words in rows:
        budget()
        raw = ''.join(words)
        cuts = tuple(accumulate(map(len,words[:-1])))
        nodes,graphs,source,sink = law.weight_graphs(raw,budget)
        values = {name:free.expected_words(raw,nodes,graph,source,sink,cuts,audit)
                  for name,graph in zip(free.LAWS,graphs,strict=True) if name in MODELS}
        before,score_before = values['BEFORE']
        spell,score_spell = values['SPELL']
        overlap,pairs = mixed_counts(before,spell,moments['BEFORE'],moments['SPELL'])
        mixed_matches.append(overlap)
        mixed_opportunities.append(pairs)
        moments['OBSERVED'].add(Counter(words),stock)
        for name,(words_expected,score) in values.items():
            moments[name].add(words_expected,stock,score)
        scores.append((len(words),score_spell,score_before))
    line_pairs = len(rows)*(len(rows)-1)//2
    middle = (fsum(mixed_matches)/(2*line_pairs),fsum(mixed_opportunities)/(2*line_pairs)) if line_pairs else None
    return dict(moments={name:z.summary() for name,z in moments.items()},mixed=middle,complete_scores=scores)


def make_constraints(views,mode):
    constraints = {}
    for view in sorted(views):
        groups = views[view]['ledger']
        for metric,margin in free.MARGINS.items():
            rows = []
            for g,r in sorted(groups.items()):
                obs = r['moments']['OBSERVED'][metric]
                if obs is None:
                    continue
                spell,before = (r['moments'][model] for model in MODELS)
                if metric=='recurrence':
                    n = (spell['matches_per_line_pair'],before['matches_per_line_pair'])
                    d = (spell['word_pairs_per_line_pair'],before['word_pairs_per_line_pair'])
                    if mode=='LINE':
                        n = (n[0],r['mixed'][0],n[1])
                        d = (d[0],r['mixed'][1],d[1])
                elif metric=='word_count':
                    n,d = (spell['word_count'],before['word_count']),(1.,1.)
                else:
                    n = (spell['novel_words_per_line'],before['novel_words_per_line'])
                    d = (spell['word_count'],before['word_count'])
                assert min(d)>0.
                rows.append((n,d,obs))
            constraints[view+'/'+metric] = margin,rows
    return constraints


def bisect(values):
    left,right = [values[0]],[values[-1]]
    while len(values)>1:
        values = [(a+b)*.5 for a,b in zip(values,values[1:])]
        left.append(values[0])
        right.append(values[-1])
    return tuple(left),tuple(reversed(right))


def detach(constraints):
    left,right = {},{}
    for key,(margin,rows) in constraints.items():
        a_rows,b_rows = [],[]
        for n,d,obs in rows:
            n1,n2 = bisect(n)
            d1,d2 = bisect(d)
            a_rows.append((n1,d1,obs))
            b_rows.append((n2,d2,obs))
        left[key],right[key] = (margin,a_rows),(margin,b_rows)
    return left,right


def enclosure(rows):
    limits = [tuple(a/b-obs for a,b in zip(n,d,strict=True)) for n,d,obs in rows]
    return (fsum(map(min,limits))/len(rows)-GUARD,fsum(map(max,limits))/len(rows)+GUARD)


def value(coefficients,weight):
    while len(coefficients)>1:
        coefficients = [(1.-weight)*a+weight*b for a,b in zip(coefficients,coefficients[1:])]
    return coefficients[0]


def point(constraints,weight):
    exams = {}
    for key,(margin,rows) in constraints.items():
        offsets = [value(n,weight)/value(d,weight)-obs for n,d,obs in rows]
        size = len(offsets)
        total = fsum(offsets)
        omit = [(total-max(offsets))/(size-1),(total-min(offsets))/(size-1)]
        exams[key] = dict(mean=total/size,delete=omit,margin=margin)
    passes = all(abs(r['mean'])+GUARD<r['margin'] for r in exams.values())
    stable = passes and all(max(map(abs,r['delete']))+GUARD<r['margin'] for r in exams.values())
    return dict(weight=weight,passes=passes,stable=stable,metrics=exams)


def capacity(constraints,budget):
    agenda = [(0.,1.,constraints,0)]
    excluded,unresolved = [],[]
    point_only = None
    processed = 0
    while agenda and processed<BOX_CAP:
        budget()
        lo,hi,local,depth = agenda.pop()
        processed += 1
        for key,(margin,rows) in local.items():
            lower,upper = enclosure(rows)
            if lower>margin or upper<-margin:
                excluded.append(dict(box=[lo,hi],metric=key,bounds=[lower,upper]))
                break
        else:
            middle = (lo+hi)*.5
            result = point(constraints,middle)
            if result['stable']:
                return dict(status='CAPACITY',witness=result,processed=processed,excluded=excluded)
            if point_only is None and result['passes']:
                point_only = result
            if depth==14:
                unresolved.append([lo,hi])
                continue
            left,right = detach(local)
            agenda.extend([(middle,hi,right,depth+1),(lo,middle,left,depth+1)])
    remaining = [*unresolved,*([a,b] for a,b,_,_ in agenda)]
    if not remaining:
        assert fsum(z['box'][1]-z['box'][0] for z in excluded)==1.
        status = 'EXCLUDED'
    else:
        status = 'POINT_ONLY' if point_only is not None else 'OPEN'
    return dict(status=status,witness=point_only,processed=processed,excluded=excluded,remaining=remaining)


def likelihood(views,weight,mode):
    assert 0.<weight<1.
    lp,lq = log2(1.-weight),log2(weight)
    output = {}
    for view,v in views.items():
        by_group = {}
        for g,row in v['ledger'].items():
            scores = row['complete_scores']
            total = sum(n for n,_,_ in scores)
            sp = fsum(n*a for n,a,_ in scores)
            be = fsum(n*b for n,_,b in scores)
            line = fsum(partition.logsum([lp+n*a,lq+n*b]) for n,a,b in scores)
            group = partition.logsum([lp+sp,lq+be])
            by_group[g] = dict(LINE=line/total,GROUP=group/total,SPELL=sp/total,BEFORE=be/total)
        output[view] = {k:fsum(r[k] for r in by_group.values())/len(by_group) for k in (mode,*MODELS)}
    return output


def evaluate(raw,split,folds,audit,budget,checkpoint,owned):
    entries,policy = markers.edits.parse_records(raw,split,folds,audit,budget,owned)
    views = {}
    for view,src in entries.items():
        rows = markers.spelling.project(src,audit,budget)
        ledger,fits = {},{}
        for held in sorted({r['fold'] for r in rows}):
            budget()
            fitting = [r for r in src.values() if r['fold']!=held]
            stock = {w for r in fitting for w in r['tokens']}
            query = defaultdict(list)
            for r in src.values():
                if r['fold']==held:
                    query[r['group']].append(r['tokens'])
            assert set(query).isdisjoint({r['group'] for r in fitting}) and set(query).isdisjoint(ledger)
            law = free.PosteriorLaw(fitting,[r for r in rows if r['fold']!=held],audit)
            for g in sorted(query):
                ledger[g] = score_group(query[g],law,stock,audit,budget)
            info = dict(fit_lines=len(fitting),query_lines=sum(map(len,query.values())),
                        groups=len(query),edge_opportunities=law.edge_opportunities)
            fits[str(held)] = info
            law.log_symbol.cache_clear()
            del law
            gc.collect()
            checkpoint(dict(view=view,fold=held,**info))
        lines = sum(z['moments']['OBSERVED']['lines'] for z in ledger.values())
        pair_groups = sum(z['moments']['OBSERVED']['line_pairs']>0 for z in ledger.values())
        support = lines>=200 and pair_groups>=25 and all(f['edge_opportunities']>=500 for f in fits.values())
        geometry = [(l,r['page'],r['group'],r['fold'],list(map(len,r['tokens']))) for l,r in src.items()]
        views[view] = dict(support=support,lines=lines,groups=len(ledger),recurrence_groups=pair_groups,
                          geometry=sha256(encode(geometry)).hexdigest(),ledger=ledger,fits=fits)
    tests = {}
    eligible = all(z['support'] for z in views.values())
    if eligible:
        constraints = {mode:make_constraints(views,mode) for mode in MODES}
        for mode in MODES:
            other = next(z for z in MODES if z!=mode)
            status = capacity(constraints[mode],budget)
            witness = status['witness']
            if witness is not None:
                weight = witness['weight']
                status['other_at_witness'] = point(constraints[other],weight)
                status['descriptive_complete_scores'] = likelihood(views,weight,mode)
            tests[mode] = status
            checkpoint(dict(stage='CAPACITY',mode=mode,status=status['status'],boxes=status['processed']))
    summary = '_'.join(tests[mode]['status'] for mode in MODES) if eligible else 'UNASSESSABLE'
    return dict(outcome='SEGMENTATION_SWITCHING_'+summary,views=views,search=tests,source_policy_counts=policy)


def qualify():
    free.qualify()
    polynomial = (0.,1.,0.)
    a,b = bisect(polynomial)
    assert a==(0.,.5,.5) and b==(.5,.5,0.)
    assert value(a,.5)==value(polynomial,.25) and value(b,.5)==value(polynomial,.75)
    protected = dict(test=(.10,[((0.,1.),(1.,1.),.25)]*2))
    refused = dict(test=(.10,[((0.,1.),(1.,1.),2.)]*2))
    assert capacity(protected,lambda:None)['witness']['weight']==.25
    assert capacity(refused,lambda:None)['status']=='EXCLUDED'
    before,spell = free.GroupMoments(),free.GroupMoments()
    before.add({'a':1.},set())
    spell.add({'b':1.},set())
    assert mixed_counts({'a':1.},{'b':1.},before,spell)==(0.,2.)
    assert value((1.,0.,1.),.5)==.5 and value((1.,1.),.5)==1.


def run_once(path,digest,split,folds,out,audit,freeze,owned=False):
    phase = 'auditor' if audit else 'producer'
    start,peak,consumed = time.monotonic(),0,[]
    base.write(f'{out}/{phase}_started.json',dict(freeze=freeze,owned=owned))
    def budget():
        nonlocal peak
        peak = max(peak,page.working_set())
        elapsed = time.monotonic()-start
        if peak>=512*1024**2 or elapsed>=300:
            raise RuntimeError(f'cap exceeded at {elapsed:.3f} seconds and {peak} bytes')
    try:
        with (ROOT/out/f'{phase}_progress.jsonl').open('xb') as progress:
            def checkpoint(row):
                progress.write(encode(row))
                progress.flush()
                assert progress.tell()<1024**2
            base.write(f'{out}/{phase}_source_journal.json',dict(path=path,sha256=digest))
            consumed.append(path)
            result = evaluate(markers.edits.read_archive(path,digest,True),split,folds,audit,budget,checkpoint,owned)
        budget()
        assert len(encode(result))<=4*1024**2
        return page.finalize(result,audit,freeze,out,consumed,time.monotonic()-start,peak)
    except BaseException as error:
        base.write(f'{out}/{phase}_original_failure.json',dict(freeze=freeze,error_type=type(error).__name__,
            error=str(error),consumed=consumed,remaining_passes_retired=True,elapsed=time.monotonic()-start,
            peak_working_set_bytes=peak))
        raise


def owned():
    out = OUT+'/owned/'+str(time.time_ns())
    base.write(out+'/started.json',dict(source_payload_reads=0))
    try:
        qualify()
        path = out+'/invented.jsonl.gz'
        with gzip.open(ROOT/path,'xb') as stream:
            for row,split,folds in markers.fixture():
                stream.write(encode(row))
        for audit in (False,True):
            receipt = run_once(path,base.sha(path),split,folds,out,audit,'0'*40,True)
        assert receipt['status']=='AUDIT_PASS'
        result = base.readgz(out+'/producer.json.gz')
        assert set(result['search'])==set(MODES) and all(z['processed']>0 for z in result['search'].values())
    except BaseException as error:
        base.write(out+'/original_owned_failure.json',dict(error_type=type(error).__name__,error=str(error),
                   source_payload_reads=0))
        raise
    base.write(out+'/qualification.json',dict(status='PASS',source_payload_reads=0,complete=receipt,
        checks=['exact count-free occurrences oracle','mixture cross terms and identical marginals',
                'feasible and excluded continuous interval controls','both full-size invented phases']))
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
    assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for path in (REG,PROTOCOL,CODE):
        assert sha256(subprocess.check_output(['git','show',f'{freeze}:{path}'],cwd=ROOT)).hexdigest()==base.sha(path)
    if '--preflight' in sys.argv:
        print('PREFLIGHT_PASS')
        return
    split,folds = markers.aligned.edit.coverage.setup.layout_metadata()
    print(json.dumps(run_once(*next(iter(SOURCE.items())),split,folds,OUT,audit,freeze)))


if __name__=='__main__':
    main()
